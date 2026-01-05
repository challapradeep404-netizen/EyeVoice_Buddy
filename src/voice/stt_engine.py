import threading
import speech_recognition as sr
from faster_whisper import WhisperModel
import io
import wave
import os

from src.core.logger import logger
from src.core.event_bus import event_bus

class STTEngine:
    def __init__(self):
        from src.core.config_manager import config_manager
        self.config = config_manager.config.voice
        self.model_size = getattr(self.config, 'stt_model_size', "tiny.en")
        self.model = None
        self.online_recognizer = sr.Recognizer()
        self.running = False
        self.thread = None
        self.use_online = True 
        
    def load_whisper_model(self):
        """Lazy load the Whisper model into local project directory."""
        if self.model:
            return
        
        # Determine correct model size
        lang_code = getattr(self.config, 'language', 'en-US')
        current_size = getattr(self.config, 'stt_model_size', "tiny.en")
        
        # Consolidation: Force local models directory
        model_dir = os.path.join(os.getcwd(), "models", "whisper")
        os.makedirs(model_dir, exist_ok=True)
        
        try:
            logger.info(f"Loading Whisper ({current_size}) from {model_dir}...")
            self.model = WhisperModel(current_size, device="cpu", compute_type="int8", download_root=model_dir)
            logger.info("Whisper model loaded.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            self.model = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            # We don't join strictly here as it might block the UI
            pass

    def _listen_loop(self):
        """Unified listening loop optimized for speed and sensitivity."""
        logger.info("STT Engine Started")
        
        while self.running:
            try:
                with sr.Microphone(sample_rate=16000) as source:
                    # Initial calibration for ambient noise - optimized duration
                    logger.info("Calibrating for ambient noise...")
                    self.online_recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    self.online_recognizer.dynamic_energy_threshold = True
                    self.online_recognizer.energy_threshold = 300 
                    self.online_recognizer.pause_threshold = 0.8  # Relaxed for natural pauses
                    self.online_recognizer.non_speaking_duration = 0.5 
                    
                    while self.running:
                        logger.debug("Listening for speech...")
                        try:
                            # 1. Capture audio (removed rigid time limit to prevent cutting off)
                            audio_data = self.online_recognizer.listen(source, timeout=None)
                            
                            # 2. Determine Language & Model
                            lang_code = getattr(self.config, 'language', 'en-US')
                            primary = getattr(self.config, 'primary_stt', 'online')
                            is_offline = getattr(self.config, 'offline_mode', False)

                            # Auto-switch to multilingual model if needed
                            if "en" not in lang_code.lower() and "en" in self.model_size:
                                logger.info(f"Non-English language ({lang_code}) detected. Switching to multilingual model.")
                                self.model = None # Force reload
                                self.config.stt_model_size = "tiny" # Force tiny (multilingual)
                                self.model_size = "tiny"
                            
                            whisper_lang = lang_code.split('-')[0]
                            
                            success = False
                            # If offline mode is forced, only use offline engine
                            engines = ["offline"] if is_offline else (["online", "offline"] if primary == "online" else ["offline", "online"])
                            
                            for engine in engines:
                                if success: break
                                
                                if engine == "online" and not is_offline:
                                    try:
                                        import socket
                                        original_timeout = socket.getdefaulttimeout()
                                        socket.setdefaulttimeout(10) # Relaxed to 10s for slower DNS
                                        try:
                                            text = self.online_recognizer.recognize_google(audio_data, language=lang_code)
                                            if text:
                                                logger.info(f"Recognized (Online) [{lang_code}]: {text}")
                                                event_bus.publish("voice_command", text)
                                                success = True
                                        finally:
                                            socket.setdefaulttimeout(original_timeout)
                                    except sr.UnknownValueError:
                                        logger.debug("Online STT: Could not understand audio")
                                    except (sr.RequestError, Exception) as e:
                                        logger.warning(f"Online STT unavailable or slow: {e}. Falling back.")
                                
                                elif engine == "offline" and self.running:
                                    self.load_whisper_model()
                                    if self.model:
                                        wav_data = io.BytesIO(audio_data.get_wav_data(convert_rate=16000))
                                        # beam_size=1 enables greedy decoding (faster)
                                        # vad_filter=True prevents hallucinations from silence
                                        segments, info = self.model.transcribe(
                                            wav_data, 
                                            beam_size=1, 
                                            language=whisper_lang,
                                            vad_filter=True,
                                            vad_parameters=dict(min_silence_duration_ms=500)
                                        )
                                        text = "".join([s.text for s in segments]).strip()
                                        
                                        if text:
                                            logger.info(f"Recognized (Whisper) [{whisper_lang}]: {text}")
                                            event_bus.publish("voice_command", text)
                                            success = True
                            
                        except sr.WaitTimeoutError:
                            continue
                        except Exception as e:
                            logger.error(f"STT Processing Error: {e}")
                            
            except Exception as e:
                logger.error(f"Microphone Error: {e}")
                import time
                time.sleep(2)

stt_engine = STTEngine()

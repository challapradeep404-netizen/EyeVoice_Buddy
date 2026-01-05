import subprocess
import threading
import queue
import time
from src.core.logger import logger

class TTSEngine:
    def __init__(self):
        self.queue = queue.Queue()
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()

    def speak(self, text):
        """Adds text to the speech queue."""
        if not text:
            return
        logger.info(f"TTS Request: {text}")
        self.queue.put(text)

    def _worker(self):
        """Worker thread that consumes the queue using native Windows PowerShell for reliability."""
        while self.running:
            try:
                text = self.queue.get(timeout=0.5)
                if text is None: break
                
                # Clean text for PowerShell
                clean_text = str(text).replace('"', "'").replace("`", "").strip()
                if not clean_text:
                    self.queue.task_done()
                    continue

                logger.info(f"Speaking (Native): {clean_text[:50]}...")
                
                from src.core.config_manager import config_manager
                lang_code = getattr(config_manager.config.voice, 'language', 'en-US').split('-')[0]
                
                # Using PowerShell System.Speech.Synthesis with Language Hints
                ps_command = (
                    f'Add-Type -AssemblyName System.Speech; '
                    f'$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                    f'try {{ $synth.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::Neutral, [System.Speech.Synthesis.VoiceAge]::NotSet, 0, "{lang_code}") }} catch {{ }}; '
                    f'$synth.Speak("{clean_text}")'
                )
                
                # Run as subprocess to avoid blocking the main app thread
                subprocess.run(["powershell", "-NoProfile", "-Command", ps_command], 
                               capture_output=True, text=True)
                
                self.queue.task_done()
            except queue.Empty:
                pass
            except Exception as e:
                logger.error(f"TTS Native Worker Error: {e}")
                time.sleep(1)

    def stop(self):
        self.running = False
        self.queue.put(None)
        if self.worker_thread.is_alive():
            self.worker_thread.join()

tts_engine = TTSEngine()

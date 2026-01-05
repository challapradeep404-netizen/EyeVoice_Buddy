import joblib
import os
import re
import pyautogui
from PIL import Image
from google import genai
try:
    from gpt4all import GPT4All
    HAS_GPT4ALL = True
except ImportError:
    HAS_GPT4ALL = False
from src.core.logger import logger
from src.core.config_manager import config_manager

class LocalBrain:
    """
    Advanced Intent Classifier using Scikit-Learn, Gemini, and Local LLM.
    """
    def __init__(self, model_path="assets/models/intent_classifier.joblib"):
        self.model_path = model_path
        self.model = None
        self.client = None
        self.local_llm = None
        self.model_name = "gemini-2.5-flash"
        self.temp_screenshot = "assets/temp_screen.png"
        self.load_model()
        self.init_gemini()
        self.init_local_llm()

    def load_model(self):
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                logger.info("ML Intent Classifier loaded.")
            except Exception as e:
                logger.error(f"Failed to load ML model: {e}")
        else:
            logger.warning(f"ML Model not found at {self.model_path}. Fallback to regex or LLM.")

    def init_gemini(self):
        # ... existing ...
        api_key = config_manager.config.voice.gemini_api_key
        if api_key:
            try:
                self.client = genai.Client(api_key=api_key)
                logger.info(f"Gemini LLM Fallback configured (using {self.model_name}).")
            except Exception as e:
                logger.error(f"Failed to configure Gemini: {e}")

    def init_local_llm(self):
        if not HAS_GPT4ALL:
            return
            
        try:
            model_name = getattr(config_manager.config.voice, 'local_model_name', "Llama-3.2-1B-Instruct-Q4_0.gguf")
            model_path = os.path.join(os.getcwd(), "models", "gpt4all")
            os.makedirs(model_path, exist_ok=True)
            
            # Check if model exists before trying to load
            full_path = os.path.join(model_path, model_name)
            if not os.path.exists(full_path):
                logger.warning(f"Local LLM model not found at {full_path}. Disabling Local Brain.")
                self.local_llm = None
                return

            logger.info(f"Initializing Local LLM ({model_name}) in {model_path}...")
            # Set model_path to force local storage, disable download
            self.local_llm = GPT4All(model_name, model_path=model_path, allow_download=False)
            logger.info("Local LLM Ready.")
        except Exception as e:
            logger.error(f"Failed to initialize Local LLM: {e}")
            self.local_llm = None

    def process(self, text: str):
        """Processes text and returns intent and parameters."""
        text = text.lower().strip()
        if not text:
            return {"intent": "unknown", "param": None}

        # 1. explicit Rule-Based Matching (Priority)
        # Use regex to handle variations like "create a meeting", "start meeting", "start a call"
        if re.search(r"(create|start|make|host|join)\s+(a\s+)?(meeting|video call|call|meet)", text):
            return {"intent": "create_meet", "param": None}
        
        if re.search(r"(add|create|schedule)\s+(an\s+)?(event|appointment|reminder)", text):
            return {"intent": "create_event", "param": self.extract_param("create_event", text)}
            
        if re.search(r"upload.*(file|drive|document)", text):
            return {"intent": "upload_drive", "param": self.extract_param("upload_drive", text)}
            
        if re.search(r"open\s+notepad", text):
             return {"intent": "open_app", "param": "notepad"}

        # 2. Try ML Classifier
        intent = "unknown"
        if self.model:
            try:
                intent = self.model.predict([text])[0]
                confidence = 1.0 # LinearSVC doesn't give direct proba easily without calibration
                logger.info(f"Classified intent: {intent}")
                
                # Validation: 'open_app' requires a specific verb trigger to avoid hallucinations
                if intent == "open_app":
                    triggers = ["open", "start", "launch", "run", "go to"]
                    if not any(text.startswith(t) for t in triggers):
                        logger.info(f"Discarding 'open_app' for '{text}' (no trigger verb).")
                        intent = "unknown"

            except Exception as e:
                logger.error(f"Classification error: {e}")

        # 2. Extract parameters if needed
        param = self.extract_param(intent, text)

        # 3. Handle Special Vision Commands
        if any(x in text for x in ["read screen", "what is on my screen", "read the screen", "read my screen", "describe screen"]):
            return self.read_screen()

        # 4. Handle Offline/LLM Fallback
        is_offline = getattr(config_manager.config.voice, 'offline_mode', False)
        lang_code = getattr(config_manager.config.voice, 'language', 'en-US')
        
        # Language mapping for better LLM context
        lang_map = {
            "en-US": "English",
            "hi-IN": "Hindi (हिन्दी)",
            "te-IN": "Telugu (తెలుగు)",
            "es-ES": "Spanish (Español)",
            "fr-FR": "French (Français)",
            "de-DE": "German (Deutsch)",
            "ja-JP": "Japanese (日本語)"
        }
        target_lang = lang_map.get(lang_code, "English")

        if intent == "unknown":
            # A. Try Gemini if online and not in forced offline mode
            if not is_offline and self.client:
                try:
                    logger.info(f"Using Gemini for unknown command [{lang_code}]: {text}")
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=f"You are EyeVoice Buddy, a friendly and helpful AI assistant. "
                                 f"IMPORTANT: You MUST respond ONLY in {target_lang}. "
                                 f"Keep your response natural, conversational, and concise (suitable for voice output). "
                                 f"The user said: {text}"
                    )
                    if response and response.text:
                        return {"intent": "llm_chat", "param": response.text.strip()}
                except Exception as e:
                    logger.error(f"Gemini error, falling back to local: {e}")

            # B. Try Local LLM as primary (if offline) or fallback
            if self.local_llm:
                try:
                    logger.info(f"Using Local LLM for command [{lang_code}]: {text}")
                    with self.local_llm.chat_session():
                        prompt = (
                            f"System: You are EyeVoice Buddy, a helpful assistant. Respond in {target_lang} only. "
                            f"Be natural and friendly, but keep it concise.\n"
                            f"User: {text}\n"
                            f"Assistant:"
                        )
                        response = self.local_llm.generate(prompt, max_tokens=80)
                        return {"intent": "llm_chat", "param": response.strip()}
                except Exception as e:
                    logger.error(f"Local LLM error: {e}")

            return {"intent": "llm_chat", "param": "I'm sorry, I'm having trouble thinking right now."}

        return {"intent": intent, "param": param}

    def read_screen(self):
        """Captures screen and asks Gemini to describe it."""
        if not self.client:
            return {"intent": "llm_chat", "param": "Gemini is not configured for vision."}

        try:
            logger.info("Capturing screen for analysis...")
            # Ensure assets dir exists
            os.makedirs(os.path.dirname(self.temp_screenshot), exist_ok=True)
            
            screenshot = pyautogui.screenshot()
            screenshot.save(self.temp_screenshot)
            
            img = Image.open(self.temp_screenshot)
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[
                    "You are EyeVoice Buddy. Describe what is on the screen for the user. "
                    "Focus on headings, buttons, and important text. "
                    "Keep it structured and easy to understand via voice.",
                    img
                ]
            )
            
            return {"intent": "llm_chat", "param": response.text}
        except Exception as e:
            logger.error(f"Vision error: {e}")
            return {"intent": "llm_chat", "param": "Sorry, I couldn't read the screen right now."}

    def extract_param(self, intent, text):
        """Extracts core parameters from command strings."""
        if intent == "type":
            # Remove "type", "input", etc.
            return re.sub(r"^(type|input|write|enter|tell him|say)\s+", "", text, flags=re.I)
        
        if intent == "open_app":
            app = re.sub(r"^(open|start|launch|run|go to)\s+", "", text, flags=re.I)
            # Remove "app" at end
            return re.sub(r"\s+app$", "", app, flags=re.I).strip()

        if intent == "list_files":
            return None
        
        if intent == "read_file":
            return re.sub(r"^(read|tell me what is in)\s+", "", text, flags=re.I).replace("file", "").strip()

        if intent == "create_file":
            # Heuristic for name and content
            name = re.search(r"named\s+([\w\.]+)", text, re.I)
            content = re.search(r"content\s+(.+)", text, re.I)
            return {
                "name": name.group(1) if name else "new_file.txt",
                "content": content.group(1) if content else "Default content"
            }

        if intent == "play_youtube":
            yt = re.sub(r"^(play|watch|search for)\s+", "", text, flags=re.I)
            yt = re.sub(r"\s+on youtube$", "", yt, flags=re.I).strip()
            return yt

        if intent == "search_web":
            # Extract everything after "search for", "google for", etc.
            query = re.sub(r"^(search|google|look up|search the web for|google for)\s+", "", text, flags=re.I)
            return query.strip()

        # --- Workspace Commands ---
        if intent == "send_email":
            # Heuristic: "Send email to [who] saying [what]"
            to_match = re.search(r"to\s+(\S+@\S+)", text, re.I)
            msg_match = re.search(r"saying\s+(.+)$", text, re.I)
            if not to_match or not msg_match:
                 # Fallback: simple subject/body
                 return None
            return {
                "to": to_match.group(1),
                "subject": "Voice Message from EyeVoice",
                "body": msg_match.group(1)
            }

        if intent == "create_event":
            # Heuristic: "Add event [title] tomorrow at [time]"
            # This is hard to perfect with regex, returning raw text for now or simple "tomorrow" handling
            # Better approach: pass to LLM to structure this JSON
            return text # Returning full text for now, will handle in processor or use LLM

        if intent == "upload_drive":
            # Assumption: User selects file first via GUI or "this file" implies active context
            # For V1, we upload a specific test file or the active screenshot
            return "assets/temp_screen.png" # Upload screenshot by default for "upload this"

        return None

brain = LocalBrain()

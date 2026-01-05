from src.core.logger import logger
from src.core.event_bus import event_bus
from src.voice.tts_engine import tts_engine
from src.automation.mouse_controller import mouse_controller
from src.automation.system_control import system_control
import pyautogui
import re

class CommandProcessor:
    def __init__(self):
        self.is_active = True
        event_bus.subscribe("voice_command", self.process_command)

    def process_command(self, text: str):
        if not self.is_active:
            return
            
        command = text.lower().strip()
        # Normalization: convert spoken punctuation to symbols
        replacements = {
            " dot ": ".", " dot": ".", "dot ": ".",
            " underscore ": "_", " underscore": "_", "underscore ": "_",
            " hyphen ": "-", " hyphen": "-", "hyphen ": "-",
            " dash ": "-", " dash": "-", "dash ": "-",
            " comma ": ",", " comma": ",", "comma ": ",",
            " space ": " ", # Sometimes needed if STT literalizes it
        }
        for word, sym in replacements.items():
            command = command.replace(word, sym)
        
        logger.info(f"Processing Voice Command (Normalized): '{command}'")
        
        # Immediate Acknowledgment for long commands or when using Gemini
        # (Short commands like 'click' already have individual feedback)
        if len(command.split()) > 2:
            tts_engine.speak("OK")
        
        # Immediate Feedback for common intents
        if not command:
            return

        # Basic Mapping
        if any(x in command for x in ["click", "select", "press", "tick"]):
            mouse_controller.click("left_click")
            tts_engine.speak("Clicking")
            
        elif any(x in command for x in ["right", "option"]):
            mouse_controller.click("right_click")
            tts_engine.speak("Right Clicking")
            
        elif "double" in command:
            mouse_controller.click("double_click")
            tts_engine.speak("Double Clicking")
            
        elif "down" in command and ("scroll" in command or "move" in command):
            pyautogui.scroll(-800)
            tts_engine.speak("Scrolling down")
            
        elif "up" in command and ("scroll" in command or "move" in command):
            pyautogui.scroll(800)
            tts_engine.speak("Scrolling up")
            
        elif "type" in command:
            content = command.replace("type", "").strip()
            if content:
                tts_engine.speak(f"Typing {content}")
                pyautogui.write(content + " ", interval=0.1)

        elif "keyboard" in command:
            from src.ui.keyboard_window import get_keyboard
            tts_engine.speak("Opening virtual keyboard")
            event_bus.publish("ui_show_keyboard", True)
            return
                
        elif "volume up" in command:
            system_control.volume_up()
            tts_engine.speak("Volume up")
            
        elif "volume down" in command:
            system_control.volume_down()
            tts_engine.speak("Volume down")
            
        elif "open" in command:
            app = command.replace("open", "").strip()
            if app:
                tts_engine.speak(f"Opening {app}")
                system_control.open_app(app)
        
        elif "read screen" in command or "what is on my screen" in command or "read my screen" in command:
            tts_engine.speak("One moment, I'm analyzing your screen.")
            from src.voice.brain import brain
            result = brain.read_screen()
            tts_engine.speak(result["param"])
            return

        elif "list" in command and ("file" in command or "desktop" in command):
            files = system_control.list_desktop_files()
            if files:
                tts_engine.speak(f"I found {len(files)} files on your desktop: " + ", ".join(files[:5]))
            else:
                tts_engine.speak("I didn't find any files on your desktop.")
            return

        elif "read" in command and "file" in command:
            # Extract filename - very simple heuristic for now
            parts = command.split("file")
            if len(parts) > 1:
                filename = parts[1].strip()
                content = system_control.read_file(filename)
                tts_engine.speak(f"Reading {filename}: " + content[:500])
            return

        elif "create" in command and "file" in command:
            # "create file [name] with content [text]"
            filename = "new_file"
            content = "Default content"
            if "named" in command:
                filename = command.split("named")[1].split("with")[0].strip()
            if "content" in command:
                content = command.split("content")[1].strip()
            
            response = system_control.create_file(filename, content)
            tts_engine.speak(response)
            return

        elif "search" in command or "google" in command:
            # Use regex to find everything AFTER the 'search/google' words and their optional 'for/web' modifiers
            match = re.search(r"(?:search|google)(?:\s+the\s+web\s+for|\s+for|\s+web|\s+google\s+for)?\s+(.*)", command)
            query = match.group(1).strip() if match else command.replace("search", "").replace("google", "").strip()
            if query:
                tts_engine.speak(f"Searching for {query}")
                system_control.search_web(query)
            return

        elif "open" in command or "start" in command or "launch" in command:
             # Extract target name
             match = re.search(r"(?:open|start|launch|run)(?:\s+the\s+)?(?:\s+file|\s+video|\s+audio|\s+app|\s+folder)?\s+(.*)", command)
             target = match.group(1).strip() if match else command.replace("open", "").replace("start", "").replace("launch", "").strip()
             
             if target:
                 # File-context keywords
                 if target.lower() in ["the file", "that file", "this file", "file"]:
                     response = system_control.open_file(target)
                     tts_engine.speak(response)
                 # Filename with extension
                 elif "." in target:
                     response = system_control.open_file(target)
                     tts_engine.speak(response)
                 # Otherwise it's an app
                 else:
                     tts_engine.speak(f"Opening {target}")
                     system_control.open_app(target)
             return

        elif "email" in command or "mail" in command:
            from src.automation.workspace_manager import workspace_manager
            tts_engine.speak("Checking your emails.")
            emails = workspace_manager.get_unread_emails()
            if isinstance(emails, list):
                tts_engine.speak(f"You have {len(emails)} unread emails. Here are the top subjects.")
                for email in emails:
                    tts_engine.speak(email)
            else:
                tts_engine.speak(emails)
            return

        elif "schedule" in command or "calendar" in command or "events" in command:
            from src.automation.workspace_manager import workspace_manager
            tts_engine.speak("Checking your calendar.")
            events = workspace_manager.get_upcoming_events()
            if isinstance(events, list):
                tts_engine.speak(f"I found {len(events)} upcoming events.")
                for event in events:
                    tts_engine.speak(event)
            else:
                tts_engine.speak(events)
            return

        elif "create" in command and ("document" in command or "doc" in command):
            from src.automation.workspace_manager import workspace_manager
            title = command.replace("create", "").replace("document", "").replace("doc", "").strip() or "Untitled Document"
            tts_engine.speak(f"Creating a new Google Document named {title}")
            response, url = workspace_manager.create_doc(title)
            tts_engine.speak(response)
            if url:
                import webbrowser
                webbrowser.open(url)
            return

        elif "list" in command and ("file" in command or "desktop" in command or "document" in command or "drive" in command):
            if "drive" in command:
                from src.automation.workspace_manager import workspace_manager
                tts_engine.speak("Checking your Google Drive.")
                files = workspace_manager.list_drive_files()
                if isinstance(files, list):
                    tts_engine.speak(f"I found {len(files)} files in your drive: " + ", ".join(files[:5]))
                else:
                    tts_engine.speak(files)
                return

            directory = None
            if "document" in command: directory = "Documents"
            elif "desktop" in command: directory = "Desktop"
            
            files = system_control.list_files(directory)
            if isinstance(files, list) and files:
                tts_engine.speak(f"I found {len(files)} files: " + ", ".join(files[:5]))
            else:
                tts_engine.speak(files if isinstance(files, str) else "I didn't find any files.")
            return

        elif "help" in command:
            tts_engine.speak("You can say: check my emails, what's on my schedule, create a document, list files, or open an app.")
            
        else:
            # Fallback to Brain for intent classification
            from src.voice.brain import brain
            result = brain.process(command)
            intent = result["intent"]
            param = result["param"]
            
            if intent == "volume_up":
                system_control.volume_up()
                tts_engine.speak("Raising volume")
            elif intent == "volume_down":
                system_control.volume_down()
                tts_engine.speak("Lowering volume")
            elif intent == "open_app":
                system_control.open_app(param)
                tts_engine.speak(f"Opening {param}")
            elif intent == "search_web":
                system_control.search_web(param)
                tts_engine.speak(f"Searching for {param}")
            elif intent == "play_youtube":
                tts_engine.speak(f"Looking for {param} on YouTube")
                system_control.play_youtube(param)
            elif intent == "browser_new_tab":
                system_control.browser_control("new_tab")
                tts_engine.speak("Opening new tab")
            elif intent == "browser_close_tab":
                system_control.browser_control("close_tab")
                tts_engine.speak("Closing tab")
            elif intent == "browser_back":
                system_control.browser_control("back")
                tts_engine.speak("Going back")
            elif intent == "type" and param:
                tts_engine.speak(f"Typing {param}")
                pyautogui.write(param + " ")
            elif intent == "save_file":
                pyautogui.hotkey('ctrl', 's')
                tts_engine.speak("Saving")
            elif intent == "exit":
                tts_engine.speak("Shutting down")
                event_bus.publish("app_quit", True)
            elif intent == "left_click":
                mouse_controller.click("left_click")
                tts_engine.speak("Clicking")
            elif intent == "right_click":
                mouse_controller.click("right_click")
                tts_engine.speak("Right Clicking")
            elif intent == "double_click":
                mouse_controller.click("double_click")
                tts_engine.speak("Double Clicking")
            elif intent == "scroll_down":
                pyautogui.scroll(-800)
                tts_engine.speak("Scrolling down")
            elif intent == "scroll_up":
                pyautogui.scroll(800)
                tts_engine.speak("Scrolling up")
            elif intent == "list_files":
                files = system_control.list_desktop_files()
                if files:
                    tts_engine.speak(f"Desktop files: {', '.join(files[:5])}")
                else:
                    tts_engine.speak("Your desktop is empty.")
            elif intent == "read_file" and param:
                content = system_control.read_file(param)
                tts_engine.speak(f"Reading {param}: {content[:500]}")
            elif intent == "create_file" and isinstance(param, dict):
                response = system_control.create_file(param["name"], param["content"])
                tts_engine.speak(response)
            elif intent == "send_email":
                if isinstance(param, dict):
                    from src.automation.workspace_manager import workspace_manager
                    tts_engine.speak(f"Sending email to {param['to']}")
                    resp = workspace_manager.send_email(param['to'], param['subject'], param['body'])
                    tts_engine.speak(resp)
                else:
                    tts_engine.speak("I didn't catch the recipient or message.")

            elif intent == "create_event":
                from src.automation.workspace_manager import workspace_manager
                # For V1, using "Tomorrow at 10am" generic title
                tts_engine.speak("Adding event to calendar.")
                # TODO: Parse time from param. Falling back to simple default for now.
                import datetime
                tomorrow = (datetime.datetime.utcnow() + datetime.timedelta(days=1)).replace(hour=10, minute=0).isoformat()
                resp = workspace_manager.add_event(param or "New Event", tomorrow)
                tts_engine.speak(resp)

            elif intent == "upload_drive":
                from src.automation.workspace_manager import workspace_manager
                tts_engine.speak("Uploading file to Google Drive.")
                resp = workspace_manager.upload_file(param)
                tts_engine.speak(resp)

            elif intent == "create_meet":
                from src.automation.workspace_manager import workspace_manager
                tts_engine.speak("Creating Google Meet link.")
                resp = workspace_manager.create_meet()
                tts_engine.speak(resp)
            
            elif intent == "llm_chat" and param:
                # Direct response from LLM
                tts_engine.speak(param)
            else:
                logger.info(f"No match for command: {command}")

command_processor = CommandProcessor()

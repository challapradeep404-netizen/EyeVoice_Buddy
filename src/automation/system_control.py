import os
import subprocess
from pathlib import Path
from src.core.logger import logger

try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    from ctypes import cast, POINTER
    HAS_PYCAW = True
except ImportError:
    HAS_PYCAW = False
    logger.warning("Pycaw not installed, volume control will be disabled.")

class SystemControl:
    def __init__(self):
        self.desktop_path = str(Path.home() / "Desktop")
        self.documents_path = str(Path.home() / "Documents")
        self.last_created_file = None  # Track most recently created file
        self.volume = None
        if HAS_PYCAW:
            try:
                devices = AudioUtilities.GetSpeakers()
                self.volume = devices.EndpointVolume
            except Exception as e:
                logger.error(f"Failed to initialize volume control: {e}")

    def _resolve_path(self, path_str: str):
        """Helper to resolve a path string to an absolute path with fuzzy extension matching."""
        path = Path(path_str)
        if path.is_absolute() and path.exists():
            return path
            
        common_folders = [self.desktop_path, self.documents_path, str(Path.home() / "Downloads"), str(Path.home() / "Music"), str(Path.home() / "Videos")]
        common_exts = ["", ".txt", ".mp3", ".mp4", ".docx", ".pdf", ".png", ".jpg", ".jpeg"]
        
        # Try exact and with common extensions in all common folders
        for folder in common_folders:
            for ext in common_exts:
                test_path = Path(folder) / (path_str + ext)
                if test_path.exists():
                    return test_path
        
        # Fallback to desktop for new files
        return Path(self.desktop_path) / path_str

    def list_files(self, directory: str = None):
        """Lists files in a given directory or desktop."""
        try:
            target = Path(directory) if directory else Path(self.desktop_path)
            if not target.is_absolute():
                # Check if it's a common folder name
                if target.name.lower() == "documents":
                    target = Path(self.documents_path)
                elif target.name.lower() == "desktop":
                    target = Path(self.desktop_path)
                else:
                    target = Path(self.desktop_path)
            
            if not target.exists():
                return f"Directory {target} does not exist."
                
            files = [f.name for f in target.iterdir() if f.is_file()]
            return files
        except Exception as e:
            logger.error(f"List Files Error: {e}")
            return []

    def list_desktop_files(self):
        """Lists files on the desktop (alias for list_files with no args)."""
        return self.list_files()

    def read_file(self, filename: str):
        """Reads content from a file."""
        try:
            path = self._resolve_path(filename)
            if not path.exists() and "." not in filename:
                path = self._resolve_path(filename + ".txt")
            
            if path.exists():
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            return f"File {filename} not found."
        except Exception as e:
            logger.error(f"Read File Error: {e}")
            return f"Error reading file: {e}"

    def open_file(self, filename: str):
        """Opens a file (audio, video, text, etc.) with the default OS application."""
        try:
            # Smart context: "the file" means last created file
            if filename.lower().strip() in ["the file", "that file", "this file"]:
                if self.last_created_file and Path(self.last_created_file).exists():
                    path = Path(self.last_created_file)
                    logger.info(f"Opening last created file: {path}")
                    os.startfile(str(path))
                    return f"Opening {path.name}"
                else:
                    return "No recent file to open. Please specify a filename."
            
            path = self._resolve_path(filename)
            if not path.exists():
                return f"Could not find {filename} to open."
            
            logger.info(f"Opening file: {path}")
            os.startfile(str(path))
            return f"Opening {path.name}"
        except Exception as e:
            logger.error(f"Open File Error: {e}")
            return f"Error opening file: {e}"

    def create_file(self, filename: str, content: str):
        """Creates a new file."""
        try:
            path = self._resolve_path(filename)
            if not path.suffix and "." not in filename:
                path = path.with_suffix(".txt")
                
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # Remember this file for context-aware commands
            self.last_created_file = str(path)
            
            logger.info(f"Created file: {path}")
            return f"Successfully created {path.name}"
        except Exception as e:
            logger.error(f"Create File Error: {e}")
            return f"Error creating file: {e}"

    def set_volume(self, level: int):
        """Sets volume level (0-100)."""
        if not self.volume:
            return
        try:
            val = max(0.0, min(1.0, level / 100.0))
            self.volume.SetMasterVolumeLevelScalar(val, None)
            logger.info(f"Volume set to {level}%")
        except Exception as e:
            logger.error(f"Set Volume Error: {e}")

    def volume_up(self):
        if not self.volume: return
        try:
            current = self.volume.GetMasterVolumeLevelScalar()
            self.set_volume(int((current + 0.1) * 100))
        except: pass

    def volume_down(self):
        if not self.volume: return
        try:
            current = self.volume.GetMasterVolumeLevelScalar()
            self.set_volume(int((current - 0.1) * 100))
        except: pass

    def search_web(self, query: str):
        """Searches the web for a given query."""
        if not query:
            logger.warning("Empty query passed to search_web.")
            return
            
        import webbrowser
        from urllib.parse import quote
        url = f"https://www.google.com/search?q={quote(str(query))}"
        webbrowser.open(url)
        logger.info(f"Searching web for: {query}")

    def play_youtube(self, query: str):
        """Plays a video on YouTube by automatically selecting the first result."""
        import webbrowser
        import urllib.request
        import re
        from urllib.parse import quote
        
        logger.info(f"Direct Play: Searching YouTube for: {query}")
        try:
            # We fetch the search results page ourselves
            search_url = f"https://www.youtube.com/results?search_query={quote(query)}"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            req = urllib.request.Request(search_url, headers=headers)
            
            with urllib.request.urlopen(req) as response:
                html = response.read().decode()
                # Find the first video ID
                video_ids = re.findall(r"watch\?v=(\S{11})", html)
                
                if video_ids:
                    video_url = f"https://www.youtube.com/watch?v={video_ids[0]}"
                    logger.info(f"Direct Play: Found video - {video_url}")
                    webbrowser.open(video_url)
                else:
                    raise Exception("No video IDs found in HTML.")
        except Exception as e:
            logger.warning(f"YouTube Direct Search failed ({e}), falling back to search page.")
            url = f"https://www.youtube.com/results?search_query={quote(query)}"
            webbrowser.open(url)

    def browser_control(self, action: str):
        """Performs browser actions like new tab, back, etc."""
        import pyautogui
        logger.info(f"Browser action: {action}")
        if action == "new_tab":
            pyautogui.hotkey('ctrl', 't')
        elif action == "close_tab":
            pyautogui.hotkey('ctrl', 'w')
        elif action == "back":
            pyautogui.hotkey('alt', 'left')
        elif action == "next_tab":
            pyautogui.hotkey('ctrl', 'tab')
        elif action == "prev_tab":
            pyautogui.hotkey('ctrl', 'shift', 'tab')

    def open_app(self, app_name: str):
        """Simple app launcher and URL opener."""
        import webbrowser
        try:
            app_name = app_name.lower().strip()
            # Common mappings and natural language aliases
            apps = {
                "browser": "start msedge",
                "edge": "start msedge",
                "microsoft edge": "start msedge",
                "microsoft it": "start msedge",
                "it": "start msedge",
                "chrome": "start chrome",
                "google chrome": "start chrome",
                "notepad": "notepad",
                "not bad": "notepad",
                "calculator": "calc",
                "calc": "calc",
                "youtube": "https://www.youtube.com",
                "google": "https://www.google.com",
                "settings": "start ms-settings:",
                "sittings": "start ms-settings:",
                "control panel": "control",
                "task manager": "taskmgr",
                "paint": "mspaint",
                "word": "start winword",
                "excel": "start excel"
            }
            
            target = apps.get(app_name, app_name)
            
            if target.startswith("http"):
                webbrowser.open(target)
                logger.info(f"Opened URL: {target}")
            else:
                # construction for Windows 'start'
                if " " in target and not target.startswith("start"):
                    cmd = f'start "" "{target}"'
                else:
                    cmd = target
                    
                subprocess.Popen(cmd, shell=True)
                logger.info(f"Opened app with command: {cmd}")
        except Exception as e:
            logger.error(f"Open App Error: {e}")

system_control = SystemControl()

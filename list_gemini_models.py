from google import genai
from src.core.config_manager import config_manager
import os

def list_models():
    api_key = config_manager.config.voice.gemini_api_key
    if not api_key:
        print("Error: No API key found in settings.json")
        return

    try:
        client = genai.Client(api_key=api_key)
        print("Listing available models (generate_content support):")
        for m in client.models.list():
            print(f"Name: {m.name}, Display: {m.display_name}")
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_models()

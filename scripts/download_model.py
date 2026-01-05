
import os
import sys
from gpt4all import GPT4All

def download_llama():
    model_name = "Llama-3.2-1B-Instruct-Q4_0.gguf"
    model_dir = os.path.join(os.getcwd(), "models", "gpt4all")
    os.makedirs(model_dir, exist_ok=True)
    
    print(f"Starting download for {model_name}...")
    print(f"Target directory: {model_dir}")
    print("This may take a while depending on your internet connection...")
    
    try:
        # allow_download=True is default, but we specify it for clarity
        model = GPT4All(model_name, model_path=model_dir, allow_download=True)
        print("\nSUCCESS! Model downloaded successfully.")
        print(f"Location: {os.path.join(model_dir, model_name)}")
    except Exception as e:
        print(f"\nERROR: Failed to download model: {e}")

if __name__ == "__main__":
    download_llama()

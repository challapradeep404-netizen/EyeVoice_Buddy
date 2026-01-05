import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from src.core.logger import logger

# Dataset: Intent -> List of Utterances
data = {
    "volume_up": [
        "increase volume", "volume up", "make it louder", "raise the volume", 
        "sound up", "turn it up", "higher volume", "increase sound"
    ],
    "volume_down": [
        "decrease volume", "volume down", "make it quieter", "lower the volume", 
        "sound down", "turn it down", "softer", "lower sound"
    ],
    "open_app": [
        "open notepad", "start calculator", "launch chrome", "run settings", 
        "open browser", "start word", "open excel", "launch paint", 
        "open calculator", "start notepad", "run calculator"
    ],
    "search_web": [
        "search for weather on google", "google what is the capital of france", 
        "search on internet for pizza", "look up recipes on web", 
        "search for how to code in python", "google news today"
    ],
    "play_youtube": [
        "play music on youtube", "play cat videos", "search for songs on youtube", 
        "open youtube and play rock music", "play trailer on youtube", 
        "watch videos about space"
    ],
    "click": [
        "click", "left click", "select this", "press the button", "tick", "check", "click here"
    ],
    "right_click": [
        "right click", "option menu", "show options", "open context menu"
    ],
    "double_click": [
        "double click", "double press", "open this file"
    ],
    "scroll_up": [
        "scroll up", "move up", "go up the page", "page up"
    ],
    "scroll_down": [
        "scroll down", "move down", "go down the page", "page down"
    ],
    "type": [
        "type hello world", "input my name is alex", "write this is a test", 
        "enter text here", "type some words"
    ],
    "browser_new_tab": [
        "new tab", "open a new tab", "create tab", "another tab"
    ],
    "browser_close_tab": [
        "close tab", "shut this tab", "exit tab"
    ],
    "browser_back": [
        "go back", "previous page", "back on browser"
    ],
    "save": [
        "save the file", "save this", "save document", "ctrl s"
    ],
    "exit": [
        "exit app", "quit program", "shut down buddy", "close everything", "turn off assistant"
    ],
    "unknown": [
        "hello", "how are you", "who made you", "tell me a joke", "what is the time", 
        "who is the president", "good morning", "nice to meet you"
    ]
}

def train_model():
    X = []
    y = []
    
    for intent, utterances in data.items():
        for text in utterances:
            X.append(text.lower())
            y.append(intent)
            
    # Pipeline: TF-IDF -> LinearSVC (fast and effective for small text datasets)
    model = Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1, 2))),
        ('clf', LinearSVC(dual=False, random_state=42))
    ])
    
    logger.info("Training intent classifier...")
    model.fit(X, y)
    
    # Check accuracy on training data
    accuracy = model.score(X, y)
    logger.info(f"Training accuracy: {accuracy*100:.2f}%")
    
    # Save the model
    save_path = "assets/models/intent_classifier.joblib"
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    joblib.dump(model, save_path)
    logger.info(f"Model saved to {save_path}")

if __name__ == "__main__":
    train_model()

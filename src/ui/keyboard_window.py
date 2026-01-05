from PySide6.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QPushButton, QApplication)
from PySide6.QtCore import Qt, Signal
import pyautogui
from src.ui.modern_style import MODERN_STYLESHEET

class VirtualKeyboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EyeVoice Keyboard")
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet(MODERN_STYLESHEET + """
            QWidget {
                background-color: rgba(26, 28, 35, 230);
                border-radius: 20px;
                border: 2px solid #3d4455;
            }
            QPushButton {
                background-color: #252831;
                color: white;
                font-size: 20px;
                font-weight: bold;
                border-radius: 10px;
                min-width: 60px;
                min-height: 60px;
            }
            QPushButton:hover {
                background-color: #3d4455;
            }
            QPushButton#KeySpecial {
                background-color: #3e4fed;
            }
        """)
        
        self.layout = QVBoxLayout(self)
        self.grid = QGridLayout()
        self.grid.setSpacing(10)
        
        keys = [
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/'],
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
        ]
        
        for r, row in enumerate(keys):
            for c, key in enumerate(row):
                btn = QPushButton(key)
                btn.clicked.connect(lambda _, k=key: self.press_key(k))
                self.grid.addWidget(btn, r, c)
        
        # Bottom Row
        self.btn_space = QPushButton("SPACE")
        self.btn_space.setMinimumWidth(300)
        self.btn_space.clicked.connect(lambda: self.press_key("space"))
        self.grid.addWidget(self.btn_space, 4, 2, 1, 5)
        
        self.btn_back = QPushButton("⌫")
        self.btn_back.setObjectName("KeySpecial")
        self.btn_back.clicked.connect(lambda: self.press_key("backspace"))
        self.grid.addWidget(self.btn_back, 4, 7, 1, 1)
        
        self.btn_enter = QPushButton("⏎")
        self.btn_enter.setObjectName("KeySpecial")
        self.btn_enter.clicked.connect(lambda: self.press_key("enter"))
        self.grid.addWidget(self.btn_enter, 4, 8, 1, 1)
        
        self.btn_close = QPushButton("✕")
        self.btn_close.setStyleSheet("background-color: #ff6b6b;")
        self.btn_close.clicked.connect(self.hide)
        self.grid.addWidget(self.btn_close, 4, 0, 1, 1)
        
        self.layout.addLayout(self.grid)
        self.resize(800, 400)

    def press_key(self, key):
        if key == "space":
            pyautogui.press("space")
        elif key == "backspace":
            pyautogui.press("backspace")
        elif key == "enter":
            pyautogui.press("enter")
        else:
            pyautogui.write(key.lower())

    def show_at_bottom(self):
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2, screen.height() - self.height() - 50)
        self.show()

# Global instance
keyboard_window = None

def get_keyboard():
    global keyboard_window
    if keyboard_window is None:
        keyboard_window = VirtualKeyboard()
    return keyboard_window

import cv2
import numpy as np
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QStackedWidget, QFrame, 
                               QGridLayout, QSpacerItem, QSizePolicy, QCheckBox, 
                               QDoubleSpinBox, QFormLayout, QStatusBar, QLineEdit, QComboBox)
from PySide6.QtCore import QTimer, Qt, Signal, QObject
from PySide6.QtGui import QImage, QPixmap, QFont
import time

from src.core.logger import logger
from src.core.config_manager import config_manager
from src.core.event_bus import event_bus
from src.vision.eye_tracker import eye_tracker
from src.vision.gesture_detector import GestureDetector
from src.automation.mouse_controller import mouse_controller
from src.ui.modern_style import MODERN_STYLESHEET

class UiBridge(QObject):
    """Bridges background events to the UI thread using signals."""
    voice_command_received = Signal(str)
    show_requested = Signal()
    quit_requested = Signal()
    keyboard_requested = Signal()

    def __init__(self):
        super().__init__()
        # Subscribe to EventBus and emit signals
        event_bus.subscribe("voice_command", self.voice_command_received.emit)
        event_bus.subscribe("ui_show", self.show_requested.emit)
        event_bus.subscribe("app_quit", self.quit_requested.emit)
        event_bus.subscribe("ui_show_keyboard", self.keyboard_requested.emit)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EyeVoice Buddy Dashboard")
        self.resize(1150, 800)
        self.setStyleSheet(MODERN_STYLESHEET)
        
        # Core Components
        self.gesture_detector = GestureDetector()
        self.config = config_manager.config
        
        # UI Setup
        self.setup_ui()
        
        # Background Timer (30 FPS logic)
        self.logic_timer = QTimer()
        self.logic_timer.timeout.connect(self.background_logic)
        self.logic_timer.start(33)
        
        # Auto-start Eye Tracking if configured
        if getattr(self.config.eye_tracking, 'auto_start', False):
            QTimer.singleShot(1000, self.toggle_eye_tracking_on)
        
        # Threading Bridge
        self.bridge = UiBridge()
        self.bridge.voice_command_received.connect(self.on_voice_command, Qt.QueuedConnection)
        self.bridge.show_requested.connect(self.show_normal, Qt.QueuedConnection)
        self.bridge.quit_requested.connect(self.close, Qt.QueuedConnection)
        self.bridge.keyboard_requested.connect(self.on_show_keyboard, Qt.QueuedConnection)

    def setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # 1. Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(240)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        
        title = QLabel("EYEVOICE ✨")
        title.setObjectName("SidebarTitle")
        self.sidebar_layout.addWidget(title)
        
        self.nav_buttons = []
        self.create_nav_btn("📊 Dashboard", 0, True)
        self.create_nav_btn("🎙️ Voice Logs", 1)
        self.create_nav_btn("🎯 Diagnostics", 2)
        self.create_nav_btn("⚙️ Settings", 3)
        self.create_nav_btn("👤 Profile", 4)
        
        self.sidebar_layout.addStretch()
        
        btn_exit = QPushButton("❌ Exit Application")
        btn_exit.setObjectName("NavButton")
        btn_exit.setStyleSheet("color: #ff6b6b;")
        btn_exit.clicked.connect(self.close)
        self.sidebar_layout.addWidget(btn_exit)
        
        self.main_layout.addWidget(self.sidebar)
        
        # 2. Content Area
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("ContentArea")
        
        self.page_dashboard = self.init_dashboard()
        self.page_voice = self.init_voice_page()
        self.page_eye_diag = self.init_eye_page()
        self.page_settings = self.init_settings_page()
        self.page_profile = self.init_profile_page()
        
        self.content_stack.addWidget(self.page_dashboard)
        self.content_stack.addWidget(self.page_voice)
        self.content_stack.addWidget(self.page_eye_diag)
        self.content_stack.addWidget(self.page_settings)
        self.content_stack.addWidget(self.page_profile)
        
        self.main_layout.addWidget(self.content_stack)

    def create_nav_btn(self, name, index, checked=False):
        btn = QPushButton(name)
        btn.setObjectName("NavButton")
        btn.setCheckable(True)
        btn.setChecked(checked)
        btn.clicked.connect(lambda: self.switch_page(index))
        self.sidebar_layout.addWidget(btn)
        self.nav_buttons.append(btn)

    def switch_page(self, index):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        self.content_stack.setCurrentIndex(index)

    def init_dashboard(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("System Overview")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Welcome back, monitoring inputs in real-time.")
        subtitle.setObjectName("PageSubtitle")
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
        
        # Grid layout for information cards
        grid = QGridLayout()
        grid.setSpacing(24)
        
        # 1. Primary Status Card
        c1 = QFrame()
        c1.setObjectName("GradientCard")
        c1_layout = QVBoxLayout(c1)
        c1_title = QLabel("System Status")
        c1_title.setObjectName("GradientCardTitle")
        self.lbl_overall_status = QLabel("Active ✨")
        self.lbl_overall_status.setObjectName("GradientCardValue")
        c1_desc = QLabel("Everything is running smoothly.")
        c1_desc.setObjectName("CardDesc")
        c1_desc.setStyleSheet("color: #333;")
        c1_layout.addWidget(c1_title)
        c1_layout.addWidget(self.lbl_overall_status)
        c1_layout.addWidget(c1_desc)
        grid.addWidget(c1, 0, 0)
        
        # 2. AI Model Card
        c2 = self.create_stat_card("AI Assistant 🤖", "Offline", "Llama 3.2 Local")
        self.lbl_ai_status = c2.findChild(QLabel, "CardValue")
        self.lbl_ai_model = c2.findChild(QLabel, "CardDesc")
        if not getattr(self.config.voice, 'offline_mode', False):
            self.lbl_ai_status.setText("Online")
            self.lbl_ai_model.setText("Gemini 2.5 Flash")
        grid.addWidget(c2, 0, 1)
        
        # 3. Last Command Card
        c3 = self.create_stat_card("Last Voice 🎙️", "None", "Waiting for command...")
        self.lbl_last_cmd = c3.findChild(QLabel, "CardValue")
        self.lbl_last_cmd.setStyleSheet("font-size: 18px;")
        grid.addWidget(c3, 0, 2)
        
        # 4. Quick Actions
        c4 = QFrame()
        c4.setObjectName("Card")
        c4_layout = QVBoxLayout(c4)
        c4_title = QLabel("Quick Actions ⚡")
        c4_title.setObjectName("CardTitle")
        self.btn_toggle_eye = QPushButton("🚀 Start Eye Tracking")
        self.btn_toggle_eye.setObjectName("PrimaryButton")
        self.btn_toggle_eye.setCheckable(True)
        self.btn_toggle_eye.clicked.connect(self.toggle_eye_tracking)
        
        btn_calib = QPushButton("🎯 Recalibrate Center")
        btn_calib.setObjectName("PrimaryButton")
        btn_calib.setStyleSheet("background-color: #1f2229; color: white;")
        btn_calib.clicked.connect(self.on_calibrate)
        
        self.btn_keyboard = QPushButton("⌨️ Open Virtual Keyboard")
        self.btn_keyboard.setObjectName("PrimaryButton")
        self.btn_keyboard.setStyleSheet("background-color: #3e4fed; color: white;")
        self.btn_keyboard.clicked.connect(self.on_show_keyboard)
        
        c4_layout.addWidget(c4_title)
        c4_layout.addWidget(self.btn_toggle_eye)
        c4_layout.addWidget(btn_calib)
        c4_layout.addWidget(self.btn_keyboard)
        grid.addWidget(c4, 1, 0)
        
        # 5. Gaze Monitoring
        c5 = self.create_stat_card("Gaze Tracking 📍", "(0, 0)", "Real-time screen position")
        self.lbl_gaze_coords = c5.findChild(QLabel, "CardValue")
        grid.addWidget(c5, 1, 1)
        
        # 6. Gesture Log
        c6 = self.create_stat_card("Last Gesture ⚡", "None", "Blink detection active")
        self.lbl_last_gesture = c6.findChild(QLabel, "CardValue")
        grid.addWidget(c6, 1, 2)
        
        layout.addLayout(grid)
        layout.addStretch()
        return page

    def create_stat_card(self, title, value, desc):
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        t_lbl = QLabel(title); t_lbl.setObjectName("CardTitle")
        v_lbl = QLabel(value); v_lbl.setObjectName("CardValue")
        d_lbl = QLabel(desc); d_lbl.setObjectName("CardDesc")
        card_layout.addWidget(t_lbl)
        card_layout.addWidget(v_lbl)
        card_layout.addWidget(d_lbl)
        card_layout.addStretch()
        return card

    def init_voice_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 40, 40, 40)
        title = QLabel("Voice Activity 🎙️")
        title.setObjectName("PageTitle")
        desc = QLabel("Historical log of spoken commands.")
        desc.setObjectName("PageSubtitle")
        layout.addWidget(title); layout.addWidget(desc)
        
        self.log_list = QLabel("<i>Awaiting commands...</i>")
        self.log_list.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.log_list.setStyleSheet("background-color: #14161b; border: 1px solid #1f2229; padding: 24px; border-radius: 20px; color: #9499a1;")
        self.log_list.setMinimumHeight(400)
        layout.addWidget(self.log_list)
        layout.addStretch()
        self.command_history = []
        return page

    def init_eye_diag(self):
        # Implementation of eye page if needed
        pass

    def init_eye_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 40, 40, 40)
        title = QLabel("Tracking Diagnostics 🎯")
        title.setObjectName("PageTitle")
        desc = QLabel("Detailed metrics for calibration and stability.")
        desc.setObjectName("PageSubtitle")
        layout.addWidget(title); layout.addWidget(desc)
        
        stats = QGridLayout()
        stats.addWidget(self.create_stat_card("Frame Rate", "30 FPS", "Real-time processing speed"), 0, 0)
        stats.addWidget(self.create_stat_card("Jitter Level", "Low", "Stabilization active"), 0, 1)
        layout.addLayout(stats)
        layout.addStretch()
        return page

    def init_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 40, 40, 40)
        title = QLabel("System Settings ⚙️")
        title.setObjectName("PageTitle")
        layout.addWidget(title)
        
        form = QFormLayout()
        form.setSpacing(20)
        self.chk_eye_enabled = QCheckBox("Enable Eye Tracking Mouse Control")
        self.chk_eye_enabled.setChecked(self.config.eye_tracking.enabled)
        form.addRow(self.chk_eye_enabled)
        
        self.spin_smooth = QDoubleSpinBox()
        self.spin_smooth.setRange(0.1, 0.9)
        self.spin_smooth.setSingleStep(0.05)
        self.spin_smooth.setValue(self.config.eye_tracking.smooth_factor)
        form.addRow("Mouse Smoothing:", self.spin_smooth)
        
        self.chk_auto_start = QCheckBox("Auto-start Tracking on Launch")
        self.chk_auto_start.setChecked(getattr(self.config.eye_tracking, 'auto_start', False))
        form.addRow(self.chk_auto_start)
        
        self.chk_offline = QCheckBox("Forced Offline Mode (Local AI)")
        self.chk_offline.setChecked(getattr(self.config.voice, 'offline_mode', False))
        form.addRow(self.chk_offline)
        
        self.combo_stt_priority = QComboBox()
        self.combo_stt_priority.addItems(["Online First (Google)", "Offline First (Whisper)"])
        prio = getattr(self.config.voice, 'primary_stt', 'online')
        self.combo_stt_priority.setCurrentIndex(0 if prio == 'online' else 1)
        form.addRow("Primary Engine:", self.combo_stt_priority)
        
        # Language Selector
        self.combo_lang = QComboBox()
        self.languages = {
            "English (US)": "en-US",
            "Hindi (हिन्दी)": "hi-IN",
            "Telugu (తెలుగు)": "te-IN",
            "Spanish (Español)": "es-ES",
            "French (Français)": "fr-FR",
            "German (Deutsch)": "de-DE",
            "Japanese (日本語)": "ja-JP"
        }
        self.combo_lang.addItems(self.languages.keys())
        
        # Set current selection
        current_lang = getattr(self.config.voice, 'language', "en-US")
        for i, (name, code) in enumerate(self.languages.items()):
            if code == current_lang:
                self.combo_lang.setCurrentIndex(i)
                break
        
        form.addRow("Assistant Language:", self.combo_lang)
        
        layout.addLayout(form)
        
        btn_save = QPushButton("💾 Save Changes")
        btn_save.setObjectName("PrimaryButton")
        btn_save.setFixedWidth(200)
        btn_save.clicked.connect(self.save_settings)
        layout.addWidget(btn_save)
        
        layout.addStretch()
        return page

    def init_profile_page(self):
        from src.ui.profile_page import ProfilePage
        return ProfilePage()

    def save_settings(self):
        self.config.eye_tracking.enabled = self.chk_eye_enabled.isChecked()
        self.config.eye_tracking.smooth_factor = self.spin_smooth.value()
        self.config.eye_tracking.auto_start = self.chk_auto_start.isChecked()
        self.config.voice.offline_mode = self.chk_offline.isChecked()
        self.config.voice.primary_stt = "online" if self.combo_stt_priority.currentIndex() == 0 else "offline"
        
        # Save Language
        lang_name = self.combo_lang.currentText()
        self.config.voice.language = self.languages.get(lang_name, "en-US")
        
        config_manager.save_config(self.config)
        self.statusBar().showMessage("Settings saved successfully! ✅")

    def toggle_eye_tracking(self):
        if self.btn_toggle_eye.isChecked():
            self.toggle_eye_tracking_on()
        else:
            self.toggle_eye_tracking_off()

    def toggle_eye_tracking_on(self):
        eye_tracker.start()
        self.btn_toggle_eye.setChecked(True)
        self.btn_toggle_eye.setText("🛑 Stop Tracking")
        logger.info("Eye tracking started automatically or by user.")

    def toggle_eye_tracking_off(self):
        eye_tracker.stop()
        self.btn_toggle_eye.setChecked(False)
        self.btn_toggle_eye.setText("🚀 Start Eye Tracking")
        logger.info("Eye tracking stopped.")

    def background_logic(self):
        if not eye_tracker.running:
            return
        try:
            frame, iris_pos, landmarks = eye_tracker.process_frame()
            if frame is not None:
                if landmarks:
                    gesture = self.gesture_detector.detect(landmarks, frame.shape)
                    if gesture:
                        self.lbl_last_gesture.setText(f"{gesture} ⚡")
                        mouse_controller.click(gesture)
                if iris_pos and self.config.eye_tracking.enabled:
                     sx, sy = eye_tracker.map_to_screen(iris_pos[0], iris_pos[1])
                     mouse_controller.move(sx, sy)
                     self.lbl_gaze_coords.setText(f"({sx}, {sy})")
        except Exception as e:
            logger.error(f"Logic Error: {e}")

    def on_voice_command(self, text):
        self.lbl_last_cmd.setText(text[:30] + "..." if len(text) > 30 else text)
        self.command_history.append(f"• {text}")
        if len(self.command_history) > 12: self.command_history.pop(0)
        self.log_list.setText("<br>".join(reversed(self.command_history)))

    def on_calibrate(self):
        from src.voice.tts_engine import tts_engine
        self.lbl_overall_status.setText("Calibrating... 🎯")
        eye_tracker.reset_calibration()
        tts_engine.speak("Calibration active. Look at center, then corners.")
        QTimer.singleShot(4000, lambda: self.lbl_overall_status.setText("Active ✨"))

    def on_show_keyboard(self):
        from src.ui.keyboard_window import get_keyboard
        get_keyboard().show_at_bottom()

    def show_normal(self, _=None):
        self.show(); self.activateWindow()

    def closeEvent(self, event):
        eye_tracker.stop()
        event.accept()


from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QFileDialog, QFormLayout, 
                               QTextEdit, QFrame, QMessageBox)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QPixmap, QIcon, QPainter, QColor, QBrush
import os
from src.core.profile_manager import profile_manager
from src.core.config_manager import config_manager
from src.core.logger import logger

class AvatarLabel(QLabel):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QLabel {
                background-color: #333;
                border-radius: 60px;
                border: 2px solid #555;
            }
            QLabel:hover {
                border-color: #00BFFF;
            }
        """)
        self.setAlignment(Qt.AlignCenter)
        self.setText("Upload\nPhoto")

    def mousePressEvent(self, event):
        self.clicked.emit()

class ProfilePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.avatar_path = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # Header
        header = QLabel("User Profile")
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        layout.addWidget(header)

        # Content Layout (Avatar Left, Form Right)
        content_layout = QHBoxLayout()
        layout.addLayout(content_layout)

        # Left: Avatar
        avatar_container = QVBoxLayout()
        self.avatar = AvatarLabel()
        self.avatar.clicked.connect(self.select_avatar)
        
        avatar_hint = QLabel("Click to change")
        avatar_hint.setAlignment(Qt.AlignCenter)
        avatar_hint.setStyleSheet("color: #888; font-size: 12px;")
        
        avatar_container.addWidget(self.avatar, 0, Qt.AlignCenter)
        avatar_container.addWidget(avatar_hint)
        avatar_container.addStretch()
        content_layout.addLayout(avatar_container, 0)

        # Right: Form
        form_container = QWidget()
        form_container.setStyleSheet("""
            QLineEdit, QTextEdit {
                background-color: #2b2b2b;
                border: 1px solid #3d3d3d;
                border-radius: 5px;
                padding: 10px;
                color: white;
                font-size: 14px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #00BFFF;
            }
            QLabel {
                color: #ccc;
                font-size: 14px;
            }
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(15)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your name")
        
        self.age_input = QLineEdit()
        self.age_input.setPlaceholderText("Age")
        self.age_input.setFixedWidth(100)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        
        self.bio_input = QTextEdit()
        self.bio_input.setPlaceholderText("Tell us a bit about yourself...")
        self.bio_input.setFixedHeight(100)

        self.user_id_input = QLineEdit()
        self.user_id_input.setPlaceholderText("Unique User ID (Required) e.g. email")
        self.user_id_input.setText(config_manager.config.user_id or "")

        form_layout.addRow("User ID:", self.user_id_input)
        form_layout.addRow("Full Name:", self.name_input)
        form_layout.addRow("Age:", self.age_input)
        form_layout.addRow("Email:", self.email_input)
        form_layout.addRow("Bio:", self.bio_input)

        content_layout.addWidget(form_container, 1)

        # Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.save_btn = QPushButton("Save Profile")
        self.save_btn.setFixedSize(150, 45)
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #00BFFF;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #009ACD;
            }
            QPushButton:pressed {
                background-color: #0086B3;
            }
        """)
        self.save_btn.clicked.connect(self.save_profile)

        self.sync_btn = QPushButton("Sync Settings")
        self.sync_btn.setFixedSize(150, 45)
        self.sync_btn.setCursor(Qt.PointingHandCursor)
        self.sync_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.sync_btn.clicked.connect(self.sync_settings)

        btn_layout.addWidget(self.sync_btn)
        btn_layout.addWidget(self.save_btn)
        
        layout.addSpacing(20)
        layout.addLayout(btn_layout)
        layout.addStretch()

    def select_avatar(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Profile Picture", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.avatar_path = file_path
            self.load_avatar_tpy(file_path)

    def load_avatar_tpy(self, path):
        # Helper to set pixmap roughly
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            # Create circular mask
            size = self.avatar.size()
            rounded = QPixmap(size)
            rounded.fill(Qt.transparent)
            
            painter = QPainter(rounded)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(QBrush(pixmap.scaled(size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(0, 0, size.width(), size.height())
            painter.end()
            
            self.avatar.setPixmap(rounded)
            self.avatar.setText("")

    def save_profile(self):
        self.save_btn.setText("Saving...")
        self.save_btn.setEnabled(False)
        
        # 0. Validate and Save User ID locally first
        new_user_id = self.user_id_input.text().strip()
        if not new_user_id:
             QMessageBox.warning(self, "Missing Info", "User ID is required to save profile.")
             self.save_btn.setText("Save Profile")
             self.save_btn.setEnabled(True)
             return

        # Update global config and manager
        config_manager.config.user_id = new_user_id
        config_manager.save_config(config_manager.config)
        profile_manager.user_id = new_user_id # Explicitly update manager instance
        
        # Prepare data
        data = {
            "name": self.name_input.text(),
            "age": self.age_input.text(),
            "email": self.email_input.text(),
            "bio": self.bio_input.toPlainText()
        }

        # 1. Upload Avatar if changed
        if self.avatar_path:
            url = profile_manager.upload_avatar(self.avatar_path)
            if url:
                data["avatar_url"] = url
        
        # 2. Save Data
        success = profile_manager.save_profile(data)
        
        if success:
            QMessageBox.information(self, "Success", "Profile saved successfully!")
            # Update local config user_id if needed, but for now just UI feedback
        else:
            QMessageBox.warning(self, "Error", "Failed to save profile. Check logs/connection.")

        self.save_btn.setText("Save Profile")
        self.save_btn.setEnabled(True)

    def sync_settings(self):
        profile_manager.sync_settings_to_cloud()
        QMessageBox.information(self, "Sync", "Settings backed up to cloud!")

    def load_data(self):
        data = profile_manager.get_profile()
        if not data:
            return

        self.name_input.setText(data.get("name", ""))
        self.age_input.setText(data.get("age", ""))
        self.email_input.setText(data.get("email", ""))
        self.bio_input.setPlainText(data.get("bio", ""))
        
        # Note: Loading avatar from URL would require a network request (QNetworkAccessManager)
        # For simplicity in this iteration, we don't display the remote image yet unless downloaded.
        # But we preserved the upload logic.

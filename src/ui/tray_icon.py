from PySide6.QtWidgets import QSystemTrayIcon, QMenu
from PySide6.QtGui import QIcon, QAction
from src.core.event_bus import event_bus

class SystemTray(QSystemTrayIcon):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setIcon(QIcon("assets/icon.png")) # Placeholder
        self.setVisible(True)
        
        # Menu
        self.menu = QMenu()
        
        self.show_action = QAction("Show UI", self)
        self.show_action.triggered.connect(self.on_show)
        self.menu.addAction(self.show_action)
        
        self.quit_action = QAction("Exit", self)
        self.quit_action.triggered.connect(self.on_quit)
        self.menu.addAction(self.quit_action)
        
        self.setContextMenu(self.menu)
        
    def on_show(self):
        event_bus.publish("ui_show")
        
    def on_quit(self):
        event_bus.publish("app_quit")
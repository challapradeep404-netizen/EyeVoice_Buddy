import pyautogui
from src.vision.kalman_filter import MouseSmoother
from src.core.logger import logger

# Safety fail-safe
pyautogui.FAILSAFE = False

class MouseController:
    def __init__(self):
        self.smoother = MouseSmoother(smooth_factor=0.6)
        self.screen_w, self.screen_h = pyautogui.size()
        self.running = False
        self.scroll_mode = False
        self.drag_mode = False
        self.last_y_pos = None  # For scroll tracking
        
    def move(self, raw_x, raw_y):
        """
        Moves mouse to target coordinates with smoothing.
        In scroll mode, vertical movement triggers scrolling.
        raw_x, raw_y: Screen coordinates (already mapped)
        """
        try:
            # Scroll Mode: Use vertical movement for scrolling
            if self.scroll_mode:
                if self.last_y_pos is not None:
                    delta_y = raw_y - self.last_y_pos
                    # Scroll sensitivity: larger delta = more scroll
                    if abs(delta_y) > 20:  # Minimum threshold
                        scroll_amount = int(delta_y / 5)  # Scale down
                        pyautogui.scroll(-scroll_amount)  # Negative for natural direction
                        logger.debug(f"Scrolling: {-scroll_amount}")
                self.last_y_pos = raw_y
                return
            
            # Normal Mode: Move cursor
            self.last_y_pos = None  # Reset scroll tracking
            
            # Smooth
            x, y = self.smoother.smooth(raw_x, raw_y)
            
            # Clamp
            x = max(0, min(self.screen_w - 1, x))
            y = max(0, min(self.screen_h - 1, y))
            
            logger.debug(f"Moving Mouse to: ({x}, {y})")
            pyautogui.moveTo(x, y)
        except Exception as e:
            logger.error(f"Mouse move error: {e}")

    def click(self, action="left_click"):
        """Performs click actions and handles mode toggles."""
        try:
            if action == "scroll_toggle":
                self.scroll_mode = not self.scroll_mode
                status = "ON" if self.scroll_mode else "OFF"
                logger.info(f"Scroll Mode: {status}")
                
            elif action == "drag_toggle":
                self.drag_mode = not self.drag_mode
                if self.drag_mode:
                    pyautogui.mouseDown()
                    logger.info("Drag Mode: ON (Mouse Down)")
                else:
                    pyautogui.mouseUp()
                    logger.info("Drag Mode: OFF (Mouse Up)")
                    
            elif action == "left_click":
                pyautogui.click()
                logger.info("Left Click")
            elif action == "right_click":
                pyautogui.click(button='right')
                logger.info("Right Click")
            elif action == "double_click":
                pyautogui.doubleClick()
                logger.info("Double Click")
        except Exception as e:
            logger.error(f"Mouse click error: {e}")

mouse_controller = MouseController()

import time
from dataclasses import dataclass
import numpy as np

@dataclass
class GestureConfig:
    blink_threshold: float = 0.25      # EAR threshold for blink
    smile_threshold: float = 0.55      # Smile detection (mouth width ratio)
    head_tilt_threshold: float = 0.15  # Head tilt for scroll toggle
    long_blink_duration: float = 1.0   # Seconds for long blink (drag toggle)
    cooldown: float = 1.2              # Debounce time

class GestureDetector:
    def __init__(self, config: GestureConfig = GestureConfig()):
        self.config = config
        # Standard MediaPipe indices
        self.right_eye_indices = [362, 385, 387, 263, 373, 380]
        self.left_eye_indices = [33, 160, 158, 133, 153, 144]
        
        # Mouth landmarks for smile detection
        self.mouth_left = 61
        self.mouth_right = 291
        
        # Nose tip for head tilt detection
        self.nose_tip = 1
        self.nose_bridge = 6
        
        self.blink_states = {
            "left": {"start_time": 0, "active": False},
            "right": {"start_time": 0, "active": False}
        }
        
        # Mode states
        self.scroll_mode = False
        self.drag_mode = False
        
        self.last_action_time = 0
        self.baseline_nose_y = None

    def calculate_ear(self, landmarks, indices, w, h):
        """Calculates Eye Aspect Ratio."""
        p2 = np.array([landmarks[indices[1]].x * w, landmarks[indices[1]].y * h])
        p6 = np.array([landmarks[indices[5]].x * w, landmarks[indices[5]].y * h])
        p3 = np.array([landmarks[indices[2]].x * w, landmarks[indices[2]].y * h])
        p5 = np.array([landmarks[indices[4]].x * w, landmarks[indices[4]].y * h])
        p1 = np.array([landmarks[indices[0]].x * w, landmarks[indices[0]].y * h])
        p4 = np.array([landmarks[indices[3]].x * w, landmarks[indices[3]].y * h])
        
        v1 = np.linalg.norm(p2 - p6)
        v2 = np.linalg.norm(p3 - p5)
        h_line = np.linalg.norm(p1 - p4)
        
        return (v1 + v2) / (2.0 * h_line)

    def detect_smile(self, landmarks, w, h):
        """Detects smile by measuring mouth corner distance."""
        left_corner = np.array([landmarks[61].x * w, landmarks[61].y * h])
        right_corner = np.array([landmarks[291].x * w, landmarks[291].y * h])
        
        # Mouth width
        mouth_width = np.linalg.norm(right_corner - left_corner)
        
        # Normalize by face width (approximate)
        left_face = np.array([landmarks[234].x * w, landmarks[234].y * h])
        right_face = np.array([landmarks[454].x * w, landmarks[454].y * h])
        face_width = np.linalg.norm(right_face - left_face)
        
        if face_width < 1:
            return False
        
        ratio = mouth_width / face_width
        return ratio > self.config.smile_threshold

    def detect_head_nod(self, landmarks, h):
        """Detects downward head nod for scroll toggle."""
        nose_y = landmarks[self.nose_tip].y * h
        
        # Initialize baseline
        if self.baseline_nose_y is None:
            self.baseline_nose_y = nose_y
            return False
        
        # Update baseline slowly (moving average)
        self.baseline_nose_y = 0.9 * self.baseline_nose_y + 0.1 * nose_y
        
        # Detect significant downward movement
        movement = nose_y - self.baseline_nose_y
        return movement > (self.config.head_tilt_threshold * h)

    def detect(self, landmarks, frame_shape):
        """
        Detects eye and facial gestures.
        Returns: gesture name or None
        
        Gestures:
        - Left wink (short): Left click
        - Right wink (short): Right click  
        - Left wink (long >1s): Toggle drag mode
        - Head nod down: Toggle scroll mode
        - Smile: Double click
        """
        current_time = time.time()
        if (current_time - self.last_action_time) < self.config.cooldown:
            return None
            
        h, w, _ = frame_shape
        lm = landmarks.landmark
        
        # Calculate metrics
        ear_l = self.calculate_ear(lm, self.left_eye_indices, w, h)
        ear_r = self.calculate_ear(lm, self.right_eye_indices, w, h)
        
        thr = self.config.blink_threshold
        l_closed = ear_l < thr
        r_closed = ear_r < thr
        
        # Check for smile and head nod (less frequently)
        smile_detected = self.detect_smile(lm, w, h)
        head_nod = self.detect_head_nod(lm, h)
        
        res = None
        
        # 1. Check for Head Nod (Toggle Scroll Mode)
        if head_nod:
            self.scroll_mode = not self.scroll_mode
            res = "scroll_toggle"
            self.last_action_time = current_time
            return res
        
        # 2. Check for Smile (Double Click)
        if smile_detected:
            res = "double_click"
            self.last_action_time = current_time
            return res
        
        # 3. Track blink states for clicks and drag
        for side, state in [("left", l_closed), ("right", r_closed)]:
            s_data = self.blink_states[side]
            if state:
                if not s_data["active"]:
                    s_data["active"] = True
                    s_data["start_time"] = current_time
            else:
                if s_data["active"]:
                    s_data["active"] = False
                    duration = current_time - s_data["start_time"]
                    
                    # Long left wink = Drag toggle
                    if side == "left" and duration >= self.config.long_blink_duration:
                        self.drag_mode = not self.drag_mode
                        res = "drag_toggle"
                    # Short winks = Clicks
                    elif 0.05 < duration < self.config.long_blink_duration:
                        res = "left_click" if side == "left" else "right_click"
        
        if res:
            self.last_action_time = current_time
            return res
            
        return None

import cv2
import mediapipe as mp
import numpy as np
import time
from src.core.logger import logger
from src.core.config_manager import config_manager
from src.core.event_bus import event_bus

# Fix for broken MediaPipe 0.10.x imports on some systems
try:
    if not hasattr(mp, 'solutions'):
        import mediapipe.python.solutions as solutions
        mp.solutions = solutions
except ImportError:
    pass

class EyeTracker:
    def __init__(self):
        self.config = config_manager.config.eye_tracking
        self.cap = None
        self.face_mesh = None
        self.running = False
        self.screen_w, self.screen_h = 1920, 1080 # Default
        self.eye_range_x = (0.2, 0.8) 
        self.eye_range_y = (0.4, 0.6) 
        self.last_iris_pos = None

    def start(self, camera_index=None):
        # Configuration for C++ log suppression (Must be before MP init)
        import os
        os.environ['GLOG_minloglevel'] = '2'

        # Lazy load face mesh
        if self.face_mesh is None:
            try:
                self.face_mesh = mp.solutions.face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5, 
                    min_tracking_confidence=0.5
                )
            except AttributeError:
                 import mediapipe.python.solutions.face_mesh as mp_face_mesh
                 self.face_mesh = mp_face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                 )
            except Exception as e:
                logger.error(f"Failed to initialize MediaPipe: {e}")
                return

        idx = camera_index if camera_index is not None else self.config.camera_index
        self.cap = cv2.VideoCapture(idx)
        if not self.cap.isOpened():
            logger.error(f"Cannot open camera {idx}")
            return
        
        # Warmup read
        ret, frame = self.cap.read()
        if not ret:
            logger.error(f"Camera {idx} opened but failed to read frame.")
            self.cap.release()
            return

        self.running = True
        self.last_iris_pos = None # Reset on start
        logger.info("Eye tracker started.")



    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
        logger.info("Eye tracker stopped.")

    def process_frame(self):
        if not self.running or not self.cap:
            return None, None, None

        ret, frame = self.cap.read()
        if not ret:
            return None, None, None

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(frame_rgb)
        
        # Basic visualization
        annotated_frame = frame.copy()

        iris_pos = None

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # MediaPipe Iris Landmarks: 474-477 are right iris, 469-472 left
                # We focus on Right Eye for now (landmarks 473 is center?)
                # Actually, 473 is Left Iris center and 468 is Right Iris center in some docs?
                # Let's double check. MP refined landmarks:
                # 468: Left Iris Center
                # 473: Right Iris Center
                
                # Getting Right Iris Center (473)
                pt = face_landmarks.landmark[473]
                
                # We need relative position of pupil within the eye boundaries to map to screen
                # Right Eye corners: 33 (inner), 133 (outer) - Wait, let's verify indices
                # 33: Left eye inner corner? No.
                # Standard MP indices: 
                # Left Eye: 33, 133
                # Right Eye: 362, 263
                # Iris Right: 473
                
                # Publish raw landmarks for UI or debug
                # event_bus.publish("eye_landmarks", face_landmarks)
                
                h, w, _ = frame.shape
                cx, cy = int(pt.x * w), int(pt.y * h)
                
                # Stability Filter: Ignore crazy jumps (e.g. > 30% of frame instantly)
                new_pos = (pt.x, pt.y)
                if self.last_iris_pos:
                    dist = np.sqrt((new_pos[0] - self.last_iris_pos[0])**2 + (new_pos[1] - self.last_iris_pos[1])**2)
                    if dist > 0.3:
                         logger.debug(f"Ignoring iris jump: {dist:.2f}")
                         iris_pos = self.last_iris_pos
                    else:
                         iris_pos = new_pos
                         self.last_iris_pos = new_pos
                else:
                    iris_pos = new_pos
                    self.last_iris_pos = new_pos

                cv2.circle(annotated_frame, (cx, cy), 3, (0, 255, 0), -1)

        return annotated_frame, iris_pos, results.multi_face_landmarks[0] if results.multi_face_landmarks else None

    def set_screen_size(self, w, h):
        self.screen_w = w
        self.screen_h = h

    def reset_calibration(self):
        self.eye_range_x = (0.5, 0.5) 
        self.eye_range_y = (0.5, 0.5)
        logger.info("Calibration reset.")

    def calibrate_point(self, screen_x, screen_y, iris_x, iris_y):
        """
        Updates tracking ranges based on a known lookup point.
        If screen_x is 0 (Left), iris_x is likely min.
        If screen_x is Max (Right), iris_x is likely max.
        """
        # Simple auto-expanding range
        x_min, x_max = self.eye_range_x
        y_min, y_max = self.eye_range_y
        
        self.eye_range_x = (min(x_min, iris_x), max(x_max, iris_x))
        self.eye_range_y = (min(y_min, iris_y), max(y_max, iris_y))
        
        logger.info(f"Calibrated at {screen_x}, {screen_y}. New ranges: X={self.eye_range_x}, Y={self.eye_range_y}")

    def map_to_screen(self, iris_norm_x, iris_norm_y):
        """
        Maps normalized iris position to screen coordinates.
        Uses auto-expanding range for better responsiveness.
        """
        x_min, x_max = self.eye_range_x
        y_min, y_max = self.eye_range_y
        
        # Auto-expand ranges (slight buffered expansion)
        if iris_norm_x < x_min: self.eye_range_x = (iris_norm_x, x_max)
        if iris_norm_x > x_max: self.eye_range_x = (x_min, iris_norm_x)
        if iris_norm_y < y_min: self.eye_range_y = (iris_norm_y, y_max)
        if iris_norm_y > y_max: self.eye_range_y = (y_min, iris_norm_y)
        
        # Use updated ranges
        x_min, x_max = self.eye_range_x
        y_min, y_max = self.eye_range_y
        
        dx = x_max - x_min
        dy = y_max - y_min
        
        if dx < 0.01: dx = 0.01
        if dy < 0.01: dy = 0.01
        
        # Normalize 0..1 based on detected bounds
        sx = (iris_norm_x - x_min) / dx
        sy = (iris_norm_y - y_min) / dy
        
        # Clamp
        sx = max(0.0, min(1.0, sx))
        sy = max(0.0, min(1.0, sy))
        
        # Invert X for natural movement (Mirror effect)
        sx = 1.0 - sx
        
        return int(sx * self.screen_w), int(sy * self.screen_h)

eye_tracker = EyeTracker()

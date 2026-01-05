import numpy as np

class KalmanFilter:
    def __init__(self, R=1, Q=1, A=1, B=0, C=1):
        """
        Simple 1D Kalman Filter.
        R: Measurement noise covariance (How much we trust the measurement)
        Q: Process noise covariance (How much we trust the model)
        """
        self.R = R
        self.Q = Q
        self.A = A
        self.B = B
        self.C = C
        
        self.cov = np.nan
        self.x = np.nan

    def filter(self, measurement):
        """
        Updates belief based on new measurement.
        """
        if np.isnan(self.x):
            self.x = measurement
            self.cov = self.R
        else:
            # Prediction
            pred_x = self.A * self.x + self.B
            pred_cov = self.A * self.cov * self.A + self.Q

            # Update
            K = pred_cov * self.C / (self.C * pred_cov * self.C + self.R)
            self.x = pred_x + K * (measurement - self.C * pred_x)
            self.cov = pred_cov - K * self.C * pred_cov
        
        return self.x

class MouseSmoother:
    def __init__(self, smooth_factor=0.5):
        self.kf_x = KalmanFilter(R=0.2, Q=0.1) # Tuned for mouse interaction
        self.kf_y = KalmanFilter(R=0.2, Q=0.1)
        self.smooth_factor = smooth_factor
        self.prev_x = 0
        self.prev_y = 0

    def smooth(self, x, y):
        # 0. Cap smooth_factor to prevent freezing at 1.0
        sf = min(self.smooth_factor, 0.99)
        
        # 1. Kalman Filter
        kx = self.kf_x.filter(x)
        ky = self.kf_y.filter(y)
        
        # 2. Handle first move if prev is zero
        if self.prev_x == 0 and self.prev_y == 0:
            self.prev_x, self.prev_y = kx, ky
            return kx, ky

        # 3. Exponential Moving Average (EMA)
        out_x = self.prev_x * sf + kx * (1 - sf)
        out_y = self.prev_y * sf + ky * (1 - sf)
        
        self.prev_x = out_x
        self.prev_y = out_y
        
        return out_x, out_y

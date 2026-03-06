import cv2
import numpy as np

class CameraStabilityMonitor:
    def __init__(self, threshold=100): # Increased threshold to 100 for IP Cameras
        self.orb = cv2.ORB_create()
        self.reference_kp = None
        self.reference_des = None
        self.threshold = threshold 
        self.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    def update_reference(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.reference_kp, self.reference_des = self.orb.detectAndCompute(gray, None)

    def is_camera_stable(self, frame):
        if self.reference_des is None:
            self.update_reference(frame)
            return True

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        kp, des = self.orb.detectAndCompute(gray, None)

        if des is None or len(des) == 0:
            return False

        matches = self.bf.match(self.reference_des, des)
        avg_distance = sum(m.distance for m in matches) / len(matches) if matches else 100

        # DEBUG PRINT: See the actual camera movement score
        if avg_distance > self.threshold:
            print(f"DEBUG: [Stability] Camera moved! Score: {round(avg_distance, 2)} (Limit: {self.threshold})")

        return avg_distance < self.threshold
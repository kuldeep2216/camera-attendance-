import cv2
import os
import time
import threading
import requests

# --- 1. PRE-START SETTINGS ---
# Force TCP for high-resolution RTSP stability
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"

# --- CONFIGURATION ---
RTSP_URL = "rtsp://admin:Atmiya_123@219.91.186.166:554/Streaming/Channels/101"
API_URL = "http://127.0.0.1:8051/api/attendance/log/"
DB_PATH = "media/employee_references/"
COOLDOWN_SECONDS = 10 

class ThreadedCamera:
    """Constantly reads the camera in a background thread to prevent lag."""
    def __init__(self, src):
        self.cap = cv2.VideoCapture(src, cv2.CAP_FFMPEG)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.ret, self.frame = False, None
        self.running = True
        threading.Thread(target=self.update, daemon=True).start()

    def update(self):
        while self.running:
            if self.cap.isOpened():
                self.ret, self.frame = self.cap.read()
            else:
                time.sleep(1)

    def read(self):
        return self.ret, self.frame

    def stop(self):
        self.running = False
        self.cap.release()

class AttendanceSystem:
    def __init__(self):
        print("Connecting to Camera...")
        self.camera = ThreadedCamera(RTSP_URL)
        
        self.match_buffer = {} # Strike-system buffer
        self.last_seen_id = None
        self.cooldowns = {}
        
        self.ai_ready = False
        self.ai_busy = False # Busy lock to prevent video lag
        
        self.detector = None
        self.recognizer = None
        # Stability Monitor removed to save CPU as field was deleted from DB

        threading.Thread(target=self.init_ai, daemon=True).start()

    def init_ai(self):
        print("Loading AI Models into RAM...")
        # Local imports to prevent startup timeout
        from vision_engine.detector import FaceDetector
        from vision_engine.recognizer import FaceRecognizer

        self.detector = FaceDetector()
        self.recognizer = FaceRecognizer(DB_PATH)
        self.ai_ready = True
        print("✅ AI SYSTEM READY!")

    def process_ai_logic(self, frame_for_ai, original_frame):
        """Runs heavy AI in a separate thread so it doesn't freeze the video."""
        self.ai_busy = True
        try:
            # 1. Detection (MediaPipe)
            face, bbox = self.detector.detect_face(frame_for_ai)
            if face is not None:
                # 2. Recognition (DeepFace/Facenet512)
                eid, conf = self.recognizer.recognize(face)
                if eid:
                    # 3. Validation Logic (3-Strike Rule)
                    if eid == self.last_seen_id:
                        self.match_buffer[eid] = self.match_buffer.get(eid, 0) + 1
                    else:
                        self.match_buffer = {eid: 1}
                    self.last_seen_id = eid

                    if self.match_buffer[eid] >= 3:
                        now = time.time()
                        # 4. Cooldown Check
                        if eid not in self.cooldowns or (now - self.cooldowns[eid]) > COOLDOWN_SECONDS:
                            self.log_to_backend(eid, conf, original_frame)
                            self.cooldowns[eid] = now
                else:
                    self.match_buffer = {}; self.last_seen_id = None
            else:
                self.match_buffer = {}; self.last_seen_id = None
        finally:
            self.ai_busy = False

    def log_to_backend(self, eid, conf, frame):
        """Sends data to Django. No camera_status is sent anymore."""
        def task():
            try:
                _, buf = cv2.imencode('.jpg', frame)
                payload = {
                    'employee_id': eid, 
                    'detection_confidence': round(conf, 2)
                }
                requests.post(API_URL, data=payload, 
                              files={'snapshot_image': ('s.jpg', buf.tobytes(), 'image/jpeg')}, 
                              timeout=3)
                print(f"🚀 [DB SUCCESS] Attendance Logged: {eid}")
            except Exception as e:
                print(f"❌ [DB ERROR] {e}")
        threading.Thread(target=task).start()

    def run(self):
        print("🚀 FEED LIVE. Press 'q' to quit.")
        
        while True:
            ret, frame = self.camera.read()
            if not ret or frame is None:
                continue

            # --- DISPLAY SETTINGS ---
            display_frame = cv2.resize(frame, (1024, 576))
            
            # --- AI SCHEDULER ---
            # AI runs only if not busy. Frame count is no longer needed 
            # as the ai_busy lock handles the speed naturally.
            if self.ai_ready and not self.ai_busy:
                # Use a small frame for AI (480p is perfect)
                small_frame = cv2.resize(frame, (480, 270)) 
                threading.Thread(target=self.process_ai_logic, args=(small_frame, frame.copy()), daemon=True).start()

            # --- OVERLAY ---
            status = "AI READY" if self.ai_ready else "AI LOADING..."
            color = (0, 255, 0) if not self.ai_busy else (0, 165, 255)
            cv2.putText(display_frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            cv2.imshow("Production Attendance System", display_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.camera.stop()
                break

        cv2.destroyAllWindows()

if __name__ == "__main__":
    AttendanceSystem().run()
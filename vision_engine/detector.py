import cv2
import mediapipe as mp
from mediapipe.python.solutions import face_detection as mp_face

class FaceDetector:
    def __init__(self):
        # model_selection=1 is for far range (IP Cameras). Confidence lowered to 0.4.
        self.detector = mp_face.FaceDetection(model_selection=1, min_detection_confidence=0.4)

    def detect_face(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.detector.process(rgb)
        
        if not res.detections: 
            return None, None
        
        # DEBUG PRINT: Confirming MediaPipe sees a face
        #print("DEBUG: [Detector] Face found in frame!")

        box = res.detections[0].location_data.relative_bounding_box
        ih, iw, _ = frame.shape
        x, y, w, h = int(box.xmin * iw), int(box.ymin * ih), int(box.width * iw), int(box.height * ih)
        
        x, y = max(0, x), max(0, y)
        face_crop = frame[y:y+h, x:x+w]
        return face_crop, (x, y, w, h)
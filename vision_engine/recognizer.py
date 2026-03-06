# vision_engine/recognizer.py
import os
import numpy as np
from deepface import DeepFace

class FaceRecognizer:
    def __init__(self, db_path):
        self.db_path = db_path
        self.model_name = "Facenet512" 
        self.known_embeddings = {}
        
        # Load the model once
        DeepFace.build_model(self.model_name)
        self.pre_load_embeddings()

    def pre_load_embeddings(self):
        """Converts all employee photos into math vectors on startup."""
        print(f"Pre-loading employee embeddings from {self.db_path}...")
        for file in os.listdir(self.db_path):
            if file.endswith(('.jpg', '.png', '.jpeg')):
                img_path = os.path.join(self.db_path, file)
                try:
                    # Get the 512-point vector for the face
                    objs = DeepFace.represent(img_path=img_path, model_name=self.model_name, enforce_detection=False)
                    if objs:
                        emp_id = os.path.splitext(file)[0]
                        self.known_embeddings[emp_id] = objs[0]["embedding"]
                except Exception as e:
                    print(f"Skipping {file}: {e}")
        print(f"✅ Loaded {len(self.known_embeddings)} employees into RAM.")

    def recognize(self, face_img):
        try:
            # 1. Get vector for the live face
            current_obj = DeepFace.represent(img_path=face_img, model_name=self.model_name, enforce_detection=False)
            if not current_obj: return None, 0
            
            current_vec = current_obj[0]["embedding"]
            
            # 2. Compare with known embeddings using Cosine Similarity
            best_id = None
            min_dist = 1.0 # Cosine distance ranges from 0 to 1
            
            for emp_id, known_vec in self.known_embeddings.items():
                dist = self.calculate_cosine_distance(current_vec, known_vec)
                if dist < min_dist:
                    min_dist = dist
                    best_id = emp_id
            
            # 3. Threshold check
            if min_dist < 0.35: # Standard for Facenet512
                confidence = (1 - min_dist) * 100
                return best_id, confidence
            
            return None, 0
        except Exception:
            return None, 0

    def calculate_cosine_distance(self, a, b):
        a, b = np.array(a), np.array(b)
        return 1 - (np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
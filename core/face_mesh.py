import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import os
import urllib.request

class FaceMeshDetector:
    """
    Wrapper for MediaPipe FaceLandmarker Task API.
    Detects 478 face landmarks (including iris).
    """
    def __init__(self, max_faces=1):
        model_path = "face_landmarker.task"
        
        # The new Tasks API requires the model file to be downloaded explicitly
        if not os.path.exists(model_path):
            print("Downloading face_landmarker.task (MediaPipe model)...")
            url = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
            urllib.request.urlretrieve(url, model_path)
            print("Download complete.")

        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_faces=max_faces
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)

    def process(self, frame):
        """
        Process an image frame and return the list of landmarks in pixel coordinates.
        Returns:
            list of (x, y) coordinates for the 478 landmarks, or None if no face detected.
        """
        if frame is None:
            return None

        # Convert the BGR image to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Convert to MediaPipe Image object
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Process the frame
        results = self.detector.detect(mp_image)
        
        if not results.face_landmarks:
            return None
            
        h, w, _ = frame.shape
        # We only care about the first face
        face_landmarks = results.face_landmarks[0]
        
        landmarks = []
        for lm in face_landmarks:
            # Convert normalized coordinates to pixel coordinates
            x = int(lm.x * w)
            y = int(lm.y * h)
            landmarks.append((x, y))
            
        return landmarks

    def close(self):
        self.detector.close()

if __name__ == "__main__":
    print("Testing FaceMeshDetector initialization...")
    try:
        detector = FaceMeshDetector()
        print("  Initialization OK")
        detector.close()
    except Exception as e:
        print(f"  Failed: {e}")

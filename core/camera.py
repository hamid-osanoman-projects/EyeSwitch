import cv2
import time

class Camera:
    """
    Handles webcam capture, FPS throttling, and image transformations.
    """
    def __init__(self, camera_index=0, target_fps=30):
        self.camera_index = camera_index
        self.target_fps = target_fps
        self.cap = None
        self.frame_time = 1.0 / target_fps
        self.last_frame_time = 0

    def start(self):
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                print(f"Failed to open camera {self.camera_index}")
                return False
            return True
        except Exception as e:
            print(f"Camera start error: {e}")
            return False

    def read_frame(self):
        """
        Reads a frame from the webcam, applies mirror effect, and maintains stable FPS.
        Returns:
            frame (numpy.ndarray) or None
        """
        if self.cap is None or not self.cap.isOpened():
            return None

        # FPS Throttling
        current_time = time.time()
        elapsed = current_time - self.last_frame_time
        if elapsed < self.frame_time:
            time.sleep(self.frame_time - elapsed)

        ret, frame = self.cap.read()
        self.last_frame_time = time.time()

        if not ret:
            return None

        # Flip horizontally for mirror effect (makes movement feel natural)
        frame = cv2.flip(frame, 1)
        return frame

    def release(self):
        if self.cap:
            self.cap.release()

if __name__ == "__main__":
    print("Testing Camera module...")
    cam = Camera(camera_index=0)
    if cam.start():
        print("  Camera opened successfully.")
        frame = cam.read_frame()
        if frame is not None:
            print(f"  Frame captured! Shape: {frame.shape}")
        else:
            print("  Failed to capture frame.")
        cam.release()
        print("  Camera released.")
    else:
        print("  Could not open camera (maybe in use or no hardware present).")

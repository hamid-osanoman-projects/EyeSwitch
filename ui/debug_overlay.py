import cv2
import numpy as np
import time

class DebugOverlay:
    """
    Renders visual feedback on the webcam feed for debugging and setup.
    """
    def __init__(self):
        self.fps_start_time = time.time()
        self.fps_frame_count = 0
        self.current_fps = 0

    def draw(self, frame, landmarks_detected, left_eye_pts, right_eye_pts, 
             left_iris_center, right_iris_center,
             ear, gaze_zone, blink_count, active_gesture,
             cooldown_remaining, cooldown_total):
        """
        Draw all debug information on the frame.
        """
        if frame is None:
            return frame

        h, w, _ = frame.shape
        overlay = frame.copy()
        
        # 1. Draw Eye Landmarks (Green Dots)
        if landmarks_detected:
            for pt in left_eye_pts + right_eye_pts:
                if 0 <= pt[0] < w and 0 <= pt[1] < h:
                    cv2.circle(overlay, pt, 1, (0, 255, 0), -1)
                    
        # 2. Draw Iris Center (Blue Circle)
        if left_iris_center:
            cv2.circle(overlay, left_iris_center, 3, (255, 0, 0), -1)
        if right_iris_center:
            cv2.circle(overlay, right_iris_center, 3, (255, 0, 0), -1)

        # Calculate FPS
        self.fps_frame_count += 1
        elapsed = time.time() - self.fps_start_time
        if elapsed >= 1.0:
            self.current_fps = self.fps_frame_count / elapsed
            self.fps_frame_count = 0
            self.fps_start_time = time.time()

        # UI Text Settings
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        font_color = (0, 255, 255) # Yellow
        thickness = 2
        
        # 3. Current EAR and FPS (Top-Left)
        cv2.putText(overlay, f"FPS: {int(self.current_fps)}", (10, 30), font, font_scale, font_color, thickness)
        cv2.putText(overlay, f"EAR: {ear:.3f}", (10, 60), font, font_scale, font_color, thickness)
        cv2.putText(overlay, f"Blinks: {blink_count}", (10, 90), font, font_scale, font_color, thickness)

        # 4. Gaze Zone 3x3 Grid (Top-Right)
        grid_w, grid_h = 60, 60
        grid_x, grid_y = w - grid_w - 20, 20
        cv2.rectangle(overlay, (grid_x, grid_y), (grid_x + grid_w, grid_y + grid_h), (255, 255, 255), 1)
        
        # Draw grid lines
        cv2.line(overlay, (grid_x + 20, grid_y), (grid_x + 20, grid_y + 60), (255,255,255), 1)
        cv2.line(overlay, (grid_x + 40, grid_y), (grid_x + 40, grid_y + 60), (255,255,255), 1)
        cv2.line(overlay, (grid_x, grid_y + 20), (grid_x + 60, grid_y + 20), (255,255,255), 1)
        cv2.line(overlay, (grid_x, grid_y + 40), (grid_x + 60, grid_y + 40), (255,255,255), 1)

        # Highlight active zone
        zone_coords = {
            "TOP-LEFT": (0, 0), "TOP": (20, 0), "TOP-RIGHT": (40, 0),
            "LEFT": (0, 20), "CENTER": (20, 20), "RIGHT": (40, 20),
            "BOT-LEFT": (0, 40), "BOT": (20, 40), "BOT-RIGHT": (40, 40)
        }
        
        if gaze_zone in zone_coords:
            zx, zy = zone_coords[gaze_zone]
            cv2.rectangle(overlay, (grid_x + zx, grid_y + zy), 
                          (grid_x + zx + 20, grid_y + zy + 20), (0, 255, 0), -1)

        # 5. Active Gesture
        if active_gesture:
            text_size = cv2.getTextSize(active_gesture, font, 1.0, 3)[0]
            text_x = (w - text_size[0]) // 2
            cv2.putText(overlay, active_gesture, (text_x, h - 60), font, 1.0, (0, 0, 255), 3)

        # 6. Cooldown Bar (Bottom Center)
        if cooldown_remaining > 0 and cooldown_total > 0:
            bar_w = 200
            bar_h = 10
            bar_x = (w - bar_w) // 2
            bar_y = h - 30
            
            # Background
            cv2.rectangle(overlay, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), -1)
            
            # Fill
            fill_w = int(bar_w * (cooldown_remaining / cooldown_total))
            cv2.rectangle(overlay, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), (0, 165, 255), -1)

        return overlay

if __name__ == "__main__":
    print("Testing DebugOverlay...")
    try:
        import numpy as np
        overlay = DebugOverlay()
        
        # Create a dummy blank image (mock webcam frame)
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Mock data
        l_eye = [(300, 200), (310, 195), (320, 200), (310, 205)]
        r_eye = [(400, 200), (410, 195), (420, 200), (410, 205)]
        l_iris = (310, 200)
        r_iris = (410, 200)
        
        # Draw
        result = overlay.draw(
            frame=frame, 
            landmarks_detected=True, 
            left_eye_pts=l_eye, 
            right_eye_pts=r_eye, 
            left_iris_center=l_iris, 
            right_iris_center=r_iris,
            ear=0.35, 
            gaze_zone="TOP-LEFT", 
            blink_count=5, 
            active_gesture="DOUBLE BLINK -> SWITCHING",
            cooldown_remaining=1.5, 
            cooldown_total=2.0
        )
        
        if result is not None and result.shape == (480, 640, 3):
            print("  DebugOverlay test passed: Frame processed successfully.")
        else:
            print("  DebugOverlay test failed.")
    except ImportError:
        print("  Skipping pixel manipulation test since numpy/cv2 is missing.")

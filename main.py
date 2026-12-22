import cv2
import json
import time
import argparse
import sys
import os

# Suppress MediaPipe C++ telemetry and logging warnings
os.environ['GLOG_minloglevel'] = '2'

from core.calibration import run_calibration
from core.camera import Camera
from core.face_mesh import FaceMeshDetector
from core.eye_metrics import calculate_ear, calculate_iris_position, get_gaze_zone, LEFT_EYE, RIGHT_EYE, LEFT_IRIS, RIGHT_IRIS
from core.gesture_engine import GestureEngine
from actions.app_switcher import AppSwitcher
from ui.debug_overlay import DebugOverlay

def load_config(path="config.json"):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading config: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="EyeSwitch — Invisible App Switcher")
    parser.add_argument("--calibrate", action="store_true", help="Run first-time setup calibration wizard")
    parser.add_argument("--tray", action="store_true", help="Run silently in system tray")
    parser.add_argument("--profile", type=str, help="Load a specific app profile")
    args = parser.parse_args()

    # Placeholder for tray mode
    if args.tray:
        print("Tray mode will be implemented in Step 9.")
        sys.exit(0)

    # Load configuration
    config = load_config()
    
    # Initialize components
    camera = Camera(camera_index=config.get("camera_index", 0))
    face_mesh = FaceMeshDetector()
    gesture_engine = GestureEngine(config)
    app_switcher = AppSwitcher(config)
    debug_overlay = DebugOverlay()

    if not camera.start():
        print("Exiting: Camera could not be started.")
        sys.exit(1)

    if args.calibrate:
        ok = run_calibration(camera, face_mesh, "config.json")
        camera.release()
        face_mesh.close()
        sys.exit(0 if ok else 1)

    print("EyeSwitch started. Press 'q' in the window to quit.")
    
    blink_count_total = 0
    display_gesture = ""
    gesture_display_time = 0

    try:
        while True:
            frame = camera.read_frame()
            if frame is None:
                continue

            # Process Face Mesh
            landmarks = face_mesh.process(frame)
            
            # Default values if no face detected
            ear = 0.0
            gaze_zone = "N/A"
            active_gesture = None
            norm_x, norm_y = 0.5, 0.5
            l_eye_pts, r_eye_pts = [], []
            l_iris_center, r_iris_center = None, None

            if landmarks:
                # Extract specific landmarks
                l_eye_pts = [landmarks[i] for i in LEFT_EYE]
                r_eye_pts = [landmarks[i] for i in RIGHT_EYE]
                l_iris_pts = [landmarks[i] for i in LEFT_IRIS]
                r_iris_pts = [landmarks[i] for i in RIGHT_IRIS]

                # Calculate Metrics
                l_ear = calculate_ear(l_eye_pts)
                r_ear = calculate_ear(r_eye_pts)
                ear = (l_ear + r_ear) / 2.0

                l_norm_x, l_norm_y = calculate_iris_position(l_iris_pts, l_eye_pts)
                r_norm_x, r_norm_y = calculate_iris_position(r_iris_pts, r_eye_pts)
                
                # Average iris position
                norm_x = (l_norm_x + r_norm_x) / 2.0
                norm_y = (l_norm_y + r_norm_y) / 2.0

                # Centers for drawing
                l_iris_center = tuple(map(int, [sum(x)/4 for x in zip(*l_iris_pts)]))
                r_iris_center = tuple(map(int, [sum(x)/4 for x in zip(*r_iris_pts)]))

                gaze_zone = get_gaze_zone(
                    norm_x, norm_y, 
                    config.get("gaze_left_threshold", 0.35),
                    config.get("gaze_right_threshold", 0.65)
                )

                # Process Gestures
                active_gesture = gesture_engine.process(ear, norm_x, norm_y)
                
                if active_gesture:
                    display_gesture = active_gesture
                    gesture_display_time = time.time()
                
                if active_gesture == "TRIPLE_BLINK":
                    blink_count_total += 3
                    print("TRIGGER: Triple Blink -> Switching to Last App")
                    app_switcher.switch_last_used()
                elif active_gesture == "LOOK_LEFT":
                    print("TRIGGER: Look Left -> Previous App")
                    app_switcher.switch_previous()
                elif active_gesture == "LOOK_RIGHT":
                    print("TRIGGER: Look Right -> Next App")
                    app_switcher.switch_next()
                elif active_gesture == "PANIC":
                    print("TRIGGER: Panic Mode!")
                    app_switcher.open_panic_app()

            # Keep displaying the gesture name for 2 seconds after trigger
            current_time = time.time()
            if current_time - gesture_display_time > 2.0:
                display_gesture = ""

            # Handle UI Overlay
            if config.get("show_debug_overlay", True):
                # Calculate max cooldown remaining across all gestures
                cooldowns_remaining = [max(0, cd - current_time) for cd in gesture_engine.cooldowns.values()]
                max_cd_remaining = max(cooldowns_remaining) if cooldowns_remaining else 0
                max_cd_total = 4.0 # Max possible cooldown (Panic)
                
                display_frame = debug_overlay.draw(
                    frame=frame,
                    landmarks_detected=bool(landmarks),
                    left_eye_pts=l_eye_pts,
                    right_eye_pts=r_eye_pts,
                    left_iris_center=l_iris_center,
                    right_iris_center=r_iris_center,
                    ear=ear,
                    gaze_zone=gaze_zone,
                    blink_count=blink_count_total,
                    active_gesture=display_gesture,
                    cooldown_remaining=max_cd_remaining,
                    cooldown_total=max_cd_total
                )
                
                cv2.imshow("EyeSwitch Debug Overlay", display_frame)

                # Exit on 'q'
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

    except KeyboardInterrupt:
        print("Stopping EyeSwitch...")
    finally:
        camera.release()
        face_mesh.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

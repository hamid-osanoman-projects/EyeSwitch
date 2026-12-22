"""First-run calibration: learn this user's blink and gaze thresholds."""
import json
import statistics
import sys
import time

import cv2

from core.eye_metrics import (calculate_ear, calculate_iris_position,
                              LEFT_EYE, RIGHT_EYE, LEFT_IRIS, RIGHT_IRIS)

STEPS = [
    ("center", "Look at the CENTER of the screen"),
    ("left", "Look at the LEFT edge of the screen (keep head still)"),
    ("right", "Look at the RIGHT edge of the screen (keep head still)"),
    ("closed", "CLOSE your eyes until you hear the beep"),
]
MIN_SAMPLES = 15
MIN_EAR_GAP = 0.05
MIN_GAZE_GAP = 0.03
WINDOW = "EyeSwitch Calibration"


def compute_thresholds(samples):
    """samples: {step: [(ear, norm_x), ...]} -> dict of config values.

    Raises ValueError if the recording is too weak to be trusted.
    """
    for step, _ in STEPS:
        if len(samples.get(step, [])) < MIN_SAMPLES:
            raise ValueError(f"Not enough frames with a face for step '{step}'.")

    def median(step, index):
        return statistics.median(s[index] for s in samples[step])

    open_ear, closed_ear = median("center", 0), median("closed", 0)
    if open_ear - closed_ear < MIN_EAR_GAP:
        raise ValueError(
            f"Open and closed eyes look too similar (open {open_ear:.3f}, "
            f"closed {closed_ear:.3f}). Keep eyes closed until the beep.")

    center, left, right = (median(s, 1) for s in ("center", "left", "right"))
    if center - left < MIN_GAZE_GAP or right - center < MIN_GAZE_GAP:
        raise ValueError("Left/right gaze was not distinct enough from center.")

    return {
        "blink_threshold": round((open_ear + closed_ear) / 2, 3),
        "gaze_left_threshold": round((center + left) / 2, 3),
        "gaze_right_threshold": round((center + right) / 2, 3),
    }


def measure(landmarks):
    """Return (ear, horizontal iris position) averaged over both eyes."""
    ears, xs = [], []
    for eye, iris in ((LEFT_EYE, LEFT_IRIS), (RIGHT_EYE, RIGHT_IRIS)):
        eye_pts = [landmarks[i] for i in eye]
        ears.append(calculate_ear(eye_pts))
        xs.append(calculate_iris_position([landmarks[i] for i in iris], eye_pts)[0])
    return sum(ears) / 2, sum(xs) / 2


def _beep():
    """Play a sound even when console output is redirected to a file."""
    if sys.platform == "win32":
        import winsound
        winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
    else:
        print("\a", end="", flush=True)


def _show(camera, text):
    frame = camera.read_frame()
    if frame is None:
        return None, cv2.waitKey(30) & 0xFF
    view = frame.copy()
    cv2.putText(view, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
    cv2.imshow(WINDOW, view)
    return frame, cv2.waitKey(1) & 0xFF


def run_calibration(camera, face_mesh, config_path, settle=1.0, record=2.0):
    """Guide the user through each step and save the result. True on success."""
    samples = {}
    try:
        for step, prompt in STEPS:
            print(prompt + "  -> press SPACE (q to cancel)")
            key = None
            while key != ord(" "):
                _, key = _show(camera, prompt + " - press SPACE")
                if key == ord("q"):
                    print("Calibration cancelled.")
                    return False

            samples[step] = []
            start = time.time()
            while time.time() - start < settle + record:
                frame, key = _show(camera, prompt)
                if key == ord("q"):
                    print("Calibration cancelled.")
                    return False
                if frame is None or time.time() - start < settle:
                    continue
                landmarks = face_mesh.process(frame)
                if landmarks:
                    samples[step].append(measure(landmarks))
            _beep()

        thresholds = compute_thresholds(samples)
    except ValueError as error:
        print(f"Calibration failed: {error}")
        return False
    finally:
        cv2.destroyAllWindows()

    with open(config_path) as f:
        config = json.load(f)
    config.update(thresholds)
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
        f.write("\n")
    print(f"Saved to {config_path}: {thresholds}")
    return True

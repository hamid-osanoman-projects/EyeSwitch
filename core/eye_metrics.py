import numpy as np

# Landmark Indices from MediaPipe FaceMesh (468+ iris points)
# EAR Landmarks
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# Iris Landmarks
LEFT_IRIS = [474, 475, 476, 477]
RIGHT_IRIS = [469, 470, 471, 472]

def calculate_ear(eye_landmarks):
    """
    Calculate the Eye Aspect Ratio (EAR) for a given eye.
    Formula: EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)
    where p1, p2, p3, p4, p5, p6 are points of the eye in sequence.
    """
    if len(eye_landmarks) != 6:
        return 0.0

    p1, p2, p3, p4, p5, p6 = [np.array(p) for p in eye_landmarks]

    # Compute Euclidean distances
    dist_p2_p6 = np.linalg.norm(p2 - p6)
    dist_p3_p5 = np.linalg.norm(p3 - p5)
    dist_p1_p4 = np.linalg.norm(p1 - p4)

    if dist_p1_p4 == 0:
        return 0.0

    ear = (dist_p2_p6 + dist_p3_p5) / (2.0 * dist_p1_p4)
    return float(ear)


def calculate_iris_position(iris_landmarks, eye_landmarks):
    """
    Calculate the normalized X and Y position of the iris relative to the eye bounding box.
    iris_landmarks: list of (x,y) or (x,y,z) for the iris.
    eye_landmarks: list of (x,y) or (x,y,z) for the eye (used to calculate bounding box).
    
    Returns:
        (norm_x, norm_y)
        norm_x: 0.0 = far left, 1.0 = far right
        norm_y: 0.0 = top, 1.0 = bottom
    """
    if not iris_landmarks or not eye_landmarks:
        return 0.5, 0.5
        
    # Calculate iris center
    iris_pts = np.array(iris_landmarks)
    iris_center = np.mean(iris_pts, axis=0)
    
    # Eye bounding box limits
    eye_pts = np.array(eye_landmarks)
    min_x, max_x = np.min(eye_pts[:, 0]), np.max(eye_pts[:, 0])
    min_y, max_y = np.min(eye_pts[:, 1]), np.max(eye_pts[:, 1])
    
    # Avoid division by zero
    range_x = max_x - min_x
    range_y = max_y - min_y
    if range_x == 0: range_x = 1e-6
    if range_y == 0: range_y = 1e-6

    # Normalize position
    norm_x = (iris_center[0] - min_x) / range_x
    norm_y = (iris_center[1] - min_y) / range_y
    
    # Clip to 0.0 - 1.0
    norm_x = max(0.0, min(1.0, float(norm_x)))
    norm_y = max(0.0, min(1.0, float(norm_y)))
    
    return norm_x, norm_y


def get_gaze_zone(norm_x, norm_y, left_thresh=0.35, right_thresh=0.65, top_thresh=0.35, bottom_thresh=0.65):
    """
    Map normalized iris position to one of 9 zones.
    Zones:
    TOP-LEFT, TOP-CENTER, TOP-RIGHT
    MID-LEFT, CENTER, MID-RIGHT
    BOT-LEFT, BOT-CENTER, BOT-RIGHT
    """
    if norm_y < top_thresh:
        y_zone = "TOP"
    elif norm_y > bottom_thresh:
        y_zone = "BOT"
    else:
        y_zone = "MID"
        
    if norm_x < left_thresh:
        x_zone = "LEFT"
    elif norm_x > right_thresh:
        x_zone = "RIGHT"
    else:
        x_zone = "CENTER"
        
    if y_zone == "MID" and x_zone == "CENTER":
        return "CENTER"
        
    return f"{y_zone}-{x_zone}"

if __name__ == "__main__":
    # --------------------------
    # TESTS
    # --------------------------
    print("Testing EAR calculation...")
    # Simulate a perfectly open eye
    p1 = (0, 0)
    p2 = (1, 1)
    p3 = (2, 1)
    p4 = (3, 0)
    p5 = (2, -1)
    p6 = (1, -1)
    open_eye = [p1, p2, p3, p4, p5, p6]
    ear_open = calculate_ear(open_eye)
    print(f"  Open Eye EAR: {ear_open:.3f}")
    
    # Simulate a closed eye (y coordinates flattened)
    p1 = (0, 0)
    p2 = (1, 0.1)
    p3 = (2, 0.1)
    p4 = (3, 0)
    p5 = (2, -0.1)
    p6 = (1, -0.1)
    closed_eye = [p1, p2, p3, p4, p5, p6]
    ear_closed = calculate_ear(closed_eye)
    print(f"  Closed Eye EAR: {ear_closed:.3f}")
    
    assert ear_closed < 0.21, "Closed eye EAR should be < 0.21"
    
    print("\nTesting Iris position calculation...")
    # Eye corners
    eye_corners = [(0, 0), (10, 10)]  # Min (0,0), Max (10,10)
    iris_far_left = [(1, 4), (1, 6), (3, 6), (3, 4)] # Center is (2, 5) => norm_x=0.2, norm_y=0.5
    nx, ny = calculate_iris_position(iris_far_left, eye_corners)
    print(f"  Iris Far Left: nx={nx:.2f}, ny={ny:.2f}")
    assert nx == 0.2 and ny == 0.5, "Iris position math is wrong"
    
    print("\nTesting Gaze Zone mapping...")
    zone1 = get_gaze_zone(0.2, 0.2)
    zone2 = get_gaze_zone(0.5, 0.5)
    zone3 = get_gaze_zone(0.8, 0.8)
    print(f"  Zone (0.2, 0.2): {zone1}")
    print(f"  Zone (0.5, 0.5): {zone2}")
    print(f"  Zone (0.8, 0.8): {zone3}")
    
    assert zone1 == "TOP-LEFT"
    assert zone2 == "CENTER"
    assert zone3 == "BOT-RIGHT"
    
    print("\nAll tests passed successfully! ✓")

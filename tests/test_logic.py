import unittest

from core.calibration import compute_thresholds
from core.eye_metrics import get_gaze_zone
from core.gesture_engine import GestureEngine


def samples(open_ear=0.30, closed=0.10, left=0.35, center=0.50, right=0.65):
    values = {"center": (open_ear, center), "left": (open_ear, left),
              "right": (open_ear, right), "closed": (closed, center)}
    return {k: [v] * 20 for k, v in values.items()}


class CalibrationTests(unittest.TestCase):
    def test_thresholds_are_midpoints(self):
        result = compute_thresholds(samples())
        self.assertAlmostEqual(result["blink_threshold"], 0.2, places=2)
        self.assertAlmostEqual(result["gaze_left_threshold"], 0.425, places=2)
        self.assertAlmostEqual(result["gaze_right_threshold"], 0.575, places=2)

    def test_rejects_weak_recordings(self):
        for bad in (samples(closed=0.29), samples(left=0.50), samples(right=0.40), {}):
            with self.assertRaises(ValueError):
                compute_thresholds(bad)


class GestureTests(unittest.TestCase):
    def test_triple_blink(self):
        engine = GestureEngine({})
        results = [engine.process(ear, 0.5, 0.5) for ear in (0.1, 0.3, 0.1, 0.3, 0.1)]
        self.assertEqual(results[-1], "TRIPLE_BLINK")

    def test_center_gaze(self):
        self.assertEqual(get_gaze_zone(0.5, 0.5), "CENTER")


if __name__ == "__main__":
    unittest.main()

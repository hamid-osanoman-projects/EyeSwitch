import unittest

from actions.window_cycler import WindowCycler


class FakeWindows:
    def __init__(self):
        self.windows = [(1, "Notepad"), (2, "Calculator"), (3, "Chrome")]
        self.active = 1

    def list_windows(self):
        # Like Windows, list the active window first.
        return sorted(self.windows, key=lambda w: w[0] != self.active)

    def foreground(self):
        return self.active

    def activate(self, hwnd):
        self.active = hwnd
        return True


class WindowCyclerTests(unittest.TestCase):
    def test_visits_every_window_in_both_directions(self):
        cycler = WindowCycler(FakeWindows())
        self.assertEqual([cycler.step(1) for _ in range(3)], ["Calculator", "Chrome", "Notepad"])
        self.assertEqual([cycler.step(-1) for _ in range(3)], ["Chrome", "Calculator", "Notepad"])

    def test_closed_window_is_dropped(self):
        backend = FakeWindows()
        cycler = WindowCycler(backend)
        cycler.step(1)
        backend.windows = [(1, "Notepad"), (3, "Chrome")]
        backend.active = 1
        self.assertEqual(cycler.step(1), "Chrome")


if __name__ == "__main__":
    unittest.main()

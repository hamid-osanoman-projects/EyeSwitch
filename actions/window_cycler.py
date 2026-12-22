"""Cycle through open Windows apps, including minimized ones."""

OWN_WINDOW = "EyeSwitch Debug Overlay"


class WindowCycler:
    def __init__(self, backend):
        self.backend = backend
        self.order = []
        self.last = None

    def step(self, direction):
        """Activate the next (+1) or previous (-1) window. Returns its title."""
        open_windows = dict(self.backend.list_windows())
        # Keep a stable order: Windows reorders its own list after each switch.
        self.order = [h for h in self.order if h in open_windows]
        self.order += [h for h in open_windows if h not in self.order]
        if not self.order:
            return None

        current = self.backend.foreground()
        if current not in self.order:
            current = self.last
        if current in self.order:
            index = (self.order.index(current) + direction) % len(self.order)
        else:
            index = 0

        self.last = self.order[index]
        if not self.backend.activate(self.last):
            print(f"Windows did not allow switching to: {open_windows[self.last]}")
            return None
        return open_windows[self.last]


class Win32Backend:
    def __init__(self):
        import ctypes
        import win32api
        import win32con
        import win32gui
        self.ctypes, self.api, self.con, self.gui = ctypes, win32api, win32con, win32gui

    def _is_app_window(self, hwnd):
        gui, con = self.gui, self.con
        title = gui.GetWindowText(hwnd)
        if not gui.IsWindowVisible(hwnd) or title in ("", "Program Manager", OWN_WINDOW):
            return False
        style = gui.GetWindowLong(hwnd, con.GWL_EXSTYLE)
        if style & con.WS_EX_TOOLWINDOW:
            return False
        if gui.GetWindow(hwnd, con.GW_OWNER) and not style & con.WS_EX_APPWINDOW:
            return False
        # Skip "cloaked" windows: hidden Store apps and other virtual desktops.
        cloaked = self.ctypes.c_int(0)
        self.ctypes.windll.dwmapi.DwmGetWindowAttribute(
            self.ctypes.c_void_p(hwnd), 14,
            self.ctypes.byref(cloaked), self.ctypes.sizeof(cloaked))
        return not cloaked.value

    def list_windows(self):
        found = []

        def visit(hwnd, _):
            if self._is_app_window(hwnd):
                found.append((hwnd, self.gui.GetWindowText(hwnd)))

        self.gui.EnumWindows(visit, None)
        return found

    def foreground(self):
        return self.gui.GetForegroundWindow()

    def activate(self, hwnd):
        try:
            if self.gui.IsIconic(hwnd):
                self.gui.ShowWindow(hwnd, self.con.SW_RESTORE)
            # Windows only lets a background app change focus after a key press.
            self.api.keybd_event(self.con.VK_MENU, 0, 0, 0)
            try:
                self.gui.SetForegroundWindow(hwnd)
            finally:
                self.api.keybd_event(self.con.VK_MENU, 0, self.con.KEYEVENTF_KEYUP, 0)
            return True
        except Exception as error:
            print(f"Window switch error: {error}")
            return False

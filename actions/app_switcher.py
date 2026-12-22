import pyautogui
import platform
import time
import os

from actions.window_cycler import Win32Backend, WindowCycler

class AppSwitcher:
    """
    Platform-aware window switching class.
    Handles simulating keyboard shortcuts (Alt+Tab) and launching apps.
    """
    def __init__(self, config):
        self.config = config
        self.os_type = platform.system() # 'Windows', 'Darwin' (Mac), 'Linux'
        
        # PyAutoGUI settings
        pyautogui.PAUSE = 0.1
        self.cycler = WindowCycler(Win32Backend()) if self.os_type == 'Windows' else None

    def _cycle(self, direction):
        title = self.cycler.step(direction)
        if title:
            print(f"Switched to: {title}")
        
    def switch_last_used(self):
        """
        Triggered by Double Blink.
        Switches to the last used application (Alt+Tab on Windows/Linux, Cmd+Tab on Mac).
        """
        if self.os_type == 'Darwin':
            pyautogui.hotkey('command', 'tab')
        else:
            pyautogui.hotkey('alt', 'tab')
            
    def switch_next(self):
        """
        Triggered by Look Right.
        Cycles to the next app. We simulate Alt+Esc on Windows
        which cycles through windows directly without showing the Alt-Tab UI.
        """
        if self.os_type == 'Darwin':
            pyautogui.keyDown('command')
            pyautogui.press('tab')
            pyautogui.keyUp('command')
        elif self.os_type == 'Windows':
            self._cycle(1)
        else:
            pyautogui.hotkey('alt', 'tab')

    def switch_previous(self):
        """
        Triggered by Look Left.
        Cycles to the previous app.
        """
        if self.os_type == 'Darwin':
            pyautogui.keyDown('command')
            pyautogui.keyDown('shift')
            pyautogui.press('tab')
            pyautogui.keyUp('shift')
            pyautogui.keyUp('command')
        elif self.os_type == 'Windows':
            self._cycle(-1)
        else:
            pyautogui.hotkey('alt', 'shift', 'tab')

    def open_panic_app(self):
        """
        Triggered by Look Up-Left (Panic Mode).
        Opens or brings to front the configured panic app.
        """
        if self.os_type == 'Darwin':
            app = self.config.get("panic_app_mac", "Finder")
            os.system(f"open -a '{app}'")
        elif self.os_type == 'Windows':
            app = self.config.get("panic_app", "explorer.exe")
            # Using 'start' to launch or bring to focus on Windows
            os.system(f"start {app}")
        else:
            # Linux fallback
            app = self.config.get("panic_app", "nautilus")
            os.system(f"{app} &")

if __name__ == "__main__":
    # Test initialization
    print("Testing AppSwitcher...")
    mock_config = {
        "panic_app": "explorer.exe",
        "panic_app_mac": "Finder"
    }
    try:
        switcher = AppSwitcher(mock_config)
        print(f"  OS Detected: {switcher.os_type}")
        print("  Initialization OK.")
        
        print("\nNote: Automated tests for keypresses are skipped to prevent")
        print("unintended window switching during development.")
    except Exception as e:
        print(f"  Failed: {e}")

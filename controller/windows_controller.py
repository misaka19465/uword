from typing import Optional, Tuple
import win32gui
import win32api
import win32con
import time
from PIL import ImageGrab
from .base_controller import BaseController

window_name = "外研U词"

class WindowsController(BaseController):
    def __init__(self) -> None:
        super().__init__()
        self.hwnd: Optional[int] = None
        self.window_x: Optional[int] = None
        self.window_y: Optional[int] = None
        self.window_width: Optional[int] = None
        self.window_height: Optional[int] = None

    def connect(self) -> bool:
        try:
            self.hwnd = win32gui.FindWindow(None, window_name)
            if self.hwnd:
                # Get window position and size
                rect = win32gui.GetWindowRect(self.hwnd)
                self.window_x = rect[0]
                self.window_y = rect[1]
                self.window_width = rect[2] - rect[0]
                self.window_height = rect[3] - rect[1]
                return True
            return False
        except Exception as e:
            print(f"Error connecting: {e}")
            return False
    
    def check_connection(self) -> bool:
        if self.hwnd is None:
            return False
        try:
            title = win32gui.GetWindowText(self.hwnd)
            return window_name in title
        except:
            return False
    
    def capture_screenshot(self, save_path: str) -> bool:
        if not self.check_connection():
            return False
        assert self.window_x is not None and self.window_y is not None and self.window_width is not None and self.window_height is not None
        try:
            img = ImageGrab.grab(bbox=(self.window_x, self.window_y, self.window_x + self.window_width, self.window_y + self.window_height))
            img.save(save_path)
            return True
        except Exception as e:
            print(f"Error capturing screenshot: {e}")
            return False
    
    def get_screen_size(self) -> Optional[Tuple[int, int]]:
        if self.window_width is not None and self.window_height is not None:
            return (self.window_width, self.window_height)
        return None
    
    def tap(self, x: int, y: int) -> bool:
        if not self.check_connection():
            return False
        assert self.window_x is not None and self.window_y is not None
        try:
            # Activate window
            win32gui.SetForegroundWindow(self.hwnd)
            # Calculate screen coordinates
            screen_x = self.window_x + x
            screen_y = self.window_y + y
            # Simulate mouse click
            win32api.SetCursorPos((screen_x, screen_y))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, screen_x, screen_y, 0, 0)
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, screen_x, screen_y, 0, 0)
            return True
        except Exception as e:
            print(f"Error tapping: {e}")
            return False
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int) -> bool:
        if not self.check_connection():
            return False
        assert self.window_x is not None and self.window_y is not None
        try:
            win32gui.SetForegroundWindow(self.hwnd)
            screen_x1 = self.window_x + x1
            screen_y1 = self.window_y + y1
            screen_x2 = self.window_x + x2
            screen_y2 = self.window_y + y2
            win32api.SetCursorPos((screen_x1, screen_y1))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, screen_x1, screen_y1, 0, 0)
            time.sleep(duration_ms / 1000.0)
            win32api.SetCursorPos((screen_x2, screen_y2))
            win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, screen_x2, screen_y2, 0, 0)
            return True
        except Exception as e:
            print(f"Error swiping: {e}")
            return False
        
    def scroll(self, direction: str, amount: int) -> bool:
        if not self.check_connection():
            return False
        if self.window_width is None or self.window_height is None:
            return False
        assert self.window_x is not None and self.window_y is not None
        center_x = self.window_x + self.window_width // 2
        center_y = self.window_y + self.window_height // 2
        if direction == "up":
            delta = 120
        elif direction == "down":
            delta = -120
        else:
            return False
        try:
            win32gui.SetForegroundWindow(self.hwnd)
            win32api.SetCursorPos((center_x, center_y))
            for _ in range(amount):
                win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, center_x, center_y, delta, 0)
            return True
        except Exception as e:
            print(f"Error scrolling: {e}")
            return False
    
    def input_text(self, text: str) -> bool:
        if not self.check_connection():
            return False
        try:
            win32gui.SetForegroundWindow(self.hwnd)
            # Use win32api.keybd_event to input text
            for char in text:
                vk = win32api.VkKeyScan(char)
                if vk == -1:
                    continue
                win32api.keybd_event(vk & 0xFF, 0, 0, 0)
                win32api.keybd_event(vk & 0xFF, 0, win32con.KEYEVENTF_KEYUP, 0)
            return True
        except Exception as e:
            print(f"Error inputting text: {e}")
            return False

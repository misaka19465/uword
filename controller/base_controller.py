from typing import Optional, Tuple


class BaseController:
    def __init__(self) -> None:
        pass

    def connect(self) -> bool:
        return False

    def check_connection(self) -> bool:
        return False

    def capture_screenshot(self, save_path: str) -> bool:
        return False
    
    def get_screen_size(self) -> Optional[Tuple[int, int]]:
        return None

    def tap(self, x: int, y: int) -> bool:
        return False

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int) -> bool:
        return False

    def scroll(self, direction: str, amount: int) -> bool:
        direction = direction.lower()
        if direction not in ['up', 'down']:
            return False
        return True

    def input_text(self, text: str) -> bool:
        return False
from typing import Optional, Tuple
import subprocess
import time
from .base_controller import BaseController

window_name = "外研U词"

class XorgController(BaseController):
    def __init__(self) -> None:
        super().__init__()
        self.window_id: Optional[str] = None
        self.window_width: Optional[int] = None
        self.window_height: Optional[int] = None

    def connect(self) -> bool:
        try:
            result = subprocess.run(' '.join(['xdotool', 'search', '--name', window_name]), capture_output=True, text=True, timeout=5, shell=True)
            if result.returncode == 0:
                window_ids = result.stdout.strip().split('\n')
                if window_ids and window_ids[0]:
                    self.window_id = window_ids[0]
                    # 获取窗口几何信息
                    subprocess.run(' '.join(['xdotool', 'windowmove','--sync', self.window_id,'0','0','windowsize',self.window_id,'1080','2340']), check=True, timeout=5, shell=True)
                    geom = subprocess.run(' '.join(['xdotool', 'getwindowgeometry', self.window_id]), capture_output=True, text=True, timeout=5, shell=True)
                    if geom.returncode == 0:
                        lines = geom.stdout.split('\n')
                        for line in lines:
                            if 'Position:' in line:
                                pos_part = line.split('Position:')[1].strip()
                                pos = pos_part.split(',')
                                #self.window_x = int(pos[0].strip())
                                #self.window_y = int(pos[1].split()[0].strip())
                            elif 'Geometry:' in line:
                                size_part = line.split('Geometry:')[1].strip()
                                size = size_part.split('x')
                                self.window_width = int(size[0].strip())
                                self.window_height = int(size[1].strip())
                        return True
            return False
        except subprocess.TimeoutExpired:
            return False
        except Exception as e:
            print(f"Error connecting: {e}")
            return False
    
    def check_connection(self) -> bool:
        if self.window_id is None:
            return False
        result = subprocess.run(' '.join(['xdotool', 'getwindowname', self.window_id]), capture_output=True, text=True, timeout=5, shell=True)
        return result.returncode == 0 and window_name in result.stdout
    def capture_screenshot(self, save_path: str) -> bool:
        if not self.check_connection():
            return False
        assert self.window_id is not None
        try:
            subprocess.run(' '.join(['import', '-window', self.window_id, save_path]), check=True, timeout=10, shell=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except subprocess.TimeoutExpired:
            return False
    
    def get_screen_size(self) -> Optional[Tuple[int, int]]:
        if self.window_width is not None and self.window_height is not None:
            return (self.window_width, self.window_height)
        return None
    
    def tap(self, x: int, y: int) -> bool:
        if not self.check_connection():
            return False
        assert self.window_id is not None
        try:
            subprocess.run(' '.join(['xdotool', 'windowactivate', '--sync', self.window_id]), check=True, timeout=5, shell=True)
            subprocess.run(' '.join(['xdotool', 'mousemove', '-w', self.window_id, str(x), str(y), 'click', '1']), check=True, timeout=5, shell=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except subprocess.TimeoutExpired:
            return False
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int) -> bool:
        if not self.check_connection():
            return False
        assert self.window_id is not None
        try:
            subprocess.run(' '.join(['xdotool', 'windowactivate', '--sync', self.window_id]), check=True, timeout=5, shell=True)
            subprocess.run(' '.join(['xdotool', 'mousemove', '-w', self.window_id, str(x1), str(y1), 'mousedown', '1']), check=True, timeout=5, shell=True)
            time.sleep(duration_ms / 1000.0)
            subprocess.run(' '.join(['xdotool', 'mousemove', '-w', self.window_id, str(x2), str(y2), 'mouseup', '1']), check=True, timeout=5, shell=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except subprocess.TimeoutExpired:
            return False
        
    def scroll(self, direction: str, amount: int) -> bool:
        if not self.check_connection():
            return False
        if self.window_width is None or self.window_height is None:
            return False
        assert self.window_id is not None
        center_x = self.window_width // 2
        center_y = self.window_height // 2
        if direction == "up":
            button = 4
        elif direction == "down":
            button = 5
        else:
            return False
        try:
            subprocess.run(' '.join(['xdotool', 'windowactivate', '--sync', self.window_id]), check=True, timeout=5, shell=True)
            subprocess.run(' '.join(['xdotool', 'mousemove', '-w', self.window_id, str(center_x), str(center_y), 'click', '--repeat', str(amount), str(button)]), check=True, timeout=5, shell=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except subprocess.TimeoutExpired:
            return False
    
    def input_text(self, text: str) -> bool:
        if not self.check_connection():
            return False
        assert self.window_id is not None
        try:
            subprocess.run(' '.join(['xdotool', 'windowactivate', '--sync', self.window_id]), check=True, timeout=5, shell=True)
            subprocess.run(' '.join(['xdotool', 'type', '--window', self.window_id, text]), check=True, timeout=10, shell=True)
            return True
        except subprocess.CalledProcessError:
            return False
        except subprocess.TimeoutExpired:
            return False

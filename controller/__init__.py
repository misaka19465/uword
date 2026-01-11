import platform

from .adb_controller import ADBController
if platform.system() == "Linux":
    from .xorg_controller import XorgController
if platform.system() == "Windows":
    from .windows_controller import WindowsController
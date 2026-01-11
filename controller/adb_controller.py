#!/usr/bin/env python3
"""
ADB utility module
Provides basic ADB-related functions
"""

import os
import subprocess
import traceback
from typing import Optional, Tuple

from .base_controller import BaseController

class ADBController(BaseController):
    """ADB Controller class"""
    
    def __init__(self) -> None:
        super().__init__()
    
    def connect(self) -> bool:
        """
        Try to connect to ADB device
        
        Returns:
            bool: Whether the connection is successful
        """
        try:
            subprocess.run(
                ['adb', 'start-server'],
                check=True,
                capture_output=True
            )
            return True
        except FileNotFoundError:
            traceback.print_exc()
            return False
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False

    def check_connection(self) -> bool:
        """
        Check ADB connection status
        
        Returns:
            bool: Whether a device is connected
        """
        try:
            result = subprocess.run(
                ['adb', 'devices'],
                capture_output=True,
                text=True,
                check=True
            )
            # Check if a device is connected
            lines = result.stdout.strip().split('\n')
            if len(lines) > 1 and 'device' in lines[1].lower():
                return True
            else:
                return False
        except FileNotFoundError:
            traceback.print_exc()
            return False
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False
    
    def capture_screenshot(self, save_path: str = "screenshot.png") -> bool:
        """
        Capture a screenshot from the phone
        
        Args:
            save_path: Save path
            
        Returns:
            bool: Whether successful
        """
        # Check if the screenshot file already exists, delete if it does
        if os.path.exists(save_path):
            os.remove(save_path)
        try:
            # Take screenshot on the phone
            subprocess.run(
                ['adb', 'shell', 'screencap', '-p', '/sdcard/screenshot.png'],
                check=True,
                capture_output=True
            )
            # Pull the screenshot to the computer
            subprocess.run(
                ['adb', 'pull', '/sdcard/screenshot.png', save_path],
                check=True,
                capture_output=True
            )
            # Delete the screenshot from the phone
            subprocess.run(
                ['adb', 'shell', 'rm', '/sdcard/screenshot.png'],
                check=True,
                capture_output=True
            )
            return True
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False

    def get_screen_size(self) -> Optional[Tuple[int, int]]:
        """
        Get screen resolution
        
        Returns:
            (width, height) or None
        """
        try:
            result = subprocess.run(
                ['adb', 'shell', 'wm', 'size'],
                capture_output=True,
                text=True,
                check=True
            )
            # Output format: Physical size: 1080x2400
            output = result.stdout.strip()
            if 'physical size:' in output.lower():
                size_str = output.split('Physical size:')[1].strip()
                width, height = map(int, size_str.split('x'))
                return (width, height)
            return None
        except (subprocess.CalledProcessError, ValueError, IndexError):
            traceback.print_exc()
            return None
    
    def tap(self, x: int, y: int) -> bool:
        """
        Simulate tap at specified coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            bool: Whether successful
        """
        try:
            subprocess.run(
                ['adb', 'shell', 'input', 'tap', str(x), str(y)],
                check=True
            )
            return True
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False
    
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300) -> bool:
        """
        Simulate swipe
        
        Args:
            x1: Start X coordinate
            y1: Start Y coordinate
            x2: End X coordinate
            y2: End Y coordinate
            duration: Swipe duration (milliseconds)
            
        Returns:
            bool: Whether successful
        """
        try:
            subprocess.run(
                ['adb', 'shell', 'input', 'swipe', 
                 str(x1), str(y1), str(x2), str(y2), str(duration_ms)],
                check=True
            )
            return True
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False
    
    def scroll(self, direction: str, amount: int) -> bool:
        if not super().scroll(direction, amount):
            return False
        size = self.get_screen_size()
        if size is None:
            return False
        width, height = size
        if direction == 'up':
            return self.swipe(width // 2, height // 2 - amount // 2, width // 2, height // 2 + amount // 2, duration_ms=300)
        else:
            return self.swipe(width // 2, height // 2 + amount // 2, width // 2, height // 2 - amount // 2, duration_ms=300)
        
    def input_text(self, text: str) -> bool:
        """
        Input text
        
        Args:
            text: Text to input
            
        Returns:
            bool: Whether successful
        """
        try:
            # Need to escape special characters
            escaped_text = text.replace(' ', '%s')
            subprocess.run(
                ['adb', 'shell', 'input', 'text', escaped_text],
                check=True
            )
            return True
        except subprocess.CalledProcessError:
            traceback.print_exc()
            return False

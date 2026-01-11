#!/usr/bin/env python3
"""
OCR utility module
Provides reusable OCR recognition functions, supporting region-specific recognition
"""

import os
import traceback
from typing import List, Optional, Tuple
import cv2

def normalize_fullwidth_to_halfwidth(text: str) -> str:
    """
    Convert full-width letters to half-width letters.
    
    Args:
        text: Input text
        
    Returns:
        Text with full-width letters converted to half-width
    """
    result = []
    for char in text:
        code = ord(char)
        # Full-width uppercase A-Z: U+FF21 to U+FF3A -> U+0041 to U+005A
        if 0xFF21 <= code <= 0xFF3A:
            result.append(chr(code - 0xFF21 + 0x0041))
        # Full-width lowercase a-z: U+FF41 to U+FF5A -> U+0061 to U+007A
        elif 0xFF41 <= code <= 0xFF5A:
            result.append(chr(code - 0xFF41 + 0x0061))
        # Full-width digits 0-9: U+FF10 to U+FF19 -> U+0030 to U+0039
        elif 0xFF10 <= code <= 0xFF19:
            result.append(chr(code - 0xFF10 + 0x0030))
        # Full-width dot
        elif code == 0xFF0E:  # Full-width dot
            result.append('.')
        # Full-width comma
        elif code == 0xFF0C:  # Full-width comma
            result.append(',')
        # Full-width space
        elif code == 0x3000:  # Full-width space
            result.append(' ')
        else:
            result.append(char)
    return ''.join(result)


class OCRResult:
    """OCR recognition result"""
    
    def __init__(self, text: str, confidence: float, x: int, y: int, width: int, height: int):
        """
        Args:
            text: Recognized text
            confidence: Confidence score
            x: Top-left X coordinate
            y: Top-left Y coordinate
            width: Width
            height: Height
        """
        self.text = normalize_fullwidth_to_halfwidth(text)
        self.confidence = confidence
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    
    def __repr__(self):
        return f"OCRResult(text='{self.text}', confidence={self.confidence:.2f}, " \
               f"pos=({self.x}, {self.y}), size=({self.width}x{self.height}))"
    
    def center(self) -> Tuple[int, int]:
        """Get center coordinates"""
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    def bottom_right_score(self) -> float:
        """Calculate bottom-right score (for sorting)"""
        return self.x + self.y + self.width + self.height


class OCRHelper:
    """OCR helper class"""
    
    def __init__(self, lang: str = 'ch', use_gpu: bool = False):
        """
        Initialize OCR engine
        
        Args:
            lang: Language, 'ch'(Chinese), 'en'(English), etc.
            use_gpu: Use GPU acceleration (parameter retained for compatibility but not passed to PaddleOCR)
        """
        from paddleocr import PaddleOCR
        # Use new PaddleOCR API
        self.ocr = PaddleOCR(
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            lang=lang
        )
    
    def recognize(
        self,
        image_path: str,
        region: Optional[Tuple[int, int, int, int]] = None,
        target_text: Optional[str] = None
    ) -> List[OCRResult]:
        """
        Recognize text in image
        
        Args:
            image_path: Image file path
            region: Recognition region (x, y, width, height), None for full image
            target_text: Target text, None to return all results
            
        Returns:
            List of OCRResult
        """
        try:
            if not os.path.exists(image_path):
                return []
            
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return []
            
            # 裁剪指定区域
            region_offset = (0, 0)
            if region:
                x, y, w, h = region
                img = img[y:y+h, x:x+w]
                region_offset = (x, y)
            
            # OCR recognition - using new PaddleOCR predict API
            # Save temporary image for predict use
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                tmp_path = tmp.name
                cv2.imwrite(tmp_path, img)
            
            try:
                # Use new API
                results = self.ocr.predict(input=tmp_path)
                
                if not results:
                    return []
                
                # New API returns result object list, each is a dict
                ocr_results = []
                for res in results:
                    # Get data from result dict
                    if 'rec_texts' not in res or not res['rec_texts']:
                        continue
                        
                    texts = res['rec_texts']
                    scores = res['rec_scores']
                    polys = res['rec_polys']
                    
                    for text, confidence, box in zip(texts, scores, polys):
                        # Filter target text
                        if target_text and target_text not in text:
                            continue
                        
                        # Calculate bounding box
                        x_coords = [point[0] for point in box]
                        y_coords = [point[1] for point in box]
                        
                        min_x = int(min(x_coords)) + region_offset[0]
                        min_y = int(min(y_coords)) + region_offset[1]
                        max_x = int(max(x_coords)) + region_offset[0]
                        max_y = int(max(y_coords)) + region_offset[1]
                        
                        width = max_x - min_x
                        height = max_y - min_y
                        
                        result = OCRResult(
                            text=text,
                            confidence=confidence,
                            x=min_x,
                            y=min_y,
                            width=width,
                            height=height
                        )
                        ocr_results.append(result)
            finally:
                # Clean up temporary file
                os.unlink(tmp_path)
            
            return ocr_results
        except Exception:
            traceback.print_exc()
            return []
    
    def find_text(
        self,
        image_path: str,
        target_text: str,
        region: Optional[Tuple[int, int, int, int]] = None
    ) -> List[OCRResult]:
        """
        Find positions containing specified text
        
        Args:
            image_path: Image file path
            target_text: Text to find
            region: Search region (x, y, width, height)
            
        Returns:
            List of matching OCRResult
        """
        return self.recognize(image_path, region=region, target_text=target_text)
    
    def find_bottom_right(
        self,
        image_path: str,
        target_text: str,
        region: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[OCRResult]:
        """
        Find the bottom-right most specified text
        
        Args:
            image_path: Image file path
            target_text: Text to find
            region: Search region (x, y, width, height)
            
        Returns:
            Bottom-right most OCRResult, None if not found
        """
        results = self.find_text(image_path, target_text, region)
        
        if not results:
            return None
        
        # Sort by bottom-right score, take the max
        bottom_right = max(results, key=lambda r: r.bottom_right_score())
        
        return bottom_right
    
    @staticmethod
    def filter_results_by_region(
        results: List[OCRResult],
        region: Tuple[int, int, int, int]
    ) -> List[OCRResult]:
        """
        Filter OCR results to only include those completely within the specified region.
        
        Args:
            results: List of OCRResult to filter
            region: Region as (x, y, width, height) where (x,y) is top-left corner
            
        Returns:
            List of OCRResult that are completely within the region
        """
        x, y, width, height = region
        x2, y2 = x + width, y + height
        filtered = []
        for result in results:
            # Check if both top-left and bottom-right corners are within the region
            if (result.x >= x and result.y >= y and
                (result.x + result.width) <= x2 and
                (result.y + result.height) <= y2):
                filtered.append(result)
        return filtered


# Convenience function
def quick_find_text(
    image_path: str,
    target_text: str,
    region: Optional[Tuple[int, int, int, int]] = None,
    lang: str = 'ch'
) -> List[OCRResult]:
    """
    Quick find text (convenience function)
    
    Args:
        image_path: Image path
        target_text: Target text
        region: Recognition region
        lang: Language
        
    Returns:
        List of OCRResult
    """
    ocr = OCRHelper(lang=lang)
    return ocr.find_text(image_path, target_text, region)

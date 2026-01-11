
import traceback
from typing import List, Tuple
from utils import AIHelper
from utils import OCRHelper, OCRResult
import numpy as np
import cv2
import itertools

class QuestionHelper:
    def __init__(self, ai_helper: AIHelper):
        self.ai_helper = ai_helper

    
    def multiple_choices(self, word: str, choices: list[str]) -> int | None:
        prompt = f"""You are a helpful assistant that helps users choose the correct Chinese meaning of a word from multiple choices.
The word is: {word}
The choices are:
"""
        for idx, choice in enumerate(choices):
            prompt += f"{idx + 1}. {choice}\n"
        prompt += "Please provide the number of the choice with the closest Chinese meaning. REMEMBER to only respond with the number, no any other text."

        response_text = self.ai_helper.generate_text(prompt)
        if response_text is None:
            return None
        
        # Extract the number from the response
        for line in response_text.splitlines():
            line = line.strip()
            if line.isdigit():
                choice_index = int(line) - 1
                if 0 <= choice_index < len(choices):
                    return choice_index
        
        return None

    def connect_word_parts(self, parts: list[OCRResult], word: str) -> list[OCRResult] | None:
        word_lower = word.lower().strip()
        # Try all possible combinations of two parts
        for combo in itertools.combinations(range(len(parts)), 2):
            i, j = combo
            if parts[i].text.lower().strip() + parts[j].text.lower().strip() == word_lower:
                return [parts[i], parts[j]]
            elif parts[j].text.lower().strip() + parts[i].text.lower().strip() == word_lower:
                return [parts[j], parts[i]]
        return None
    

    def find_options(self, results: List[OCRResult], image_path: str, _start_y: int, screen_width: int, screen_height: int, ref_screen_height: int) -> Tuple[List[str], int]:
        """
        Find multiple choice options by locating gray pixels below the word.
        
        Args:
            results: OCR results from the image
            image_path: Image file path
            screen_width: Screen width
            
        Returns:
            Tuple of (list of option texts, start_y of options)
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                return [], -1
            
            height, width = img.shape[:2]
            
            # Start scanning from below the word
            start_y = _start_y
            
            # Find the topmost gray pixel (0xf7f7f7), prioritizing y, then leftmost x
            # The pixel must have a 3x3 area below and to the right that are all gray
            gray_color = (247, 247, 247)  # 0xf7f7f7 in BGR
            
            # Create a boolean mask for gray pixels
            gray_mask = np.all(img == gray_color, axis=2)
            
            # Use convolution to find 3x3 regions that are all gray
            kernel = np.ones((3, 3), dtype=np.uint8)
            filtered = cv2.filter2D(gray_mask.astype(np.uint8), -1, kernel)
            valid_regions = (filtered == 9)
            
            # Only consider regions from start_y onwards
            valid_regions[:start_y, :] = False
            
            # Find positions where the top-left pixel is gray and the 5x5 is valid
            candidate_mask = gray_mask & valid_regions
            
            # Get coordinates of valid positions
            ys, xs = np.where(candidate_mask)
            
            if len(ys) == 0:
                return [], -1
            
            # Find the one with smallest y, then smallest x
            min_idx = np.lexsort((xs, ys))
            min_y = ys[min_idx[0]]
            min_x = xs[min_idx[0]]
            
            options = []
            option_height = 155 / ref_screen_height * height  # Approximate height of each option
            option_spacing = 50 / ref_screen_height * height  # Approximate spacing between options
            
            for i in range(4):  # Assuming 4 choices
                option_y = min_y + i * (option_height + option_spacing)
                if option_y + option_height > height:
                    break
                
                # Filter results within the option region
                region_results = OCRHelper.filter_results_by_region(
                    results,
                    region=(0, int(option_y), screen_width, option_height)
                )
                
                # Concatenate all recognized texts in the region
                option_text = ''.join([r.text for r in region_results])
                # No spaces, for better cache detection
                options.append(option_text.replace(' ', '').strip())
            
            return options, int(min_y)
        except Exception:
            traceback.print_exc()
            return [], -1
    

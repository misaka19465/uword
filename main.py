#!/usr/bin/env python3
"""
"""

import re
import argparse
from time import sleep,time
from typing import Callable
from utils import normalize_fullwidth_to_halfwidth

max_retries = 3
choices_count = 4
screenshot_path = "screenshot/screenshot.png"
size_x, size_y = 0, 0
size_ref_x, size_ref_y = 1080, 2340
words = []

meaning_types = [
    "vi.", # intransitive verb
    "vt.", # transitive verb
    "n.", # noun
    "a.", # adjective
    "ad.", # adverb
    "prep.", # preposition
    "conj.", # conjunction
    "int.", # interjection
    "abbr.", # abbreviation
    "aux.", # auxiliary verb
]

# TODO: make it a cmdline argument
words_count = -1

texts = {
    "next": "下一个",
    "start": "开始练习",
    "submit": "提交",
    "learnt": "学完了"
}

ocr_helper = None

next_button_pos = None
start_button_pos = None
submit_button_pos = None

def do_with_retry(name: str, action: Callable[[], bool]) -> bool:
    retries = 0
    while retries < max_retries:
        if action():
            return True
        retries += 1
        print(f"Failed to {name}, Retry, {retries}/{max_retries}")
    return False

def get_screen_size() -> bool:
    global size_x, size_y
    size = controller.get_screen_size()
    if size is None:
        return False
    size_x, size_y = size
    print(f"Screen size: {size_x}x{size_y}")
    return True

def capture_screenshot() -> bool:
    return controller.capture_screenshot(screenshot_path)

def get_x_ratio(x: int) -> int:
    """Get relative X position based on screen size"""
    return int(x / size_ref_x * size_x)

def get_y_ratio(y: int) -> int:
    """Get relative Y position based on screen size"""
    return int(y / size_ref_y * size_y)

if __name__ == "__main__":
    start_time = time()

    import signal
    session_cache_keys = set()

    def cleanup_cache():
        if session_cache_keys:
            print("Cleaning up session cache...")
            for key in session_cache_keys:
                # Delete all answers for this key
                answers = answer_cache.get_answers(key)
                for ans in answers:
                    answer_cache.delete_answer(key, ans)
            print("Session cache cleaned.")

    # Register cleanup for signals (SIGINT, SIGTERM)
    def handle_signal(signum, frame):
        cleanup_cache()
        exit(-1)
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    parser = argparse.ArgumentParser(description="Uword automation script")
    parser.add_argument('-t', '--target', choices=['android', 'xorg', 'windows'], default='android', help='Choose controller: android, xorg, or windows')
    parser.add_argument('-c', '--count', type=int, default=-1, help='Words count')
    parser.add_argument('-k', '--key', default="", help='AI model key')
    parser.add_argument('--base-url', default="https://api.lkeap.cloud.tencent.com/v1", help='AI base URL')
    parser.add_argument('--model', default="deepseek-v3.1-terminus", help='AI model name')
    parser.add_argument('--cache-db', default="answer_cache.db", help='Answer cache database path')
    
    args = parser.parse_args()
    
    # Set controller based on target
    from platform import system as get_platform
    if args.target == 'android':
        from controller import ADBController
        controller = ADBController()
    elif args.target == 'xorg' and get_platform() == "Linux":
        from controller import XorgController
        controller = XorgController()
    elif args.target == 'windows' and get_platform() == "Windows":
        from controller import WindowsController
        controller = WindowsController()
    else:
        print("Invalid target controller.")
        exit(-1)
    
    # Set words_count
    words_count = args.count

    # Initialize OCR helper
    print("Initializing OCR...")
    from utils import OCRHelper
    ocr_helper = OCRHelper()
    
    # Initialize AI helper
    from utils import AIHelper
    ai_helper = AIHelper(args.key, args.base_url, args.model)

    # Initialize question helper
    from utils import QuestionHelper
    question_helper = QuestionHelper(ai_helper)

    # Initialize answer cache
    from utils import AnswerCache
    answer_cache = AnswerCache(args.cache_db)

    # Check device connection
    if not controller.connect() or not controller.check_connection():
        print("No connection.")
        exit(-1)
    print("Device connected.")

    # Get screen size
    do_with_retry("get screen size", get_screen_size)   # 1080,2340

    # Get words count
    if words_count <= 0:
        print("Words count not set.")
        print("Try to get words count automatically...")
        do_with_retry("capture screenshot", capture_screenshot)
        results = ocr_helper.recognize(screenshot_path,(0,get_y_ratio(300), size_x // 2, get_y_ratio(100)))
        if len(results) != 1:
            print("Cannot find words count. Please input manually:")
            words_count = int(input("Words count: "))
            if words_count <= 0:
                print("Invalid words count.")
                exit(-1)
        else:
            # Already learned 1/xx
            result_text = normalize_fullwidth_to_halfwidth(results[0].text.strip())
            match = re.search(r'\/(\d+)', result_text)
            if match:
                words_count = int(match.group(1))
                print(f"Found words count: {words_count}")
            else:
                print("Cannot parse words count. Please input manually:")
                words_count = int(input("Words count: "))
                if words_count <= 0:
                    print("Invalid words count.")
                    exit(-1)


    # Collect words
    while True:
        if len(words) >= words_count:
            break
        # Capture screenshot
        do_with_retry("capture screenshot", capture_screenshot)
        
        # Find word
        results = ocr_helper.recognize(screenshot_path, (0,get_y_ratio(500), size_x, get_y_ratio(150)))

        if len(results) < 1:
            print("Cannot find the text. Report to developer.")
            exit(-1)
        result_text = ""
        for r in results:
            result_text += r.text.strip() + " "
        result_text = normalize_fullwidth_to_halfwidth(result_text.strip()).lower()
        
        # Parse word
        import re
        match_1 = re.match(r'^([a-zA-Z]+)\(([a-zA-Z]+)\)([a-zA-Z]+)$', result_text)
        match_2 = re.match(r'^([a-zA-Z]+)\(([a-zA-Z]+)\)$', result_text)
        if match_1:
            # Format: colo(u)r
            group1, group2, group3 = match_1.groups()
            a = group1 + group3
            b = group1 + group2 + group3
            word_to_add = (a, b)
            print(f"Found word: {a} ({b}), {len(words) + 1} / {words_count}.")
        elif match_2:
            # Format: ax(e)
            group1, group2 = match_2.groups()
            a = group1
            b = group1 + group2
            word_to_add = (a, b)
            print(f"Found word: {a} ({b}), {len(words) + 1} / {words_count}.")
        elif " (" in result_text.lower() and result_text.endswith(")"):
            # Format: license (licence)
            parts = result_text.split(" (")
            a = parts[0]
            b = parts[1][:-1]  # remove )
            word_to_add = (a, b)
            print(f"Found word: {a} ({b}), {len(words) + 1} / {words_count}.")
        else:
            a = result_text
            b = None
            word_to_add = result_text
            print(f"Found word: {result_text}, {len(words) + 1} / {words_count}.")
        
        # Check for duplicate
        is_duplicate = False
        for w in words:
            if isinstance(w, tuple):
                if w[0] == a or w[1] == a or (b and (w[0] == b or w[1] == b)):
                    is_duplicate = True
                    break
            else:
                if w == a or (b and w == b):
                    is_duplicate = True
                    break
        if is_duplicate:
            print(f"Found duplicate word, retrying...")
            continue
        
        words.append(word_to_add)

        # As the next button position is fixed, we need to find it only once
        if next_button_pos is None:
            # Find "next" button
            print("Looking for next button...")

            # Scroll to make sure no text is behind the button
            controller.scroll('down', 500)
            sleep(1)
            do_with_retry("capture screenshot", capture_screenshot)

            results = ocr_helper.find_bottom_right(screenshot_path, texts["next"], (0,get_y_ratio(300),size_x,size_y-get_y_ratio(300)))
            if results is None:
                print("Cannot find the next button. Report to developer.")
                exit(-1)
            next_button_pos = results.center()
            print("Found next button at:", next_button_pos)
            # Click "next" button
            controller.tap(next_button_pos[0], next_button_pos[1])
            sleep(1)  # Wait for UI update
        else:
            # Click "next" button
            controller.tap(next_button_pos[0], next_button_pos[1])
            sleep(0.1)  # Wait for UI update

    print(f"Collected words: {words}")

    # Click "start" button
    print("Looking for start button...")
    # The start button position is the same as next button, so no need to find it again
    # TODO: may need update if the UI changes
    '''
    # No need to capture screenshot again
    results = ocr_helper.find_bottom_right(screenshot_path, texts["start"], (0,0,size_x,size_y))
    if results is None:
        print("Cannot find the start button. Report to developer.")
        exit(-1)
    start_button_pos = results.center()
    '''
    # Use the same position as next button
    if next_button_pos is None:
        print("Cannot find the start button position. Report to developer.")
        exit(-1)
    start_button_pos = next_button_pos
    print("Found start button at:", start_button_pos)

    # Click "start" button
    controller.tap(start_button_pos[0], start_button_pos[1])

    # Wait for the practice to start
    print("Waiting for the practice to start...")
    sleep(5)

    # TODO: For now, the order of questions is the same as words collected

    # Used to record information of the previous question
    prev_word = None
    prev_choices = None
    prev_chosen_index = None

    for index, word in enumerate(words):
        try:
            # Convert tuple word to string for cache key
            def word_to_cache_key(word):
                if isinstance(word, tuple):
                    return f"{word[0]}|{word[1]}"
                return str(word)

            print(f"Processing word \"{word}\", {index + 1} / {len(words)}")
            do_with_retry("capture screenshot", capture_screenshot)

            # TODO: For now, there are three types of questions.
            # Two types are basically the same (choose Chinese meaning),
            # the other type is to connect two parts to form the word.

            # To distinguish them, we can check if there is the word itself in all text on screen.

            results = ocr_helper.recognize(screenshot_path, (0,get_y_ratio(300),size_x,size_y-get_y_ratio(300)))
            if results is None:
                raise Exception("OCR failed.")

            all_text = normalize_fullwidth_to_halfwidth("".join([r.text for r in results])).lower()

            # Check if the previous question was answered incorrectly (at this time word is the new question, previous question info needs to use prev_* variables)
            if texts["learnt"] in all_text:
                print(f"Previous word answer incorrect. Please manually move to the question of \"{word}\". After that, press Enter to continue.")
                # If the previous question was a multiple choice and has cache, delete the cache
                if prev_word is not None and prev_choices is not None and prev_chosen_index is not None:
                    print(f"Answer incorrect for {prev_word}, removing cached answer: {prev_choices[prev_chosen_index]}")
                    print(f"You may select the correct answer manually for cache. Type 1-4 to select, or just press Enter to skip:")
                    answer_cache.delete_answer(word_to_cache_key(prev_word), prev_choices[prev_chosen_index])
                user_choice = input()
                if user_choice in ['1','2','3','4']:
                    choice_index = int(user_choice) - 1

                    # Never None here. Use assert to pass pylance check
                    assert prev_choices is not None

                    answer_cache.add_answer(word_to_cache_key(prev_word), prev_choices[choice_index])
                    print(f"Manually cached answer: {prev_choices[choice_index]}")
                do_with_retry("capture screenshot", capture_screenshot)
                results = ocr_helper.recognize(screenshot_path, (0,get_y_ratio(300),size_x,size_y-get_y_ratio(300)))
                if results is None:
                    raise Exception("OCR failed.")
                all_text = normalize_fullwidth_to_halfwidth("".join([r.text for r in results])).replace(' ', '').lower()

            # Count occurrences of meaning types
            meaning_type_count = sum(all_text.count(mt) for mt in meaning_types)

            if meaning_type_count >= 2:
                # This is a multiple choice question
                print(f"Question of \"{word}\": multiple choices.")

                # Find options using new method
                choices, options_start_y = question_helper.find_options(results, screenshot_path, get_y_ratio(300), size_x, size_y, size_ref_y)
                if len(choices) != choices_count:
                    raise Exception(f"Found {len(choices)} choices, expected {choices_count}.")
                for i, choice in enumerate(choices):
                    print(f"  Found choice: {choice}")

                # --- Cache mechanism begin ---
                cache_key = word_to_cache_key(word)
                cached_answers = answer_cache.get_answers(cache_key)
                cache_hit = False
                chosen_index = None
                for cached in cached_answers:
                    if cached in choices:
                        chosen_index = choices.index(cached)
                        print(f"Cache hit: {cached}")
                        cache_hit = True
                        break

                if not cache_hit:
                    # No cache or cache not in options, ask AI again
                    choice_index = question_helper.multiple_choices(word, choices)
                    if choice_index is None:
                        raise Exception("AI failed to choose.")
                    chosen_index = choice_index
                    # Save new answer to database (do not overwrite existing ones)
                    answer_cache.add_answer(cache_key, choices[chosen_index])
                    session_cache_keys.add(cache_key)
                    print(f"AI chose: {choices[chosen_index]} (index {chosen_index}) and cached.")
                else:
                    # Never None here. Use assert to pass pylance check
                    assert chosen_index is not None
                    
                    print(f"Using cached answer: {choices[chosen_index]} (index {chosen_index})")

                # Click the choice
                option_height = 155
                option_spacing = 50
                
                # Never None here. Use assert to pass pylance check
                assert options_start_y is not None and chosen_index is not None

                option_y = options_start_y + chosen_index * (option_height + option_spacing) + option_height // 2
                center_x = size_x // 2

                # Record this question's info for next round judgment
                prev_word = word
                prev_choices = choices
                prev_chosen_index = chosen_index

                controller.tap(center_x, option_y)
                # Wait for next question to load
                sleep(3)

            else:
                # This is a connect word parts question
                if isinstance(word, tuple):
                    print(f"Question of \"{word[0]} ({word[1]})\": connect word parts.")
                    current_word = word[0]
                else:
                    print(f"Question of \"{word}\": connect word parts.")
                    current_word = word

                # Collect parts
                parts = []
                for res in results:
                    text = res.text.strip().lower()
                    if len(text) > 0 and len(text) < len(current_word) and re.match(r'^[a-zA-Z]+$', text):
                        parts.append(res)
                        print(f"  Collected part: {text}")
                if len(parts) < 2:
                    if isinstance(word, tuple):
                        # Try the second form
                        current_word = word[1]
                        parts = []
                        for res in results:
                            text = res.text.strip()
                            if len(text) > 0 and len(text) < len(current_word) and re.match(r'^[a-zA-Z]+$', text):
                                parts.append(res)
                                print(f"  Collected part: {text}")
                        if len(parts) < 2:
                            raise Exception(f"Found {len(parts)} parts, expected at least 2.")
                    else:
                        raise Exception(f"Found {len(parts)} parts, expected at least 2.")
                
                choice_indices = question_helper.connect_word_parts(parts, current_word)
                if choice_indices is None:
                    raise Exception("Failed to connect word parts.")
                
                print(f"Chosen parts: {[part_res.text for part_res in choice_indices]}")

                # Click the two parts
                for part_res in choice_indices:
                    center = part_res.center()
                    controller.tap(center[0], center[1])
                    sleep(0.1)
                
                # Wait for UI update
                sleep(2)
                # Click submit button
                # Only connecting question needs to click submit button
                if submit_button_pos is None:
                    print("Looking for submit button...")
                    controller.capture_screenshot(screenshot_path)
                    results = ocr_helper.find_bottom_right(screenshot_path, texts["submit"], (0,0,size_x,size_y))
                    if results is None:
                        raise Exception("Cannot find the submit button.")
                    submit_button_pos = results.center()
                    print("Found submit button at:", submit_button_pos)
                
                prev_choices = None
                prev_chosen_index = None
                prev_word = None

                print("Pressing submit button...")
                controller.tap(submit_button_pos[0], submit_button_pos[1])
                # Wait for next question to load
                sleep(2)

        except Exception as e:
            print(f"[Error] {e}\nPlease complete this question manually. After you finish and move to the next question, press Enter to continue.")
            input()
            print("Skipping processing this question. Moving to the next one...")

    print(f"All done, total time: {int(time() - start_time)}s.")
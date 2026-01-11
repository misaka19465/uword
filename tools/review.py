from time import sleep
from utils import OCRHelper
from controller import ADBController

if __name__ == "__main__":
    adb_controller = ADBController()
    ocr_helper = OCRHelper()
    learnt_pos = None
    next_pos = None
    #True for learnt, False for next
    flag = True

    if not adb_controller.check_connection():
        print("No device connected.")
    else:
        screenshot_path = "screenshot.png"
        while True:
            if flag:
                if learnt_pos is None:
                    adb_controller.swipe(540, 1800, 540, 1000, duration_ms=10)
                    sleep(0.2)
                    if adb_controller.capture_screenshot(screenshot_path):
                        ocr_results = ocr_helper.recognize(screenshot_path, (0,2000,1080,330))
                        for res in ocr_results:
                            if "已掌握" in res.text:
                                learnt_pos = res.center()
                                adb_controller.tap(learnt_pos[0], learnt_pos[1])
                                flag = False
                                sleep(1)
                                break
                        else:
                            exit(-1)
                else:
                    adb_controller.tap(learnt_pos[0], learnt_pos[1])
                    flag = False
            else:
                if next_pos is None:
                    adb_controller.swipe(540, 1800, 540, 1000, duration_ms=10)
                    sleep(0.2)
                    if adb_controller.capture_screenshot(screenshot_path):
                        ocr_results = ocr_helper.recognize(screenshot_path, (0,2000,1080,330))
                        for res in ocr_results:
                            if "下一个" in res.text:
                                next_pos = res.center()
                                adb_controller.tap(next_pos[0], next_pos[1])
                                flag = True
                                sleep(1)
                                break
                        else:
                            exit(-1)
                else:
                    adb_controller.tap(next_pos[0], next_pos[1])
                    flag = True
            sleep(0.3)
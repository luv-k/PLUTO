import base64
import tempfile
import os
import numpy as np
import cv2
import requests
import win32gui  # type: ignore
import win32ui  # type: ignore
import win32con  # type: ignore
import win32api  # type: ignore

VISION_MODEL = "llava-phi3"


class WindowCapture:
    def __init__(self, window_name=None):
        if window_name:
            self.hwnd = win32gui.FindWindow(None, window_name)
            if not self.hwnd:
                raise Exception(f"Window not found: {window_name}")
        else:
            self.hwnd = win32gui.GetDesktopWindow()

        window_rect = win32gui.GetWindowRect(self.hwnd)
        self.w = window_rect[2] - window_rect[0]
        self.h = window_rect[3] - window_rect[1]

        if window_name:
            border_pixels = 8
            titlebar_pixels = 30
            self.w = self.w - (border_pixels * 2)
            self.h = self.h - titlebar_pixels - border_pixels
            self.cropped_x = border_pixels
            self.cropped_y = titlebar_pixels
        else:
            self.cropped_x = 0
            self.cropped_y = 0

        self.offset_x = window_rect[0] + self.cropped_x
        self.offset_y = window_rect[1] + self.cropped_y

    def get_screenshot(self) -> np.ndarray:
        wDC = win32gui.GetWindowDC(self.hwnd)
        dcObj = win32ui.CreateDCFromHandle(wDC)
        cDC = dcObj.CreateCompatibleDC()
        dataBitMap = win32ui.CreateBitmap()
        dataBitMap.CreateCompatibleBitmap(dcObj, self.w, self.h)
        cDC.SelectObject(dataBitMap)
        cDC.BitBlt(
            (0, 0), (self.w, self.h),
            dcObj,
            (self.cropped_x, self.cropped_y),
            win32con.SRCCOPY
        )
        signedIntsArray = dataBitMap.GetBitmapBits(True)
        img = np.fromstring(signedIntsArray, dtype="uint8")
        img.shape = (self.h, self.w, 4)
        dcObj.DeleteDC()
        cDC.DeleteDC()
        win32gui.ReleaseDC(self.hwnd, wDC)
        win32gui.DeleteObject(dataBitMap.GetHandle())
        img = img[..., :3]
        return np.ascontiguousarray(img)

    def list_window_names(self):
        results = []
        def handler(hwnd, ctx):
            if win32gui.IsWindowVisible(hwnd):
                name = win32gui.GetWindowText(hwnd)
                if name:
                    results.append(name)
        win32gui.EnumWindows(handler, None)
        return results


def image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def ask_vision(prompt: str, image_path: str) -> str:
    b64 = image_to_base64(image_path)
    payload = {
        "model": VISION_MODEL,
        "prompt": prompt,
        "images": [b64],
        "stream": False
    }
    response = requests.post(
        "http://localhost:11434/api/generate",
        json=payload
    )
    return response.json().get("response", "I couldn't analyze the image.")


def save_frame_to_tmp(frame: np.ndarray) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as f:
        tmp_path = f.name
    cv2.imwrite(tmp_path, frame)
    return tmp_path


def analyze_screen(prompt: str = "Describe what you see on this screen in detail.") -> str:
    try:
        capture = WindowCapture()         # no name = full desktop
        frame = capture.get_screenshot()
        tmp_path = save_frame_to_tmp(frame)
        try:
            return ask_vision(prompt, tmp_path)
        finally:
            try:
                os.unlink(tmp_path)
            except:
                pass
    except Exception as e:
        return f"Screen capture failed: {e}"


def analyze_webcam(prompt: str = "Describe what you see in this image.") -> str:
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return "I couldn't access the webcam."
    ret, frame = cap.read()
    cap.release()
    if not ret:
        return "Webcam capture failed."
    tmp_path = save_frame_to_tmp(frame)
    try:
        return ask_vision(prompt, tmp_path)
    finally:
        try:
            os.unlink(tmp_path)
        except:
            pass


def analyze_window(window_name: str, prompt: str = "Describe what you see.") -> str:
    try:
        capture = WindowCapture(window_name)
        frame = capture.get_screenshot()
        tmp_path = save_frame_to_tmp(frame)
        try:
            return ask_vision(prompt, tmp_path)
        finally:
            try:
                os.unlink(tmp_path)
            except:
                pass
    except Exception as e:
        return f"Window capture failed: {e}"
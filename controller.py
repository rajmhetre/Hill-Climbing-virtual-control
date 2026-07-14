"""
controller.py
Translates gestures into keyboard events via pyautogui.
"""

import time
import pyautogui
import config

pyautogui.FAILSAFE = False


class ActionController:
    def __init__(self):
        self._held_keys = set()
        self._last_tap_time = {}

    def execute(self, gesture: str):
        target_key = None
        mode = None

        if gesture in config.KEY_MAP:
            mapping = config.KEY_MAP[gesture]
            target_key = mapping["key"]
            mode = mapping["mode"]

        for key in list(self._held_keys):
            if key != target_key or mode != "hold":
                pyautogui.keyUp(key)
                self._held_keys.discard(key)

        if target_key is None:
            return

        if mode == "hold":
            if target_key not in self._held_keys:
                pyautogui.keyDown(target_key)
                self._held_keys.add(target_key)

        elif mode == "tap":
            now = time.time()
            last = self._last_tap_time.get(target_key, 0)
            if now - last >= config.GESTURE_COOLDOWN:
                pyautogui.press(target_key)
                self._last_tap_time[target_key] = now

    def release_all(self):
        for key in list(self._held_keys):
            pyautogui.keyUp(key)
        self._held_keys.clear()

    def active_keys(self):
        return self._held_keys
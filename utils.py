"""
utils.py
FPS counter and HUD drawing helpers.
"""

import time
import cv2


class FPSCounter:
    def __init__(self):
        self._prev_time = time.time()
        self._fps = 0.0

    def update(self) -> float:
        now = time.time()
        delta = now - self._prev_time
        self._prev_time = now
        if delta > 0:
            instant_fps = 1.0 / delta
            self._fps = (self._fps * 0.9) + (instant_fps * 0.1)
        return self._fps


def draw_hud(frame, fps=None, gesture=None, active_keys=None):
    y = 30
    if fps is not None:
        cv2.putText(frame, f"FPS: {int(fps)}", (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        y += 30
    if gesture is not None:
        cv2.putText(frame, f"Gesture: {gesture}", (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        y += 30
    if active_keys:
        keys_text = "Keys: " + ", ".join(sorted(active_keys))
        cv2.putText(frame, keys_text, (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)
    return frame


def draw_legend(frame, gesture_guide, active_gesture=None):
    """
    Draws a small always-visible reference legend in the top-right corner
    showing all available gestures and their mapped actions.
    gesture_guide: dict like {"Open Palm": "Accelerate", "Fist": "Brake"}
    active_gesture: optional display-name of the currently active gesture,
                     highlighted in green when matched.
    """
    h, w = frame.shape[:2]
    x = w - 260
    y = 30

    cv2.putText(frame, "Gestures:", (x, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    y += 25

    for gesture_name, action in gesture_guide.items():
        text = f"{gesture_name} -> {action}"
        is_active = active_gesture is not None and gesture_name == active_gesture
        color = (0, 255, 0) if is_active else (200, 200, 0)
        cv2.putText(frame, text, (x, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        y += 22

    return frame


def draw_zones(frame, left_ratio, right_ratio):
    """Optional debug helper: draws vertical zone guide lines. Not used by
    the current gas/brake-only gesture scheme, kept for future extension
    (e.g. adding steering zones back in)."""
    h, w = frame.shape[:2]
    left_x = int(w * left_ratio)
    right_x = int(w * right_ratio)
    cv2.line(frame, (left_x, 0), (left_x, h), (100, 100, 100), 1)
    cv2.line(frame, (right_x, 0), (right_x, h), (100, 100, 100), 1)
    return frame

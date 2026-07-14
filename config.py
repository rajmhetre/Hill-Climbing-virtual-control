"""
config.py
Central configuration for the Virtual Game Controller.
"""

CAMERA_INDEX = 0
FRAME_WIDTH = 960
FRAME_HEIGHT = 540
FLIP_FRAME = True

MAX_NUM_HANDS = 1
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.6

#LEFT_ZONE_RATIO = 0.35
#RIGHT_ZONE_RATIO = 0.65

KEY_MAP = {
    "accelerate": {"key": "right", "mode": "hold"},   # gas
    "brake":      {"key": "left",  "mode": "hold"},   # brake
    "restart":    {"key": "enter", "mode": "tap"},   # or check game's actual restart key
}

GESTURE_COOLDOWN = 0.35
SMOOTHING_WINDOW = 5

SHOW_FPS = True
SHOW_LANDMARKS = True
SHOW_GESTURE_LABEL = True
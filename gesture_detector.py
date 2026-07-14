"""
gesture_detector.py
Hand landmark detection + gesture classification using MediaPipe.
Simplified for Hill Climb Racing 3D (accelerate/brake only, no steering).
"""

from collections import deque, Counter
import cv2
import mediapipe as mp
import config


class GestureDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=config.MAX_NUM_HANDS,
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        )
        self._tip_ids = [4, 8, 12, 16, 20]
        self._history = deque(maxlen=config.SMOOTHING_WINDOW)
        # Tracks which hand ("Left"/"Right", as reported by MediaPipe on the
        # ALREADY-FLIPPED frame) was last detected, so thumb direction can
        # be computed correctly regardless of which hand the player shows.
        self._last_handedness = "Right"

    def process(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        landmark_list = None
        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            h, w = frame.shape[:2]
            landmark_list = [(int(lm.x * w), int(lm.y * h)) for lm in hand.landmark]

            if results.multi_handedness:
                self._last_handedness = results.multi_handedness[0].classification[0].label

            if config.SHOW_LANDMARKS:
                self.mp_draw.draw_landmarks(
                    frame, hand, self.mp_hands.HAND_CONNECTIONS
                )
        return landmark_list

    def _count_fingers(self, lm_list):
        if not lm_list:
            return 0

        # Thumb: direction of "extended" flips depending on which hand is
        # shown (a Right hand's thumb extends to screen-left, a Left hand's
        # thumb extends to screen-right). Using handedness here avoids the
        # bug where thumb detection only worked for one specific hand.
        if self._last_handedness == "Right":
            thumb_extended = lm_list[4][0] < lm_list[3][0]
        else:
            thumb_extended = lm_list[4][0] > lm_list[3][0]

        fingers = [1 if thumb_extended else 0]
        for tip_id in [8, 12, 16, 20]:
            fingers.append(1 if lm_list[tip_id][1] < lm_list[tip_id - 2][1] else 0)
        return sum(fingers)

    def classify(self, lm_list, frame_width):
        """
        Simplified for Hill Climb Racing 3D (gas/brake only, no steering).
        Returns one of: accelerate, brake, restart, none
        """
        if lm_list is None:
            raw_gesture = "none"
        else:
            finger_count = self._count_fingers(lm_list)

            if finger_count >= 4:
                raw_gesture = "accelerate"   # open palm
            elif finger_count == 0:
                raw_gesture = "brake"        # closed fist
            elif finger_count == 2:
                raw_gesture = "restart"      # peace sign / 2 fingers
            else:
                raw_gesture = "none"         # 1 or 3 fingers = no action

        self._history.append(raw_gesture)
        stable_gesture = Counter(self._history).most_common(1)[0][0]
        return stable_gesture

    def close(self):
        self.hands.close()

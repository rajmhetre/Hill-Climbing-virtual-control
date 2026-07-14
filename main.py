"""
main.py
Entry point. Run: python main.py  |  Press 'q' to quit.
"""

import sys
import cv2

import config
from gesture_detector import GestureDetector
from controller import ActionController
from utils import FPSCounter, draw_hud, draw_legend

GESTURE_GUIDE = {
    "Open Palm": "Accelerate",
    "Fist": "Brake",
    "2 Fingers": "Restart",
}

GESTURE_DISPLAY_NAMES = {
    "accelerate": "Open Palm",
    "brake": "Fist",
    "restart": "2 Fingers",
}


def open_camera():
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"[ERROR] Could not open camera index {config.CAMERA_INDEX}.")
        sys.exit(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    return cap


def main():
    cap = open_camera()
    detector = GestureDetector()
    action_controller = ActionController()
    fps_counter = FPSCounter()

    print("[INFO] Virtual Game Controller running. Press 'q' to quit.")

    try:
        while True:
            success, frame = cap.read()
            if not success or frame is None:
                print("[WARNING] Failed to read frame from camera. Retrying...")
                continue

            if config.FLIP_FRAME:
                frame = cv2.flip(frame, 1)

            lm_list = detector.process(frame)
            gesture = detector.classify(lm_list, frame.shape[1])
            action_controller.execute(gesture)

            fps = fps_counter.update() if config.SHOW_FPS else None
            frame = draw_hud(
                frame, fps=fps,
                gesture=gesture if config.SHOW_GESTURE_LABEL else None,
                active_keys=action_controller.active_keys(),
            )
            frame = draw_legend(
                frame, GESTURE_GUIDE,
                active_gesture=GESTURE_DISPLAY_NAMES.get(gesture)
            )

            cv2.imshow("Virtual Game Controller", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user.")
    except Exception as e:
        import traceback
        print(f"\n[ERROR] Crashed with: {e}")
        traceback.print_exc()

    finally:
        action_controller.release_all()
        detector.close()
        cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Clean shutdown complete.")


if __name__ == "__main__":
    main()

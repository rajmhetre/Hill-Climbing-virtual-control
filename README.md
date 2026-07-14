# Virtual Game Controller — Hill Climb Racing 3D Edition

A Python + OpenCV + MediaPipe application that lets you play **Hill Climb
Racing 3D** using only your hand in front of a webcam — no keyboard, mouse,
or physical controller needed. This build is intentionally simplified to
**gas/brake/restart only** (no steering), matching Hill Climb Racing 3D's
actual control scheme.

## How it works

| Your hand does this... | Game receives... |
|---|---|
| Open palm (all 5 fingers extended) | `RIGHT ARROW` held (accelerate/gas) |
| Closed fist (0 fingers extended) | `LEFT ARROW` held (brake) |
| Peace sign (2 fingers: index + middle) | `ENTER` tapped (restart) |
| 1 or 3 fingers extended | No action (ignored — avoids accidental triggers mid-transition) |
| No hand detected | All keys released |

Gestures are smoothed over a rolling window of frames (`SMOOTHING_WINDOW`
in `config.py`) so a brief flicker between shapes while your hand is
moving doesn't cause false triggers.

## Features

- Real-time webcam capture with mirrored (flipped) display for natural control
- Hand landmark detection via MediaPipe Hands (21 landmarks)
- **Handedness-aware thumb detection** — correctly detects an open palm /
  fist for either your left or right hand (thumb "extended" direction is
  mirrored depending on which hand MediaPipe reports, not hardcoded to one
  hand)
- Gesture smoothing via a majority-vote rolling window to reduce jitter
- Held vs. tapped key actions: accelerate/brake are held down continuously,
  restart is a single debounced tap (`GESTURE_COOLDOWN` prevents accidental
  rapid-fire restarts)
- On-screen HUD: live FPS, current gesture, currently-held keys
- Always-visible gesture legend in the corner of the window, with the
  active gesture highlighted in green
- Clean shutdown on quit/Ctrl+C/crash — no keys are ever left stuck held down

## Project structure

```
hcr3d-controller/
│
├── main.py               # Entry point — camera loop, ties every module together
├── config.py              # All tunable settings (camera, keys, thresholds, cooldowns)
├── gesture_detector.py    # MediaPipe hand detection + gesture classification
├── controller.py          # Translates gestures into simulated key presses (pyautogui)
├── utils.py               # FPS counter + on-screen HUD/legend drawing helpers
├── requirements.txt       # Exact pinned dependencies
└── README.md              # This file
```

**Why this structure:** each file has one job — detection, decision-making,
input automation, and display are fully separated, so you can swap any one
piece (e.g. remap keys, add steering back in, or change the HUD) without
touching the others.

## Technologies used

- **Python 3.9+**
- **OpenCV** (`opencv-python`) — webcam capture, frame processing, HUD rendering
- **MediaPipe** — real-time hand landmark detection and handedness classification
- **PyAutoGUI** — simulated keyboard automation
- **NumPy** — array handling (MediaPipe/OpenCV dependency)

## Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/<your-username>/hcr3d-controller.git
   cd hcr3d-controller
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   > **Note:** `mediapipe` is pinned to `0.10.14`. If you hit an
   > `AttributeError` related to `mediapipe.solutions`, reinstall clean:
   > `pip install mediapipe==0.10.14 --no-cache-dir`

4. **Run it**
   ```bash
   python main.py
   ```

5. Open Hill Climb Racing 3D so its window is focused and receiving
   keyboard input, then control it with your hand in front of the webcam.
   Press **`q`** in the OpenCV window to quit safely (releases all keys).

## Configuration

All behavior tuning lives in `config.py`:

- `CAMERA_INDEX` — change if you use an external/phone camera
- `KEY_MAP` — remap `accelerate` / `brake` / `restart` to any key, and
  switch each between `"hold"` (held down continuously) or `"tap"`
  (single press with cooldown)
- `GESTURE_COOLDOWN` — minimum seconds between repeated taps of the same key
- `SMOOTHING_WINDOW` — number of frames used for majority-vote gesture
  smoothing (higher = more stable but slightly more latency)
- `MIN_DETECTION_CONFIDENCE` / `MIN_TRACKING_CONFIDENCE` — MediaPipe
  detection sensitivity

## Troubleshooting

| Issue | Fix |
|---|---|
| `[ERROR] Could not open camera index 0` | Check `CAMERA_INDEX` in `config.py`, close other apps using the camera |
| Keys not reaching the game | Click the game window to focus it before gesturing |
| `mediapipe` AttributeError on import | `pip install mediapipe==0.10.14 --no-cache-dir` |
| Gestures feel jumpy / misfire | Increase `SMOOTHING_WINDOW` in `config.py` |
| Restart triggers too often/rarely | Adjust `GESTURE_COOLDOWN` in `config.py` |
| Open palm/fist detection flips depending on which hand you use | Already handled — detection uses MediaPipe's handedness label, not a fixed hand assumption |

## Known limitations

- Single-hand only (`MAX_NUM_HANDS = 1`) — by design, since this scheme
  only needs one hand's shape at a time
- No steering — Hill Climb Racing 3D doesn't require left/right steering,
  only gas and brake, so this is intentional rather than a missing feature
- Keyboard-only automation — this won't work with games that require mouse
  input or analog (partial-press) controls

## License

For personal/educational use as part of an internship/academic project.

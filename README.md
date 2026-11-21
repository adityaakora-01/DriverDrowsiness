# Vigil • Driver Drowsiness Detection System

Vigil is a local webcam application for a stationary college engineering demonstration. It tracks the driver's face, reads both eyes and the mouth, measures closure duration and generates visual and audio warnings. The package contains the trained models, the original dataset, a processed copy, a Colab-ready training notebook, a controlled test video and the full application source.

## Run on Windows

1. Extract the complete ZIP to a folder. Install **64-bit Python 3.12** if needed.
2. Double-click **Start-Vigil.cmd** inside the folder. It creates a virtual environment, installs the requirements and opens the dashboard. The first install needs internet access. Leave the terminal open during the demonstration.
3. Select **Start detection**, allow the browser to use your camera and face it in good light. Select **Stop session** when finished. The **Analytics** tab shows the session and can export its measurements.

To use VS Code, choose **File → Open Folder** and select the extracted `DriverDrowsiness` directory. These commands also work from a Windows PowerShell terminal in that folder.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py --open
```

## Run on macOS or Linux

Use a 64-bit Python 3.12 installation with MediaPipe wheel support.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py --open
```

The local URL is **http://127.0.0.1:8000**. Open it in a current desktop Chrome or Edge browser. Use `python run.py --port 8001` if port 8000 is occupied. Press **Ctrl+C** in the terminal to stop the service. Once installed, training and runtime use the bundled files offline. Linux distributions may require the native runtime libraries for OpenCV and PortAudio if those libraries are missing. The Windows launcher was inspected but could only be exercised from the equivalent Python entry point on Linux here.

## Use the monitor

- **Start webcam** requests video permission for this site. Raw frames travel to the local Python process over a same-origin WebSocket. The server discards each frame after inference. Only the camera session uses the actual device.
- **Open video** analyses a browser-supported local clip. **Run test replay** uses the two held-out photographs and a dark interval in `reports/heldout-replay.mp4`. Both modes step through source time at 100 ms intervals and wait for inference between steps. The replay demonstrates the pipeline with constructed timing. The live webcam path continuously processes fresh camera frames.
- **Green** means cues are in the alert range. **Yellow** flags sustained closure, possible yawning, frequent blinking or elevated rolling closure. **Red** flags prolonged closure or a high rolling closure fraction. **Grey** indicates insufficient or missing evidence. Eyeglasses, low light, motion or a side view can cause missing or unreliable readings.
- **Thresholds** controls the warning duration (default 0.65 s), high-risk duration (1.50 s), possible-yawn duration (1.00 s), frequent-blink threshold (28/min) and minimum time between audible high-risk alerts (8 s). Warnings are edge-triggered. A sustained high-risk episode gets one logged high-risk entry; recovery allows a new episode. The score from 0 to 100 is a heuristic severity index.
- Short blinks require a preceding open state, at least two bilateral closed observations, and reopening within 0.06–0.50 s. A gap over 0.55 s resets the run. The 60 s rolling closed fraction requires at least 15 s of reliable observations. Blink rate requires 30 s. Missing or discordant eyes are excluded from those denominators.
- **Sound on** enables browser-generated audio after the user starts the session. **Save frame** exports the actual analysed JPEG with its landmarks, source, eye states and model measurements. This also lets the team capture physical-webcam screenshots during a stationary lab check.
- **Analytics** stores the eight latest sessions in this browser, including elapsed/tracked time, blinks, high-risk events, possible yawns, closure statistics and risk over time. Up to 2,000 recent event details per session and an adaptively sampled chart are retained. JSON export includes timing and whether an audio waveform reached the browser audio graph. Team/contact fields can be edited on the Project page. Browser data stays on that device.
- If access is denied, use the address-bar camera permission and try again. Close other applications holding the device. Opening the raw HTML file will not start the Python service. The supported local entry point is the server URL above. A camera on a different device needs HTTPS and additional deployment setup. [Browser camera requirements](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

## Project map

| Location | Purpose |
| --- | --- |
| `server.py`, `run.py`, `requirements.txt` | Python backend, service startup and runtime dependencies |
| `web/` | Responsive overview, live monitor, analytics, project and team interface |
| `vision/features.py`, `vision/landmarks.py`, `vision/pipeline.py` | Shared preprocessing, face localization, both eye chips and mouth inference |
| `vision/temporal.py` | Timestamped decision state, blink/yawn events, rolling windows and alarm cooldown |
| `models/` | Reusable eye SVM, mouth logistic classifier and frozen MediaPipe landmark model |
| `data/` | Original archive, processed arrays, split manifest and dataset audit |
| `training/` | Reproducible scripts, training requirements and `Train_Vigil.ipynb` |
| `tests/` | Timing regressions, integrity checks, service replay and optional virtual-device harness |
| `reports/` | Model metrics, per-image predictions, frame checks, screenshots, test video and testing report |
| `licenses/` | External component provenance and notices |

## Model design and integration

The pretrained MediaPipe Face Landmarker supplies face geometry. The project-trained eye classifier uses aligned grayscale eye chips, histogram-of-oriented-gradients features, coarse brightness patterns and an RBF support vector machine. A flip-averaged, validation-selected margin and EAR from each eye determine open, closed or unknown. The second model applies logistic regression to six normalized mouth measurements. A time gate converts high mouth scores into possible-yawn events. The source has crop-level and scene-level labels without bounding boxes, so no object-detection labels were invented.

The backend emits an observation and a monotonic source timestamp for each analysed frame. `Monitor.step(t, observation)` owns temporal state per connection. A future ESP32 adapter can map IMU or ECG samples into the same session clock and feed a separately trained and validated fusion layer. Sensor measurements, fusion weights and a physiological diagnosis are outside this release.

## Reproduce training and tests

The distributed weights load at startup. Retrain in a separate folder when comparing models. The commands below assume an activated project virtual environment and the project root as working directory.

```bash
python -m pip install -r training/requirements.txt
python -m training.prepare --archive data/dataset.zip --out training-run/processed
python -m training.fit --data training-run/processed --models training-run/models --reports training-run/reports
python -m unittest tests.test_core -v
python -m tests.check_service
python -m tests.check_frames
```

Alternatively open `training/Train_Vigil.ipynb` locally or upload it to [Google Colab](https://colab.research.google.com/). On Colab its first cell asks for the complete project ZIP. It rebuilds the audit and split, fits both models, displays the confusion matrices and exports the trained weights and results. The notebook uses CPU-compatible algorithms. The delivered weights were trained locally.

The browser input fixture in `tests/browser-inputs.html` can also be copied temporarily into `web/` while developing. Open its localhost URL and select **Run input checks**. It uses an isolated virtual stream, checks file input handling and verifies the 390 px layout.

For a separate virtual-camera browser regression on a workstation, install Playwright with `python -m pip install playwright`, install Chromium with `python -m playwright install chromium` and install FFmpeg. Then run `python -m tests.browser_check`. The camera flags exist only in that isolated test. Actual model performance and the hardware checks still outstanding are detailed in `reports/TESTING.md`. Dataset origin, composition and split are documented in `data/DATASET.md`.

## Stationary demonstration

Start in good light, sit squarely in frame and confirm that both eyes are tracked. Try an ordinary blink, then a deliberate closure long enough to cross the chosen threshold. Reopen both eyes, step out of view and inspect the event timeline. Repeat with eyeglasses and side lighting. Use Save frame and Export JSON to retain evidence for the specific camera and speakers used at the demonstration.

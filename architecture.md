# EyeVoice Buddy - System Architecture

## Overview
EyeVoice Buddy is a desktop application designed to bridge the gap between user intent and computer interaction for people with disabilities. It integrates eye-tracking based mouse control with an offline voice assistant.

## Components

### 1. Vision Engine (`src/vision`)
- **EyeTracker**: Uses MediaPipe Face Mesh (Iris) to detect gaze.
- **KalmanFilter**: Smoothens cursor movement to prevent jitter.
- **GestureDetector**: Uses Eye Aspect Ratio (EAR) to detect clicks.

### 2. Voice Module (`src/voice`)
- **STTEngine**: Uses Vosk (offline) for wake-word and command recognition.
- **TTSEngine**: Uses pyttsx3 for feedback, operating via a queue-based worker thread for stability.
- **CommandProcessor**: Orchestrates actions based on keywords or LLM processing.

### 3. Automation Layer (`src/automation`)
- **MouseController**: Wraps `pyautogui` for screen-independent mouse actions.
- **SystemControl**: Handles volume, brightness, and window management.

### 4. Core Infrastructure (`src/core`)
- **EventBus**: Enables decoupled communication between modules.
- **ConfigManager**: Persists JSON settings.
- **Logger**: Standardized logging for debugging.

### 5. UI Layer (`src/ui`)
- **MainWindow**: Camera feed visualization and status.
- **SettingsDialog**: Calibration and sensitivity adjustment.
- **TrayIcon**: Background survival and quick controls.

## Data Flow
1. Camera Frame -> EyeTracker -> (Iris Coordinates) -> EventBus.
2. EventBus -> MouseController -> OS Movement.
3. Audio Input -> STTEngine -> (Text) -> EventBus.
4. EventBus -> CommandProcessor -> OS Action + TTS Feedback.

## Security & Privacy
- Offline-first: Data stays on the device.
- Local Models: No telemetry by default.

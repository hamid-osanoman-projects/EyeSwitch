# EyeSwitch

Switch between apps with your eyes, using an ordinary webcam.

**Status: early development.** Expect rough edges.

## Gestures

| Gesture | Action |
|---|---|
| Blink 3 times quickly | Switch to the last app |
| Look left and hold | Previous window |
| Look right and hold | Next window |
| Look up-left and hold 1 second | Open a chosen "panic" app |

Window switching behaves differently on Windows, macOS and Linux.

## Easy install (Windows)

1. Click **Code > Download ZIP** on GitHub and extract it.
2. Double-click `1-setup.bat`. If Python 3.12 or 3.11 is missing, it installs 3.12 with winget. Internet is needed.
3. Double-click `2-calibrate.bat` and follow the text in the camera window. Press SPACE for each step.
4. Save your work, then double-click `3-run.bat`. To stop, close the black window.

Windows may warn you about downloaded `.bat` files. You can open them in Notepad first to see what they do.

## Manual install (macOS and Linux are not yet tested)

```bash
git clone https://github.com/hamid-osanoman-projects/EyeSwitch.git
cd EyeSwitch
python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python main.py --calibrate
python main.py
```

The face model is downloaded on first run. Settings are in `config.json`.
If windows switch too easily, lower `gaze_left_threshold`, raise `gaze_right_threshold`, or increase `gaze_hold_duration`.
Tray mode (`--tray`) is not built yet.

## Privacy

Video is processed on your computer. The app does not save or upload it.

## Contributing

Bug reports and pull requests are welcome. Run the tests with:

```bash
python -m unittest discover -s tests -t .
```

## License

MIT

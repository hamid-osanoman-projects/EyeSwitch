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

## Install

```bash
git clone https://github.com/hamid-osanoman-projects/EyeSwitch.git
cd EyeSwitch
python -m venv venv
# Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

The face model is downloaded automatically on first run.

## Use

```bash
python main.py --calibrate   # once, to fit your eyes and lighting
python main.py               # press q in the video window to quit
```

Settings are in `config.json`. Tray mode (`--tray`) is not built yet.

## Privacy

Video is processed on your computer. The app does not save or upload it.

## Contributing

Bug reports and pull requests are welcome. Run the tests with:

```bash
python -m unittest discover -s tests -t .
```

## License

MIT

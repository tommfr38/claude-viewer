# Build and setup

Back to [[Claude Viewer]]

## Run the helper

In the project folder (see "The computers" below):

```
python3 helper.py
```

On Windows: `py helper.py`. It asks whether to use USB or Bluetooth. On macOS, use the Terminal app for Bluetooth, see [[How it works]].

- `r` updates now, `q` quits.
- `--once` sends one update and stops.
- `--plain` prints simple lines for logs.
- `--wireless` uses Bluetooth without asking.
- `--pair` pairs the Flipper again. Only on Linux and Windows.
- It does not start by itself after a restart.

For USB, close qFlipper and Flipper Lab first. Only one program can use the USB port.

## Build the app

- `ufbt` in the project folder builds the app to `dist/claude_viewer.fap`. Git ignores `dist/`.
- `ufbt launch` also installs it on the Flipper over USB and starts it. Close Claude Viewer on the Flipper first: otherwise the new file is installed, but the old app keeps running.

To install `ufbt`: `pipx install ufbt` or `uv tool install ufbt`.

## Run the tests

```
python3 tests/test_helper.py
cc -fsanitize=address,undefined tests/test_usage.c usage.c -o /tmp/t && /tmp/t
```

Both print `ok` when they pass. `python3 -m unittest` finds no tests here, so run the file directly.

## The computers

Run `git pull` before working on one of them. The others may have pushed changes.

Mac (macOS 27.3.1):

- Project folder: `~/Desktop/Code_Projects/flipperapps/ClaudeViewer`
- `ufbt` 0.2.6, installed with `pipx`, with the 1.5.1 SDK. The app 1.2 in the release was built here.
- qFlipper is installed

Arch Linux (KDE):

- Project folder on 2026-12-25: `~/Desktop/Stuff/claude-viewer`
- `ufbt` was not installed on 2026-12-25. The build that day used a temporary copy.
- qFlipper 1.3.3, installed from the `extra` repo with `pacman`
- The user is already in the `uucp` group, which gives access to the USB port on Arch. Many other systems use `dialout`.

Windows 11: Python 3.14, Claude Code and qFlipper 1.3.3. See [[Testing]].

## The Flipper

- Name: Esmer
- Firmware: official 1.5.1, API 88.2
- The app was built with the 1.5.1 SDK. A firmware update may make a new build necessary.

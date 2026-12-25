# Testing

Back to [[Claude Viewer]]

## macOS

The v1.0 release notes list it as tested. There are no detailed results here.

## Linux (Arch), 2026-12-25

Confirmed:

- [x] Helper tests pass
- [x] `usage.c` tests pass (run without the sanitizer flags)
- [x] The app builds without warnings
- [x] It installs and starts on the Flipper
- [x] `helper.py --once --plain` sends an update

Checked by hand, reported as working:

- [x] The numbers and countdowns match the helper
- [x] Holding **Up** for 3 seconds updates
- [x] **OK** and **Back** work
- [x] After unplugging, the countdowns go on
- [x] More than 11 minutes after the last update, the corner shows the age of the numbers
- [x] Plugging in again sends an update at once
- [x] Both buzzes can be felt, see [[Buzzes]]

## Windows

Prepare:

- [ ] Quit the helper on Linux with `q`
- [ ] Install Python 3.9 or newer
- [ ] Install Claude Code and run `claude auth login`
- [ ] Copy `helper.py` over. While the repo is private, the download needs a browser signed in to GitHub
- [ ] Close qFlipper and Flipper Lab
- [ ] Plug in the Flipper. The app is already on its SD card

Test:

- [ ] `py helper.py` starts and offers to install pyserial
- [ ] The Flipper is found
- [ ] The live screen looks right, with colours and bars
- [ ] `r` updates and `q` quits
- [ ] Holding **Up** on the Flipper updates
- [ ] Unplugging and plugging in again works without a restart
- [ ] With qFlipper open, the helper says that another program is using the Flipper

## Problems found

| Date | System | What happened | Exact message | Fixed |
|---|---|---|---|---|
| | | | | |

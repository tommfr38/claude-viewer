# Release

Back to [[Claude Viewer]]

## v1.0

- Published on 2026-12-25 from commit `d737825`
- Contains `helper.py`, which was identical to the one in the repo when checked that day
- The app itself (`.fap`) is not attached to the release

The notes say that it is tested on macOS and Linux, but not on Windows.

## v1.0.1

Published on 2026-12-25, while the repo was private.

Only the helper changed, so the app stays at 1.0. Flipper's app catalog only takes versions in the form `major.minor`, so 1.0.1 would not work for the app anyway. If the app changes, its next version is 1.1.

- [x] Update `VERSION` in `helper.py`
- [x] Update the version in the README example
- [x] Add the changes to `changelog.md`
- [x] Write `GUIDE.md`, the install guide for users
- [x] Commit and push
- [x] Publish release `v1.0.1` as the latest release
- [x] Attach `helper.py` and `claude_viewer.fap`. Keep these names, because the README and `GUIDE.md` link to them

The app is not in Flipper's app catalog, so the `.fap` in the release is the only easy way to get it. Build a new one when a firmware update needs it.

The release notes start with:

> Tested on macOS, Linux (Arch) and Windows
>
> - Says at once when your Claude login has expired
> - Names the right Python when pyserial has to be installed by hand
>
> The app on the Flipper has not changed.

## v1.0.2

Published on 2026-12-25, while the repo was private. Only the helper changed. `claude_viewer.fap` is the same file as in v1.0.1.

- When the app is not on the Flipper, the helper now points to `GUIDE.md`. Before, it named Flipper Lab, where the app is not available.

## v1.0.3

Published on 2026-12-25, while the repo was private. Only the helper changed. `claude_viewer.fap` is the same file as in v1.0.1.

- When Claude Code's answer has changed, the message now links to the newest release.
- The helper does not check for updates by itself, so that the README's promise "Nothing goes anywhere else" stays true.

## Going public

The repo is public since 2026-12-25. The README and the app send people to the GitHub page.

- [x] Finish [[Testing]]
- [x] Release v1.0.3
- [ ] Follow the qFlipper steps in `GUIDE.md` once, to check them
- [x] Decide whether this vault should be public: yes, it is in the repo
- [x] Make the repo public
- [x] Check the download links while signed out: both files download and match the tested ones

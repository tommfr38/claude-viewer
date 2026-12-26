# Claude Viewer

A Flipper Zero app that shows Claude plan limits, reset countdowns and the credits spent this month. A helper on the computer gets the numbers from Claude Code and sends them over USB or Bluetooth.

## Notes

- [[How it works]]: the app, the helper and the file between them
- [[Buzzes]]: when the Flipper vibrates, and how it was tested
- [[Build and setup]]: commands, tools and the computers used
- [[Testing]]: results on each system, what is not checked yet, and problems found
- [[Release]]: every version, the app catalog, and the steps for a new release

## Status on 2026-12-26

| Item | Status |
|---|---|
| Stable version | 1.2: app 1.2, helper 1.2 |
| macOS | USB and Bluetooth work |
| Linux | USB and Bluetooth work |
| Windows | USB and Bluetooth work |
| Repo | Public since 2026-12-25 |
| Website | Live, describes 1.2 |
| Flipper's app catalog | Not in it yet. Pull request 1525 is open, but still for app 1.1 |

## Open

- [ ] Decide whether to update the app catalog pull request to 1.2, see [[Release]]
- [ ] Wait for the review of that pull request
- [ ] A few small checks, see "Not checked yet" in [[Testing]]

## Done

- [x] Decide whether the buzzes are strong enough: yes
- [x] Confirm the hands-on checks on Linux
- [x] Test on Windows
- [x] Release 1.0.3, see [[Release]]
- [x] Make the repo public
- [x] Release 1.1 with never dim
- [x] Publish 1.2 as a pre-release
- [x] Check the about page on the Flipper
- [x] Test Bluetooth on Linux
- [x] Test Bluetooth on Windows, see [[Testing]]
- [x] Release the helper with the Windows fixes
- [x] Make 1.2 the stable release
- [x] Follow the qFlipper steps in `GUIDE.md` once, to check them

## Links

- Repo: https://github.com/tommfr38/claude-viewer
- Website: https://tommfr38.com/claude-viewer/
- Stable release: https://github.com/tommfr38/claude-viewer/releases/latest
- App catalog pull request: https://github.com/flipperdevices/flipper-application-catalog/pull/1525

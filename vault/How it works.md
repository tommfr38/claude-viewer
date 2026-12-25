# How it works

Back to [[Claude Viewer]]

The Flipper has no internet, so the work is split in two:

1. `helper.py` runs on the computer and asks Claude Code for `/usage`. This costs no tokens.
2. It writes the numbers to a file on the Flipper's SD card over USB.
3. The app reads that file and draws the screen.

## Files in the repo

| File | Job |
|---|---|
| `claude_viewer.c` | The app: screen, buttons, buzzes |
| `usage.c`, `usage.h` | Read the numbers file and format times |
| `helper.py` | The computer side |
| `application.fam` | App name, version and category |
| `tests/` | Tests for the helper and for `usage.c` |
| `docs/description.md` | Longer description of the app |

## Files on the Flipper

| Path | Job |
|---|---|
| `/ext/apps/Tools/claude_viewer.fap` | The app |
| `/ext/apps_data/claude_viewer/usage.txt` | The latest numbers |
| `/ext/apps_data/claude_viewer/refresh` | Exists while the app is asking for an update |

## The numbers file

Example with made-up values:

```
plan max
updated 1798226400
spent 7.00 EUR
limit 5-hour 37 1798234200
limit Week 9 1798804800
end
```

- A `limit` line holds the name, the percentage and the reset time. A reset time of 0 means not started.
- Up to three limits fit on the screen.
- Times are converted to the Flipper's clock, because that clock has no time zone.
- The helper writes a new file and then swaps it in, so the app never reads half a file.

## Timing

| What | When |
|---|---|
| Helper gets new numbers | Every 5 minutes, or 1 minute after a Claude Code problem |
| Helper looks for an update request | Every 3 seconds |
| App reads the file | Every 3 seconds, or every second while updating |
| App gives up on an update | After 20 seconds, with "No answer." |
| App shows how old the numbers are | From 11 minutes, which is two missed updates |

Plugging the Flipper in also triggers a send.

## Buttons

- **Up**, held for 3 seconds: update now
- **OK**: show or close the page about getting the helper
- **Back**: close that page, or the app

## Differences between systems

- macOS and Linux use the USB port without extra packages.
- Windows needs `pyserial`, which the helper offers to install. Its USB and keyboard code is separate, so it needs its own test. See [[Testing]].

## Known limits

- Claude Code calls the data experimental. A change there may need a new helper.
- The remaining credit balance is not reported, so it is not shown.
- On a Pro plan, weekly limits for single models are left out.
- The free plan does not work.

## Privacy

The helper never sees the Claude login. Only the plan name, percentages, times and credits spent go to the Flipper.

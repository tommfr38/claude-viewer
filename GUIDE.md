# Install Claude Viewer on your Flipper Zero

No programming needed. You put one file on the Flipper and start one file on your computer.

## What you need

- A Flipper Zero with an SD card, and a USB **data** cable (many cables only charge)
- A computer with Windows, macOS or Linux
- A paid Claude plan: Pro or higher. The free plan does not work.

## 1. Download the two files

- [claude_viewer.fap](https://github.com/tommfr38/claude-viewer/releases/latest/download/claude_viewer.fap): the app for the Flipper
- [helper.py](https://github.com/tommfr38/claude-viewer/releases/latest/download/helper.py): the helper for your computer

This guide assumes that both are in your **Downloads** folder.

## 2. Put the app on the Flipper

1. Install [qFlipper](https://flipperzero.one/update), the official Flipper program, and open it.
2. Connect the Flipper with the USB cable and unlock it.
3. If qFlipper offers a firmware update, install it. The app is made for the official firmware, version 1.5.1.
4. In qFlipper, open the **file manager** (the folder icon).
5. Open **SD Card**, then **apps**, then **Tools**. If a folder is missing, create it with exactly that name.
6. Drag `claude_viewer.fap` into the **Tools** folder.
7. **Close qFlipper.** Only one program can use the USB port, and the helper needs it next.

## 3. Prepare your computer

You only do this once.

1. Install Python 3.9 or newer from [python.org](https://www.python.org/downloads/). Most Linux systems already have it.
2. Install [Claude Code](https://claude.com/claude-code).
3. Open a terminal. On Windows, open the Start menu and type **PowerShell**. On macOS, open **Terminal**.
4. Sign in with the account that has your paid plan:

   ```
   claude auth login
   ```

## 4. Start the helper

In the terminal, go to your Downloads folder:

```
cd ~/Downloads
```

Then start the helper.

Windows:

```
py helper.py
```

macOS and Linux:

```
python3 helper.py
```

On Windows, the helper asks the first time whether it may install **pyserial**. Press Enter to accept.

## 5. Open the app

On the Flipper, open **Apps > Tools > Claude Viewer**.

When the helper says **Flipper: up to date**, your limits are on the screen. That's it!

## Every day

- Start the helper when you want new numbers. It does not start by itself with your computer.
- While it runs, it sends new numbers every 5 minutes.
- Hold **Up** on the Flipper for 3 seconds to update now.
- You can unplug the Flipper. The countdowns go on.
- Press **q** in the helper to quit it.

## Bluetooth instead of the cable

This needs version 1.2, which is a **pre-release**: get both files from the
[1.2 page](https://github.com/tommfr38/claude-viewer/releases/tag/v1.2). Bluetooth is tested on macOS and Linux, but not on Windows yet.

**First, try it with your normal settings:**

1. On the Flipper, open **Settings > Bluetooth** and turn it **ON**. Disconnect the Flipper from your phone.
2. On your computer, open **Settings > Bluetooth** and add the Flipper. Its name starts with **Flipper**.
3. If a code appears, type or confirm it.
4. Start the helper as in step 4, and choose **2** for Bluetooth. The first time, press Enter to install the free package **bleak**.

When the helper says **up to date over Bluetooth**, you are done. You only pair once.

### Backup for Linux: linuxwirelesshelper.py

> **Only use this file if adding the Flipper in Settings > Bluetooth has failed.** It is a backup, not a
> normal step. If the settings worked, you do not need it. On Windows and macOS you never need it.

It does the same as the settings: it pairs the Flipper with your computer. It does not replace `helper.py`.

1. Download [linuxwirelesshelper.py](https://github.com/tommfr38/claude-viewer/releases/download/v1.2/linuxwirelesshelper.py) into the same folder as `helper.py`.
2. Press **q** if the helper is running. Then start the script:

   ```
   python3 linuxwirelesshelper.py
   ```

3. On the Flipper, in **Settings > Bluetooth**, forget all paired devices. Then press Enter on the computer. Your phone has to pair with the Flipper again too.
4. Type or confirm the code that the Flipper shows.
5. When the script says **Done!**, start the helper again and choose **2**.

### If pairing fails on Windows or macOS

Remove the Flipper in the Bluetooth settings of your computer, forget all paired devices on the Flipper, and pair again.

### Keep the pairing

After pairing, do not forget the pairing on only one side. The Flipper then drops every connection until you pair again.

## If something does not work

| What you see | What to do |
|---|---|
| Another program is using the Flipper | Close qFlipper, Flipper Lab in the browser, or a second helper |
| Flipper: not connected | Unlock the Flipper and try another cable |
| Claude Code is not signed in | Run `claude auth login` |
| This needs a paid Claude plan | Sign in with an account that has Pro or higher |
| The helper asks you to install the app | Do step 2 again, and check that the file is in **SD Card > apps > Tools** |
| The Flipper says that the app or the firmware is outdated | Update the Flipper with qFlipper, then download the newest `claude_viewer.fap` |
| Bluetooth is off (Linux) | Run `sudo systemctl enable --now bluetooth` |
| No Flipper found over Bluetooth | Turn on Bluetooth on the Flipper and come closer. If it is on, pair again, see [Bluetooth](#bluetooth-instead-of-the-cable) |
| No permission to use the USB port (Linux) | Run `sudo usermod -aG dialout $USER`, or `uucp` instead of `dialout` on Arch. Then log out and in again |

## Update or remove

- **Update:** download both files again and replace the old ones.
- **Remove:** in qFlipper, delete `claude_viewer.fap` from **SD Card > apps > Tools** and the folder **SD Card > apps_data > claude_viewer**. Then delete `helper.py` from your computer.

More about what the app shows and your privacy is in the [README](README.md).

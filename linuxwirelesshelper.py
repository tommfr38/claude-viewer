#!/usr/bin/env python3
"""Claude Viewer, backup for Linux: pairs the Flipper Zero with this computer over Bluetooth.

This is only a backup. First add the Flipper in Settings > Bluetooth. Use this script only if that
fails: python3 linuxwirelesshelper.py. After that, use helper.py as always.

Unofficial: not made or endorsed by Anthropic or Flipper Devices. MIT license.
"""
import asyncio
import os
import re
import subprocess
import sys
import threading
import venv

VENV = os.path.expanduser("~/.claude-viewer-helper")  # the same folder as in helper.py
FLIPPER = re.compile("0000308[0-9a-f]-0000-1000-8000-00805f9b34fb")
ADAPTER, DEVICE = "org.bluez.Adapter1", "org.bluez.Device1"
AGENT = "/claude_viewer/agent"
TURN_ON = ["sudo", "systemctl", "enable", "--now", "bluetooth"]


class Problem(Exception):
    """What went wrong, and what the user can do about it."""

    def __init__(self, text, hint=""):
        super().__init__(text)
        self.text, self.hint = text, hint


def yes(question):
    return input(f"{question} [Y/n] ").strip().lower() in ("", "y", "yes")


async def ask_code(text):
    """Like input(), but Bluetooth goes on meanwhile, and Ctrl+C does not wait for Enter."""
    loop, answer = asyncio.get_running_loop(), asyncio.Queue()

    def read():
        try:
            line = input(text)
        except EOFError:
            line = ""
        try:
            loop.call_soon_threadsafe(answer.put_nowait, line)
        except RuntimeError:  # stopped in the meantime
            pass

    threading.Thread(target=read, daemon=True).start()
    return (await answer.get()).strip()


def pairing_agent():
    """Answers the questions BlueZ asks while it pairs."""
    from dbus_fast.service import ServiceInterface, dbus_method

    class Agent(ServiceInterface):
        @dbus_method()
        async def RequestPasskey(self, device: "o") -> "u":
            while True:
                code = (await ask_code("\nType the code that the Flipper shows: ")).replace(" ", "")
                if code.isdecimal() and len(code) <= 6:
                    return int(code)
                print("The code has 6 digits.")

        @dbus_method()
        async def RequestPinCode(self, device: "o") -> "s":
            return await ask_code("\nType the code that the Flipper shows: ")

        @dbus_method()
        async def RequestConfirmation(self, device: "o", passkey: "u"):
            await ask_code(
                f"\nDoes the Flipper show {passkey:06d}? Confirm it there, then press Enter here."
                " If it shows something else, press Ctrl+C: "
            )

        @dbus_method()
        def DisplayPasskey(self, device: "o", passkey: "u", entered: "q"):
            print(f"\nThe code is {passkey:06d}")

        @dbus_method()
        def DisplayPinCode(self, device: "o", pincode: "s"):
            print(f"\nThe code is {pincode}")

        @dbus_method()
        def RequestAuthorization(self, device: "o"):
            pass

        @dbus_method()
        def AuthorizeService(self, device: "o", uuid: "s"):
            pass

        @dbus_method()
        def Cancel(self):
            print("\nThe pairing was cancelled.")

        @dbus_method()
        def Release(self):
            pass

    return Agent("org.bluez.Agent1")


class BlueZ:
    """The few calls to BlueZ that pairing needs. Use with: async with BlueZ() as bluez"""

    async def __aenter__(self):
        from dbus_fast import BusType
        from dbus_fast.aio import MessageBus

        try:
            self.bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
        except Exception:
            raise Problem("Bluetooth is not available", "This Linux has no D-Bus system bus")
        return self

    async def __aexit__(self, *_):
        self.bus.disconnect()

    async def call(self, path, interface, member, signature="", *body, seconds=20):
        from dbus_fast import Message, MessageType

        message = Message(
            destination="org.bluez", path=path, interface=interface, member=member,
            signature=signature, body=list(body),
        )  # fmt: skip
        try:
            reply = await asyncio.wait_for(self.bus.call(message), seconds)
        except asyncio.TimeoutError:
            raise Problem(f"Bluetooth gave no answer ({member})", "Try again")
        if reply.message_type == MessageType.ERROR:
            raise Problem(f"{member}: {reply.body[0] if reply.body else reply.error_name}")
        return reply.body

    async def objects(self, interface):
        """Returns {path: properties} of all adapters or devices."""
        manager = "org.freedesktop.DBus.ObjectManager"
        found = (await self.call("/", manager, "GetManagedObjects"))[0]
        return {
            path: {name: value.value for name, value in parts[interface].items()}
            for path, parts in found.items()
            if interface in parts
        }

    async def adapter(self):
        try:
            adapters = await self.objects(ADAPTER)
        except Problem:
            adapters = {}
        for path, state in adapters.items():
            if state.get("Powered"):
                return path
        raise Problem("Bluetooth is off", f"Turn it on in the settings, or run: {' '.join(TURN_ON)}")

    async def flippers(self):
        return {
            path: device
            for path, device in (await self.objects(DEVICE)).items()
            if any(FLIPPER.fullmatch(uuid) for uuid in device.get("UUIDs", []))
        }

    async def find(self, adapter, seconds=20):
        """Returns the path and properties of the nearest Flipper that is sending right now."""
        from dbus_fast import Variant

        only_le = {"Transport": Variant("s", "le")}
        await self.call(adapter, ADAPTER, "SetDiscoveryFilter", "a{sv}", only_le)
        await self.call(adapter, ADAPTER, "StartDiscovery")
        try:
            for _ in range(seconds):
                await asyncio.sleep(1)
                near = [
                    (device["RSSI"], path, device)
                    for path, device in (await self.flippers()).items()
                    if "RSSI" in device and path.startswith(adapter + "/")
                ]
                if near:
                    return max(near, key=lambda flipper: flipper[0])[1:]
        finally:
            await self.call(adapter, ADAPTER, "StopDiscovery")
        raise Problem(
            "No Flipper found over Bluetooth", "On the Flipper: Settings > Bluetooth > ON. Come closer"
        )

    async def disconnect(self, path):
        try:
            await self.call(path, DEVICE, "Disconnect")
        except Problem:  # it was not connected
            pass


async def pair():
    """Removes the old pairing on this computer, pairs again, and tests the connection."""
    from dbus_fast import Variant

    async with BlueZ() as bluez:
        adapter = await bluez.adapter()
        print("\nThis is a backup, for when adding the Flipper in Settings > Bluetooth has failed.")
        print("If you have not tried that yet, press Ctrl+C and try it first.")
        print("\nOn the Flipper, open Settings > Bluetooth. Leave it ON, and forget all paired devices.")
        print("Your phone then has to pair with the Flipper again too.")
        await ask_code("Press Enter when that is done: ")
        bluez.bus.export(AGENT, pairing_agent())
        manager = "org.bluez.AgentManager1"
        await bluez.call(
            "/org/bluez", manager, "RegisterAgent", "os", AGENT, "KeyboardDisplay"
        )
        for path, device in (await bluez.flippers()).items():
            if device.get("Connected"):
                await bluez.disconnect(path)
        print("Looking for the Flipper...")
        path, device = await bluez.find(adapter)
        if device.get("Paired"):
            await bluez.call(adapter, ADAPTER, "RemoveDevice", "o", path)
            path, device = await bluez.find(adapter)
        print(f"Found {device.get('Alias', 'it')}. Pairing, look at the Flipper...")
        await bluez.call(path, DEVICE, "Pair", seconds=90)
        properties = "org.freedesktop.DBus.Properties"
        trusted = DEVICE, "Trusted", Variant("b", True)
        await bluez.call(path, properties, "Set", "ssv", *trusted)
        print("Paired. Testing the connection...")
        await bluez.disconnect(path)
        await asyncio.sleep(3)
        try:
            await bluez.call(path, DEVICE, "Connect", seconds=30)
            await asyncio.sleep(4)
            if not (await bluez.flippers()).get(path, {}).get("Connected"):
                raise Problem("The Flipper drops the connection", "Start this script again")
        finally:
            await bluez.disconnect(path)
        print("\nDone! From now on, do not forget the pairing on either side.")
        print("Now start the helper: python3 helper.py --wireless")


def need_bleak():
    """The package bleak brings dbus-fast, which talks to the Bluetooth service of Linux. The helper
    needs bleak too, so it goes into the same folder."""
    try:
        import bleak  # noqa: F401
        import dbus_fast  # noqa: F401
        return
    except ImportError:
        pass
    if os.path.realpath(sys.prefix) == os.path.realpath(VENV):
        sys.exit(f"The Bluetooth package does not work. Delete {VENV} and try again.")
    python = os.path.join(VENV, "bin", "python")
    check = [python, "-c", "import bleak"]
    if not os.path.exists(python) or subprocess.call(check, stderr=subprocess.DEVNULL):
        print(f"Bluetooth needs the free package bleak. It goes into its own folder: {VENV}")
        if not yes("Install it now?"):
            sys.exit("Not installed. The helper still works over USB.")
        try:
            venv.create(VENV, with_pip=True, system_site_packages=True)
        except (OSError, subprocess.CalledProcessError):
            sys.exit("That did not work. On Debian and Ubuntu, first: sudo apt install python3-venv")
        if subprocess.call([python, "-m", "pip", "install", "bleak"]):
            sys.exit("That did not work. Check your internet connection and try again.")
    os.execv(python, [python, os.path.abspath(__file__)])


def need_service():
    """Offers to start the Bluetooth service, which is off by default on Arch, for example."""
    try:
        if subprocess.call(["systemctl", "is-active", "--quiet", "bluetooth"]) == 0:
            return
    except OSError:  # a Linux without systemd
        return
    print("The Bluetooth service of this computer is off.")
    if yes("Turn it on, now and after every restart? This asks for your password."):
        subprocess.call(TURN_ON)


def main():
    if not sys.platform.startswith("linux"):
        sys.exit("This script is only for Linux. Add the Flipper in your Bluetooth settings.")
    if not sys.stdin.isatty():
        sys.exit("Start this script in a terminal, because it asks questions.")
    helper = ["pgrep", "-f", r"^[^ ]*python[^ ]* ([^ ]*/)?helper\.py"]
    try:
        if subprocess.run(helper, stdout=subprocess.DEVNULL).returncode == 0:
            sys.exit("The helper is running. Press q there first, then start this script again.")
    except OSError:  # no pgrep
        pass
    need_bleak()
    need_service()
    try:
        asyncio.run(pair())
    except Problem as problem:
        sys.exit(f"\n{problem.text}\n{problem.hint}".rstrip())


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nStopped.")

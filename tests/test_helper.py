"""Run with: python3 tests/test_helper.py"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import helper
from helper import Problem, Worker, clip, duration, make_file, money, parse_usage, screen


def output(*limits, extra=None):
    report = {"rate_limits": {"limits": list(limits), "extra_usage": extra}}
    return '{"type":"system"}\nnot json\n' + json.dumps({"usage_report": report})


FIVE = {"kind": "session", "percent": 1, "resets_at": "1970-01-01T01:00:00+00:00", "scope": None}
WEEK = {"kind": "weekly_all", "percent": 80.6, "resets_at": None, "scope": None}
FABLE = {
    "kind": "weekly_scoped",
    "percent": 3,
    "resets_at": "1970-01-01T02:00:00+01:00",
    "scope": {"model": {"display_name": "Fable"}},
}
UNKNOWN = {"kind": "something_new", "percent": 9, "resets_at": None}

OPUS = dict(FABLE, scope={"model": {"display_name": "Opus 5 Long Name"}})

both = [("5-hour", 1, 3600), ("Week", 80, 0)]
assert parse_usage(output(FIVE, WEEK, FABLE, UNKNOWN), "max") == (both + [("Fable", 3, 3600)], None)
assert parse_usage(output(FIVE, WEEK, FABLE), "pro") == (both, None)
assert parse_usage(output(FIVE, WEEK, OPUS, FABLE), "max")[0] == both + [("Opus", 3, 3600)]
for enabled, used, expected in (
    (True, 700, (700, "EUR")),
    (True, 0, (0, "EUR")),
    (True, None, None),
    (False, 0, None),
    (False, 5, (5, "EUR")),
):
    extra = {"is_enabled": enabled, "used_credits": used, "currency": "EUR"}
    assert parse_usage(output(FIVE, WEEK, extra=extra), "max") == (both, expected)
assert money(700, "EUR") == "7.00 EUR" and money(1234, "JPY") == "1234 JPY"

for bad in ("", "{}", output(), '{"usage_report": {"rate_limits": null}}'):
    try:
        parse_usage(bad, "max")
    except Problem:
        continue
    raise AssertionError("expected a Problem")
assert make_file("pro", [("Week", 5, 100), ("5-hour", 0, 0)], None, 50, 3600) == (
    b"plan pro\nupdated 3650\nlimit Week 5 3700\nlimit 5-hour 0 0\nend\n"
)
assert b"\nspent 7.00 EUR\n" in make_file("max", both, (700, "EUR"), 50, 0)
assert [duration(s) for s in (5, 60, 16200, 594000)] == ["<1m", "1m", "4h 30m", "6d 21h"]


# The countdown must equal the reset time minus the time on a clock, during the whole minute.
for second in (0, 1, 30, 59):
    assert "resets in 4h 0m" in helper.limit_line("5-hour", 4, 14400, second, 80)
assert "resets in 3h 59m" in helper.limit_line("5-hour", 4, 14400, 60, 80)


# The clock offset must be right wherever in a second the measurement starts.
class FakeFlipper(helper.Flipper):
    def __init__(self, ahead):
        self.ahead = ahead

    def command(self, _):
        helper.time.sleep(0.005)
        return helper.time.strftime(
            "%Y-%m-%d %H:%M:%S", helper.time.gmtime(helper.time.time() + self.ahead)
        )


for ahead in (3599.2, 3600.2, -7200):
    assert FakeFlipper(ahead).clock_offset() == round(ahead)


# The live view, in every state a user can meet.
def view(width=80, **state):
    work = Worker()
    vars(work).update(state)
    lines = screen(work, 1000, width)
    text = [helper.re.sub(r"\x1b\[[0-9;]*m", "", line) for line in lines]
    assert all(len(line) <= width for line in text)
    return "\n".join(text)


usage = ("max", [("5-hour", 100, 17200), ("Week", 0, 0), ("Fable", 85, 900)], (700, "EUR"))
assert "reading your limits" in view() and "not connected" in view()
ready = view(usage=usage, port="x", sent=1, next_fetch=1272)
assert "Max plan" in ready and "up to date" in ready and "Next update in 4:32" in ready
assert "100%  resets in 4h 30m" in ready and "not started" in ready and "0%  reset" in ready
assert "7.00 EUR spent" in ready
assert helper.GUIDE in view(usage=usage, port="x", sent=1, has_app=False)  # not cut off
assert "Close qFlipper" in view(usage=usage, port="x", flipper_problem=Problem(*helper.BUSY))
assert "auth login" in view(claude_problem=Problem("Not signed in", "Run: claude auth login"))
view(width=20, usage=usage, port="x", sent=1)
assert clip("\x1b[1mabc\x1b[0mdef", 4) == "\x1b[1mabc\x1b[0md"


# Logins without a paid plan get told so, before anything else is asked.
for plan in (None, "free"):
    status = helper.json.dumps({"loggedIn": True, "subscriptionType": plan})
    helper.claude = lambda *args: status if args[0] == "auth" else 1 / 0
    try:
        helper.read_usage()
        assert False
    except Problem as problem:
        assert "paid" in problem.text and "free plan" in problem.hint


# An expired login still counts as signed in until Claude Code tries to use it.
def problem_without_limits(*logins):
    logins = list(logins)
    helper.claude = lambda *args: (
        json.dumps({"loggedIn": logins.pop(0), "subscriptionType": "max"})
        if args[0] == "auth"
        else output()
    )
    try:
        helper.read_usage()
    except Problem as problem:
        return problem
    raise AssertionError("expected a Problem")


assert "auth login" in problem_without_limits(True, False).hint
assert "claude update" in problem_without_limits(True, True).hint


# If Claude Code's answer changes, the message links to the newest helper, and is not cut off.
status = json.dumps({"loggedIn": True, "subscriptionType": "max"})
helper.claude = lambda *args: status if args[0] == "auth" else output({"new": "format"})
try:
    helper.read_usage()
    raise AssertionError("expected a Problem")
except Problem as problem:
    assert "has changed" in problem.text
    assert "github.com/tommfr38/claude-viewer/releases/latest" in view(claude_problem=problem)


# The advice names the Python that runs the helper: "py" alone may start a different one.
def pyserial_advice(python):
    real = sys.executable, sys.modules.get("serial")
    sys.executable, sys.modules["serial"] = python, None  # None makes the import fail
    try:
        helper.need_pyserial(ask=False)
    except SystemExit as stop:
        return str(stop)
    finally:
        sys.executable = real[0]
        del sys.modules["serial"]
        if real[1]:
            sys.modules["serial"] = real[1]
    raise AssertionError("expected an exit")


assert pyserial_advice(r"C:\Py\python.exe").endswith(r": C:\Py\python.exe -m pip install pyserial")
assert r'& "C:\My Py\python.exe" -m pip' in pyserial_advice(r"C:\My Py\python.exe")


# The worker: sends new numbers once, again after replugging, and keeps trying after a problem.
sent, port = [], ["x"]
helper.Port.find = staticmethod(lambda: port[0])
helper.read_usage = lambda: usage


def fake_send(*args):
    if port == ["busy"]:
        raise Problem(*helper.BUSY)
    sent.append(args)
    return True


asked = []
helper.requested = lambda _: bool(asked and asked.pop())
helper.send = fake_send
work = Worker()
work.step()
work.step()
assert len(sent) == 1 and work.sent
port[0] = None
work.step()
port[0] = "busy"
work.step()
assert len(sent) == 1 and work.flipper_problem
port[0] = "x"
work.step()
assert len(sent) == 2 and not work.flipper_problem
work.refresh()
work.step()
assert len(sent) == 3
asked.append(True)  # Up was held on the Flipper
work.next_poll = 0
work.step()
work.next_poll = 0
work.step()
assert len(sent) == 4
print("ok")

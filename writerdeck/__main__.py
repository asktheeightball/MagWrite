"""Entry point: ``python3 -m writerdeck [--root DIR]``.

Exit status: 0 for a clean quit to the shell, 1 after a crash (the draft is
saved first and the traceback is printed and logged), 2 if it could not start.
"""

import argparse
import os
import signal
import subprocess
import sys
import traceback

from .app import App


def poweroff():
    """Ask the system to shut down. Unverified on the device.

    Tries logind first (allowed for the user at the console on a stock
    system), then passwordless sudo.
    """
    for command in (["systemctl", "poweroff"], ["sudo", "-n", "poweroff"]):
        try:
            if subprocess.run(command).returncode == 0:
                return True
        except OSError:
            continue
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(prog="writerdeck")
    parser.add_argument(
        "--root",
        default=os.environ.get("WRITERDECK_ROOT") or os.path.join(os.path.expanduser("~"), "writing"),
        help="directory holding the documents (default: ~/writing)",
    )
    arguments = parser.parse_args(argv)

    app = App(arguments.root)
    try:
        app.start()
    except Exception:
        traceback.print_exc()
        print("writerdeck: could not start in " + arguments.root, file=sys.stderr)
        return 2

    def stop(_signal, _frame):
        # A system shutdown or a closed console ends the session cleanly
        # instead of killing it with text still in memory.
        raise SystemExit(0)

    for name in ("SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), stop)

    from . import tui
    try:
        tui.run(app)
    except BaseException as error:
        # The terminal is already restored by tui.run. Save before anything.
        saved = app.emergency_save()
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            app.shutdown()
            return 0
        detail = traceback.format_exc()
        try:
            with open(os.path.join(app.lib.state_dir, "crash.log"), "a", encoding="utf-8") as log:
                log.write(detail + "\n")
        except OSError:
            pass
        sys.stderr.write(detail)
        if saved:
            sys.stderr.write("writerdeck: unsaved text was written to %s\n" % saved)
        return 1

    if app.exit_request == "poweroff":
        print("Powering off ...")
        if not poweroff():
            print("writerdeck: could not power off; type: sudo poweroff", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

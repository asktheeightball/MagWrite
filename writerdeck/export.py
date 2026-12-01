"""Copy the library to a USB stick.

Two halves, split on purpose:

* :func:`copy_library` is ordinary file copying and is unit-tested.
* :class:`UsbStick` finds or mounts the stick. It reads ``/proc/mounts`` and
  ``/sys/block`` and shells out to ``sudo -n mount``. Its parsing is unit-tested
  against fixture files, but **it has never mounted a real stick**: it was
  written on a Windows host with no Pi attached. Everything device-specific is
  in that one class so it can be corrected in one place.

Assumptions baked into :class:`UsbStick`, all unverified on the device:

* the SD card is ``mmcblk0`` and any ``/dev/sd*`` block device is a USB stick
  (true on a Pi 2, which has no other disk bus);
* user ``writer`` can run ``sudo -n`` without a password (the Raspberry Pi OS
  default for the first user). Raspberry Pi OS Lite does not auto-mount;
* ``mount -o uid=,gid=`` works for the stick's filesystem (FAT/exFAT). For a
  filesystem that rejects those options it retries without them.

Every failure is an :class:`ExportError` whose message is shown to the writer.
"""

import os
import subprocess

from .storage import STATE_DIR, HISTORY_DIR, TMP_SUFFIX

EXPORT_FOLDER = "magwrite-export"
MOUNT_POINT = "/media/writerdeck-usb"


class ExportError(Exception):
    pass


# ------------------------------------------------------------------ copying


def _copy_file(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(source, "rb") as reader, open(target, "wb") as writer:
        while True:
            chunk = reader.read(65536)
            if not chunk:
                break
            writer.write(chunk)
        writer.flush()
        os.fsync(writer.fileno())


def copy_library(root, destination, include_history=False):
    """Copy every document under ``root`` into a new ``destination`` folder.

    Hidden files and folders are skipped, except that ``include_history`` also
    copies the snapshot history into ``destination/history``. Returns the number
    of files copied. Raises ``ExportError`` rather than ``OSError``.
    """
    copied = 0
    try:
        if os.path.exists(destination):
            raise ExportError("EXPORT FOLDER ALREADY EXISTS")
        os.makedirs(destination)
        for directory, subdirs, names in os.walk(root):
            subdirs[:] = sorted(d for d in subdirs if not d.startswith("."))
            relative = os.path.relpath(directory, root)
            for name in sorted(names):
                if name.startswith(".") or name.endswith(TMP_SUFFIX):
                    continue
                target = os.path.normpath(os.path.join(destination, relative, name))
                _copy_file(os.path.join(directory, name), target)
                copied += 1
        history = os.path.join(root, STATE_DIR, HISTORY_DIR)
        if include_history and os.path.isdir(history):
            for directory, subdirs, names in os.walk(history):
                relative = os.path.relpath(directory, history)
                for name in sorted(names):
                    if name.startswith("."):
                        continue
                    target = os.path.normpath(
                        os.path.join(destination, "history", relative, name)
                    )
                    _copy_file(os.path.join(directory, name), target)
                    copied += 1
    except OSError as error:
        raise ExportError("COPY FAILED: " + _reason(error))
    return copied


def unused_destination(mount, stamp):
    base = os.path.join(mount, EXPORT_FOLDER, stamp)
    candidate = base
    number = 1
    while os.path.exists(candidate):
        number += 1
        candidate = "%s-%d" % (base, number)
    return candidate


# ------------------------------------------------------- device (unverified)


def _unescape_mount(field):
    for code, char in (("\\040", " "), ("\\011", "\t"), ("\\012", "\n"), ("\\134", "\\")):
        field = field.replace(code, char)
    return field


def mounted_usb(proc_mounts="/proc/mounts"):
    """Return ``[(device, mount_point)]`` for mounted ``/dev/sd*`` filesystems."""
    result = []
    try:
        with open(proc_mounts, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines()
    except OSError:
        return result
    for line in lines:
        fields = line.split()
        if len(fields) >= 2 and fields[0].startswith("/dev/sd"):
            result.append((fields[0], _unescape_mount(fields[1])))
    return result


def usb_partitions(sys_block="/sys/block"):
    """Return device paths for ``sd*`` partitions, or whole disks without any."""
    result = []
    try:
        disks = sorted(d for d in os.listdir(sys_block) if d.startswith("sd"))
    except OSError:
        return result
    for disk in disks:
        try:
            parts = sorted(
                p for p in os.listdir(os.path.join(sys_block, disk))
                if p.startswith(disk)
            )
        except OSError:
            parts = []
        result.extend("/dev/" + p for p in (parts or [disk]))
    return result


def _run(command):
    """Run a command quietly; return True on exit status 0."""
    try:
        done = subprocess.run(
            command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return done.returncode == 0


class UsbStick:
    """Find a mounted stick, or mount one. Never run on real hardware yet."""

    def __init__(self, run=_run, proc_mounts="/proc/mounts",
                 sys_block="/sys/block", mount_point=MOUNT_POINT,
                 writable=None):
        self.run = run
        self.proc_mounts = proc_mounts
        self.sys_block = sys_block
        self.mount_point = mount_point
        self.writable = writable or (lambda path: os.access(path, os.W_OK))

    def acquire(self):
        """Return ``(mount_point, mounted_by_us)`` or raise ``ExportError``."""
        mounted = mounted_usb(self.proc_mounts)
        for _device, mount_point in mounted:
            if self.writable(mount_point):
                return mount_point, False
        if mounted:
            raise ExportError("USB STICK IS MOUNTED BUT NOT WRITABLE")
        partitions = usb_partitions(self.sys_block)
        if not partitions:
            raise ExportError("NO USB STICK FOUND - PLUG ONE IN AND TRY AGAIN")
        if not self.run(["sudo", "-n", "mkdir", "-p", self.mount_point]):
            raise ExportError("USB STICK FOUND BUT CANNOT MOUNT (SUDO REFUSED)")
        getuid = getattr(os, "getuid", lambda: 0)
        getgid = getattr(os, "getgid", lambda: 0)
        owner = "uid=%d,gid=%d" % (getuid(), getgid())
        for device in partitions:
            for options in (["-o", owner], []):
                command = ["sudo", "-n", "mount"] + options + [device, self.mount_point]
                if self.run(command):
                    if self.writable(self.mount_point):
                        return self.mount_point, True
                    self.run(["sudo", "-n", "umount", self.mount_point])
        raise ExportError("USB STICK FOUND BUT COULD NOT BE MOUNTED WRITABLE")

    def release(self, mount_point, mounted_by_us):
        """Flush, and unmount if we mounted. Returns True if safe to remove."""
        if hasattr(os, "sync"):
            os.sync()
        if mounted_by_us:
            return self.run(["sudo", "-n", "umount", mount_point])
        return False


def export_to_usb(root, stamp, stick=None, include_history=False):
    """Export the library. Returns a message for the writer, or raises."""
    stick = stick or UsbStick()
    mount_point, ours = stick.acquire()
    try:
        destination = unused_destination(mount_point, stamp)
        copied = copy_library(root, destination, include_history)
    except ExportError:
        stick.release(mount_point, ours)
        raise
    safe = stick.release(mount_point, ours)
    message = "EXPORTED %d FILES TO USB" % copied
    if safe:
        return message + " - SAFE TO REMOVE"
    return message + " - STILL MOUNTED AT " + mount_point


def _reason(error):
    text = getattr(error, "strerror", None) or str(error) or error.__class__.__name__
    return text.upper()

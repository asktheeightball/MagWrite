#!/bin/bash
# Install the writerdeck shell from the boot partition. Run as root.
#
# Does exactly two things, and is safe to run at every boot:
#   1. copies /boot/firmware/magwrite/writerdeck/ to /opt/writerdeck
#      (skipped when the installed copy is already identical);
#   2. creates /home/writer/writing, owned by writer.
#
# It never touches anything inside /home/writer/writing.
#
# STATUS: written on a Windows host and syntax-checked with `bash -n` only.
# It has not been run on the device.

set -eu

SRC=/boot/firmware/magwrite/writerdeck
DEST=/opt/writerdeck
WRITER=writer
WRITING=/home/writer/writing

fail() {
    echo "writerdeck install: $*" >&2
    exit 1
}

[ "$(id -u)" -eq 0 ] || fail "must be run as root"
[ -f "$SRC/__main__.py" ] || fail "no program found in $SRC"
id "$WRITER" >/dev/null 2>&1 || fail "user $WRITER does not exist"

# 1. The program. Copy to a staging directory and swap it in, so a power cut
#    mid-copy leaves either the old program or the new one, never half of one.
if [ -d "$DEST" ] && diff -rq "$SRC" "$DEST" >/dev/null 2>&1; then
    echo "writerdeck install: $DEST is up to date"
else
    STAGE="$DEST.new"
    rm -rf "$STAGE" "$DEST.old"
    mkdir -p "$STAGE"
    cp -R "$SRC/." "$STAGE/"
    # The boot partition is FAT: no owners, no modes. Set them here.
    chown -R root:root "$STAGE"
    find "$STAGE" -type d -exec chmod 755 {} +
    find "$STAGE" -type f -exec chmod 644 {} +
    sync
    if [ -d "$DEST" ]; then
        mv "$DEST" "$DEST.old"
    fi
    mv "$STAGE" "$DEST"
    rm -rf "$DEST.old"
    sync
    echo "writerdeck install: installed to $DEST"
fi

# 2. The writing directory. `install -d` creates it if missing and sets the
#    owner of the directory itself; it does not touch the files in it.
install -d -o "$WRITER" -g "$(id -gn "$WRITER")" -m 755 "$WRITING"

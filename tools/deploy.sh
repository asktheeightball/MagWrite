#!/bin/bash
# Send the working copy to the Pi over the Ethernet cable and apply it.
#
#     bash tools/deploy.sh            copy, apply, show the Pi's apply log
#     bash tools/deploy.sh --reboot   the same, then restart the Pi
#
# Run from the repository root. The Pi is found as magwrite.local; set
# MAGWRITE_HOST to use an address instead (writer@169.254.x.x).
#
# Files go to the same place the SD card carried them, the boot partition's
# magwrite folder, and the same apply.sh installs them. So the card and the
# running system never disagree, and a card pulled later still holds the
# current build. The boot clips are sent only when their id has changed.
set -e
HOST=${MAGWRITE_HOST:-writer@magwrite.local}
SSH="ssh -o BatchMode=yes -o ConnectTimeout=10"
D=/boot/firmware/magwrite

[ -f writerdeck/__main__.py ] && [ -f pi-card/magwrite/apply.sh ] || {
  echo "run this from the repository root" >&2; exit 2; }

# Nothing with a carriage return may reach the Pi: bash and Python both choke.
if grep -lU $'\r' writerdeck/*.py writerdeck/install.sh pi-card/magwrite/*.sh \
     pi-card/magwrite/bash_profile pi-card/magwrite/*.service 2>/dev/null | grep -q .; then
  echo "a file has Windows line endings; not sending" >&2; exit 2
fi

echo "== checking $HOST"
THEIRS=$($SSH "$HOST" "cat $D/bootart.id 2>/dev/null" || true)
OURS=$(cat pi-card/magwrite/bootart.id 2>/dev/null || true)
SKIP="--exclude=bootart.pack --exclude=bootart.id"
if [ -n "$OURS" ] && [ "$OURS" != "$THEIRS" ] && [ -f pi-card/magwrite/bootart.pack ]; then
  echo "== boot clips changed: sending them too"
  SKIP=""
fi

# The Pi has no clock battery, so its clock stops whenever it is off. This
# PC knows the time: set the Pi's clock from it, and leave the mark that
# tells the writing shell the clock can be believed.
echo "== setting the clock"
$SSH "$HOST" "sudo date -u -s @$(date -u +%s) > /dev/null && sudo mkdir -p /run/magwrite && sudo touch /run/magwrite/clock-set && date"

echo "== sending"
# The boot partition is FAT: no owners, no modes, so tar must not try to set any.
UNPACK="sudo tar -x --no-same-owner --no-same-permissions -m -C"
tar -c -C pi-card/magwrite $SKIP --exclude=bootstrap.sh.example . | $SSH "$HOST" "$UNPACK $D"
tar -c writerdeck/*.py writerdeck/install.sh | $SSH "$HOST" "$UNPACK $D"

echo "== applying"
$SSH "$HOST" "sudo MAGWRITE_BOOTSTRAP=1 bash $D/apply.sh; sync; cat $D/apply.log"

if [ "$1" = "--reboot" ]; then
  echo "== restarting the Pi"
  $SSH "$HOST" "sudo systemctl reboot" || true
  # The restart wipes the mark left above (/run is in memory), and the
  # writing shell reads it once, as it starts. So wait for the Pi, set the
  # clock again, and start the shell afresh: it then believes the date.
  echo "== waiting for the Pi to come back"
  sleep 15
  for try in $(seq 1 40); do
    $SSH -o ConnectTimeout=5 "$HOST" true 2>/dev/null && break
    sleep 3
  done
  $SSH "$HOST" "sudo date -u -s @$(date -u +%s) > /dev/null && sudo mkdir -p /run/magwrite && sudo touch /run/magwrite/clock-set && sudo systemctl restart getty@tty1 && date"
fi

#!/bin/bash
# MagWrite: applied as root at every boot from the boot partition.
# Edit on a PC, put the card back, power on. Must stay safe to run repeatedly.
# Each step does nothing when the Pi already matches the card, so an ordinary
# boot costs almost no time here.
D=/boot/firmware/magwrite
L="$D/apply.log"
: > "$L"
log() { echo "$(cut -d' ' -f1 /proc/uptime)s $*" >> "$L"; sync; }
run() { log "+ $*"; timeout 20 "$@" >> "$L" 2>&1; log "  exit $?"; }
log "apply.sh load 12 started"
RELOAD=0

# put SOURCE DEST MODE [OWNER]: install a file only if it differs.
put() {
  if cmp -s "$1" "$2"; then return 1; fi
  if [ -n "$4" ]; then run install -o "$4" -g "$4" -m "$3" "$1" "$2"
  else run install -m "$3" "$1" "$2"; fi
  return 0
}

# 1. Log straight in on the panel's console as 'writer', printing nothing.
G=/etc/systemd/system/getty@tty1.service.d
NEW_LOGIN=0
[ -f "$G/autologin.conf" ] || NEW_LOGIN=1
mkdir -p "$G"
T=/run/magwrite-autologin.conf
cat > "$T" <<'X'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --skip-login --nonewline --noissue --autologin writer --noclear %I $TERM
X
if put "$T" "$G/autologin.conf" 644; then RELOAD=1; fi
[ -e /home/writer/.hushlogin ] || { : > /home/writer/.hushlogin; chown writer:writer /home/writer/.hushlogin; }

# 1b. Kernel warnings (low voltage and the like) stay off the panel. They
#     are still in the journal. Without this they print over the page.
T=/run/magwrite-printk.conf
echo 'kernel.printk = 1 4 1 3' > "$T"
if put "$T" /etc/sysctl.d/zz-magwrite.conf 644; then run sysctl -q -p /etc/sysctl.d/zz-magwrite.conf; fi

# 2. Console font: Terminus Bold 12x24.
C=/etc/default/console-setup
if [ -f "$C" ] && ! grep -q '^FONTSIZE="12x24"' "$C"; then
  sed -i -e 's/^CODESET=.*/CODESET="Lat15"/' \
         -e 's/^FONTFACE=.*/FONTFACE="TerminusBold"/' \
         -e 's/^FONTSIZE=.*/FONTSIZE="12x24"/' "$C"
  run setupcon --save
fi

# 3. The writing shell: copy to /opt/writerdeck and create ~/writing.
if [ -f "$D/writerdeck/install.sh" ]; then
  run bash "$D/writerdeck/install.sh"
fi

# 4. The writer's login script (waits for the boot sequence, then the shell).
put "$D/bash_profile" /home/writer/.bash_profile 644 writer

# 5. The boot sequence. An empty file named 'nosplash' here turns it off.
U=/etc/systemd/system/magwrite-splash.service
W=/etc/systemd/system/sysinit.target.wants/magwrite-splash.service
if [ -f "$D/magwrite-splash.service" ]; then
  if put "$D/magwrite-splash.service" "$U" 644; then RELOAD=1; fi
  if [ -e "$D/nosplash" ]; then
    [ -L "$W" ] && { run systemctl disable magwrite-splash.service; RELOAD=0; }
  else
    [ -L "$W" ] || { run systemctl enable magwrite-splash.service; RELOAD=0; }
  fi
fi
[ "$RELOAD" = 1 ] && run systemctl daemon-reload

# 5b. The boot clips. The pack is large, so it is copied only when the small
#     id file beside it says it has changed.
if [ -f "$D/bootart.pack" ] && [ -f "$D/bootart.id" ]; then
  if ! cmp -s "$D/bootart.id" /opt/magwrite-bootart.id; then
    log "+ boot art"
    if timeout 90 cp "$D/bootart.pack" /opt/magwrite-bootart.new \
       && mv /opt/magwrite-bootart.new /opt/magwrite-bootart.pack \
       && cp "$D/bootart.id" /opt/magwrite-bootart.id; then
      chmod 644 /opt/magwrite-bootart.pack /opt/magwrite-bootart.id; sync
      log "  boot art installed"
    else
      rm -f /opt/magwrite-bootart.new; log "  boot art FAILED"
    fi
  fi
elif [ -e "$D/nobootart" ]; then
  rm -f /opt/magwrite-bootart.pack /opt/magwrite-bootart.id
fi

# 5c. Two waits an offline deck has no use for. Networking itself is left
#     alone: plug in Ethernet or a Wi-Fi dongle and it connects as before.
#       - the boot pausing until a network is up (it never is);
#       - first-run setup (cloud-init) checking again that it has nothing to do.
#     An empty file named 'fullboot' beside this script puts both back, which
#     is needed if a network is ever set up through the card's network-config.
WAIT=/etc/systemd/system/network-online.target.wants/NetworkManager-wait-online.service
if [ -e "$D/fullboot" ]; then
  [ -e /etc/cloud/cloud-init.disabled ] && { rm -f /etc/cloud/cloud-init.disabled; log "cloud-init back on"; }
  [ -L "$WAIT" ] || run systemctl enable NetworkManager-wait-online.service
else
  if [ -d /etc/cloud ] && [ ! -e /etc/cloud/cloud-init.disabled ]; then
    : > /etc/cloud/cloud-init.disabled; log "cloud-init off"
  fi
  [ -L "$WAIT" ] && run systemctl disable NetworkManager-wait-online.service
fi

# 5d. The lamp on the lid, if it has been wired to a pin (CONTROLS.md): the
#     writing shell, which is not root, sets it.
LAMP=/sys/class/leds/magwrite-save
if [ -e "$LAMP/brightness" ]; then
  echo none > "$LAMP/trigger" 2>/dev/null
  chgrp gpio "$LAMP/brightness" && chmod 664 "$LAMP/brightness" && log "lamp ready"
fi

# 5e. The time zone, from the one-line file 'timezone' beside this script
#     (for example America/Toronto). The image arrives set to London.
if [ -s "$D/timezone" ]; then
  ZONE=$(head -1 "$D/timezone" | tr -d '[:space:]')
  if [ -n "$ZONE" ] && [ "$(timedatectl show -p Timezone --value 2>/dev/null)" != "$ZONE" ]; then
    run timedatectl set-timezone "$ZONE"
  fi
fi

# 6. Report back, readable from the PC next time the card is out. It runs
#    on its own, half a minute from now, so the login does not wait for it
#    and the boot sequence's logs are complete when it reads them.
if [ -f "$D/report.sh" ]; then
  systemd-run --no-block --quiet --unit=magwrite-report --collect bash "$D/report.sh" >> "$L" 2>&1
  log "report queued (exit $?)"
fi

# 7. Reachable over a single Ethernet cable from a PC. An empty file named
#    'nocable' beside this script leaves the network and SSH as they are.
if [ -f "$D/cable.sh" ] && [ ! -e "$D/nocable" ]; then
  systemd-run --no-block --quiet --unit=magwrite-cable --collect bash "$D/cable.sh" >> "$L" 2>&1
  log "cable setup queued (exit $?)"
fi

log "apply.sh finished"
# First time only: restart the console login so the auto-login takes effect now.
if [ "$NEW_LOGIN" = 1 ] && [ -z "$MAGWRITE_BOOTSTRAP" ]; then systemctl restart getty@tty1.service; fi

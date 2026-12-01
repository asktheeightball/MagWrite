#!/bin/bash
# MagWrite: what the Pi says about itself, written back to the card.
# Started by apply.sh half a minute before it runs, so that the boot
# sequence and the writing shell have finished logging.
sleep 30
D=/boot/firmware/magwrite
R="$D/report.txt"
: > "$R"
rep() { echo "== $1" >> "$R"; shift; timeout 10 "$@" >> "$R" 2>&1; sync; }
rep model     cat /proc/device-tree/model
rep kernel    uname -r
rep os        grep PRETTY_NAME /etc/os-release
rep display   sh -c 'for c in /sys/class/drm/card*-*; do echo "$(basename $c): $(cat $c/status) $(head -1 $c/modes 2>/dev/null)"; done; echo "fb0: $(cat /sys/class/graphics/fb0/virtual_size)"'
rep fbformat  sh -c 'cd /sys/class/graphics/fb0 && echo "bpp $(cat bits_per_pixel) stride $(cat stride)"'
rep tty1      stty -F /dev/tty1 size
rep throttled vcgencmd get_throttled
rep printk    cat /proc/sys/kernel/printk
rep temp      vcgencmd measure_temp
rep memory    free -m
rep disk      df -h /
rep clock     date
rep python    python3 -V
rep opt       ls -la /opt/writerdeck
rep writing   ls -la /home/writer/writing
rep splash    systemctl status magwrite-splash.service --no-pager -n 20
rep splashlog cat /run/magwrite/splash.log
rep decklog   cat /run/magwrite/deck.log
rep bootart   ls -la /opt/magwrite-bootart.pack /opt/magwrite-bootart.id
rep journal   journalctl -b -u magwrite-splash.service --no-pager -n 40
rep fbname    cat /sys/class/graphics/fb0/name
rep boottime  systemd-analyze --no-pager
rep network   sh -c 'systemctl is-enabled NetworkManager.service NetworkManager-wait-online.service; ls /etc/cloud/cloud-init.disabled; ip -br addr'
rep slowest   sh -c 'systemd-analyze blame --no-pager | head -15'
rep cmdline   cat /proc/cmdline
sync

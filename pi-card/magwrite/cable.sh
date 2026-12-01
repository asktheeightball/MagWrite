#!/bin/bash
# MagWrite: make the Pi reachable from a PC over a single Ethernet cable,
# with no router. Started by apply.sh a little after boot, once the network
# service is up. Safe to run every boot; it changes nothing that is already
# right. Its log is cable.log beside this file.
#
# What it sets up:
#   - a wired connection with a link-local address (169.254.x.x), which is
#     what a PC gives itself on a bare cable;
#   - the SSH server, switched on, accepting the key in authorized_key.pub
#     and no passwords.
# The deck stays offline: a bare cable to a PC carries no internet.
sleep 20
D=/boot/firmware/magwrite
L="$D/cable.log"
: > "$L"
say() { echo "$(cut -d' ' -f1 /proc/uptime)s $*" >> "$L"; }
run() { say "+ $*"; timeout 30 "$@" >> "$L" 2>&1; say "  exit $?"; }

# 1. The wired connection. A self-assigned (link-local) address only, and
#    preferred over the stock connection that asks a router for one. Asking
#    a router as well was tried first: with no router the request times out,
#    the whole connection is torn down and retried, and the Pi drops off the
#    cable for minutes at a time. For a real network, lower this connection's
#    priority or delete it; 'Wired connection 1' is still there underneath.
if command -v nmcli >/dev/null 2>&1; then
  if ! nmcli -t -f NAME connection show 2>/dev/null | grep -qx magwrite-cable; then
    run nmcli connection add type ethernet ifname eth0 con-name magwrite-cable         connection.autoconnect yes connection.autoconnect-priority 10         connection.autoconnect-retries 0 ipv4.method link-local ipv6.method link-local
    run nmcli connection up magwrite-cable
  elif [ "$(nmcli -g ipv4.method connection show magwrite-cable 2>/dev/null)" != link-local ]; then
    run nmcli connection modify magwrite-cable ipv4.method link-local ipv4.link-local default         ipv6.method link-local connection.autoconnect-retries 0
    run nmcli connection up magwrite-cable
  fi
else
  say "nmcli not found"
fi

# 2. The key that may log in.
if [ -s "$D/authorized_key.pub" ]; then
  K=/home/writer/.ssh
  install -d -o writer -g writer -m 700 "$K"
  touch "$K/authorized_keys"
  if ! grep -qxF "$(head -1 "$D/authorized_key.pub")" "$K/authorized_keys"; then
    head -1 "$D/authorized_key.pub" >> "$K/authorized_keys"
    say "key added"
  fi
  chown writer:writer "$K/authorized_keys"; chmod 600 "$K/authorized_keys"
fi

# 3. The SSH server: on, keys only.
C=/etc/ssh/sshd_config.d/magwrite.conf
if [ -d /etc/ssh/sshd_config.d ] && [ ! -f "$C" ]; then
  printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\n' > "$C"
  say "passwords off for ssh"
  RESTART=1
fi
if ! systemctl is-enabled --quiet ssh.service 2>/dev/null; then
  run systemctl enable ssh.service
fi
if ! systemctl is-active --quiet ssh.service 2>/dev/null; then
  run systemctl start ssh.service
elif [ -n "$RESTART" ]; then
  run systemctl restart ssh.service
fi

# 4. What a PC needs to find the deck.
{
  echo "== addresses"; ip -br addr show eth0
  echo "== connection"; nmcli -t -f NAME,DEVICE,STATE connection show --active
  echo "== ssh"; systemctl is-enabled ssh.service; systemctl is-active ssh.service
  echo "== name service"; systemctl is-active avahi-daemon.service; hostname
} >> "$L" 2>&1
sync

MagWrite boot-partition loader.
apply.sh runs as root at every boot (magwrite-apply.service).
apply.log and report.txt are written back here by the Pi.

Boot sequence: an empty file named nosplash here turns it off.
Boot text: Linux's start-up text shows until the boot film begins. For a
black screen instead, copy cmdline.quiet.txt over ..\cmdline.txt.
Fast boot: the Pi does not wait for a network or re-run first-time setup.
Networking still works. An empty file named fullboot here puts both waits back.
One cable: with an Ethernet cable straight to a PC the Pi is at magwrite.local
(ssh writer@magwrite.local, key only). An empty file named nocable turns that off.
Boot still: the picture shown from about 3 s is built into the early boot image
(see pi-card/initramfs). If the Pi will not start after that image was rebuilt,
rename initramfs7.magwrite-bak to initramfs7 in the card's top folder.

MagWrite boot-partition loader.
apply.sh runs as root at every boot (magwrite-apply.service).
apply.log and report.txt are written back here by the Pi.

Boot sequence: an empty file named nosplash here turns it off.
Boot text: to see Linux start again, copy cmdline.verbose.txt over ..\cmdline.txt.
Fast boot: the Pi does not wait for a network or re-run first-time setup.
Networking still works. An empty file named fullboot here puts both waits back.

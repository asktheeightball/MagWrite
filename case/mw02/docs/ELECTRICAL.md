# MW-02 electrical integration

Status: design complete on paper. Nothing in this document has been powered or measured. Every check in
section 7 is an owner test (see `OWNER_TEST_PLAN.md`).

Sources for the figures quoted here are in `research/HARDWARE_LOOKUP.md` (sections 3, 4 and 5).

## 1. What is connected to what

```
                         LID
  +---------------------------------------------------------------+
  |  Waveshare 5" DSI LCD (touch)        control strip (optional)   |
  |  [DSI socket, rear]                  encoder  4 keys  1 LED     |
  |        |                                  \     |     /         |
  |        | 15-way FFC "DISPLAY"          perfboard (in the strip) |
  |        |                                     |                  |
  |        |                         15-way FFC "AUX" (optional)    |
  +--------|-------------------------------------|------------------+
           |   both cables: wedge clamp in the lid heel             |
           |   free span 27.75 mm across the hinge axis             |
           |   covered guide in base_rail                           |
  +--------|-------------------------------------|------------------+
  |        |      under the name plate           |                  |
  |   [Pi DSI "DISPLAY" socket]        FFC breakout board           |
  |                                         | 10 wires              |
  |   Raspberry Pi 2 Model B  <---- GPIO header (40 pin)            |
  |   [micro-USB PWR IN] <--- internal lead <--- USB-A plug (dock)  |
  |                                              ^ blind mate       |
  |                                   USB-A socket in the cartridge |
  |                                              |  short lead      |
  |                                         power bank (removable)  |
  +---------------------------------------------------------------+
                         BASE
```

The audio player (HiBy R4 or Snowsky Echo Mini) is a separate battery device in the lid bay. The case
makes no electrical connection to it. Its own jacks and USB-C are reached with the bay door open.

## 2. Power

One power input, and only one: the Pi's own micro-USB socket. The case adds no second port, no
diode, no switch and no charging circuit.

| Mode | What is plugged into the Pi's micro-USB | How |
|---|---|---|
| Bank | the internal lead from the cartridge dock | default; lead stays in the socket inside the POWER/AUX garage |
| External | a 5.1 V supply's micro-USB plug | open the POWER/AUX shutter, pull the internal lead's plug out, hang it on the two prongs on the panel, plug the supply in |

The two sources cannot be connected together because there is one socket and each needs it. That is
the whole of the dual-source design, and it is mechanical.

Figures (Raspberry Pi documentation, quoted in the lookup file):
- supply 5.1 V; recommended supply current for a Pi 2B 1.8 A; typical bare-board draw 350 mA
- the under-voltage warning trips at about 4.63 V
- the LCD takes its power through the DSI ribbon (about 1.2 W by the maker's figures); no separate lead

Budget, not measured: Pi about 1.75 W typical, LCD about 1.2 W, keyboard dongle and LED under 0.3 W.
About 3.3 W, or roughly 0.65 A at 5.1 V. A bank that can hold 5 V at 1.5 A covers it with margin.

Bank requirements (the bank is not chosen yet; see `OWNER_MEASUREMENTS.md`):
- USB-A output, 5 V, at least 1.5 A
- it must NOT switch itself off at low current. Many banks drop a load under about 60 to 100 mA; the
  Pi draws more than that when running, but check the idle case
- it must fit 125.9 x 64.5 x 21.4 mm (length, width, thickness): the largest envelope the cartridge
  gives, from the CAD
- pass-through charging is not assumed and not used

Leads to obtain (cables, not mechanical hardware):
- USB-A plug to right-angle micro-USB plug, about 150 mm: the "internal lead". Its USB-A end sits in
  the printed dock; its micro-USB end goes to the Pi.
- USB-A socket to USB-A plug, short (a 10 to 15 cm extension): socket end clipped in the cartridge,
  plug end in the bank.

Cheaper alternative, once the bank is chosen: drop the extension and let the bank's own USB-A port
meet the docked plug directly. That needs the cartridge's bank seat sized to that one bank so its
port lands on the dock axis. The dock does not change.

## 3. Shutdown and start

The orange key in the control strip is wired to GPIO3 (physical pin 5) and ground.
- Running: a press asks the system to shut down cleanly (stock `gpio-shutdown` overlay).
- Halted but still powered: a press on GPIO3 starts the Pi again. This is a property of that pin.
- Power is removed by pulling the cartridge (bank mode) or the supply (external mode), after the
  green activity LED has stopped. The case has no power switch.

If the control electronics are not fitted, shut down from the keyboard as usual. Nothing else in the
case depends on them.

## 4. Control strip (optional electronics)

The strip is fully printed and works as a dummy with two optional printed parts behind it in place of the
electronics (`optional_dial_pin`, `optional_ctrl_blank`; ASSEMBLY step 21): the dial turns on the pin and the
keys are captive. Fitting the electronics is the owner's choice. Parts, if fitted:

| Part | Qty | Note |
|---|---|---|
| EC11 rotary encoder with push switch, 15 mm D-shaft ("half shaft": 6 mm round with a flat, 4.5 mm across) | 1 | the 15 mm shaft is the only length that fits the lid; the dial's bore is keyed for the D-shaft and a knurled shaft does not enter it |
| 6 x 6 mm tact switch, 5.0 mm overall height | 4 | |
| 3 mm LED and a 1 kOhm resistor | 1 | on the 3V3 rail: shows the Pi is powered, nothing else |
| perfboard, about 22 x 78 mm | 1 | two 3.2 mm holes at the posts |
| 15-way 1.0 mm FFC, 250 mm, same-side contacts | 1 | the "AUX" cable; its route is 203 mm |
| 15-way 1.0 mm FFC to 2.54 mm breakout board | 2 | one in the strip cavity, one under the name plate |

AUX cable conductors:

| FFC | Signal | Pi header pin |
|---|---|---|
| 1 | GND | 6 |
| 2 | 3V3 | 1 |
| 3 | encoder A | 11 (GPIO17) |
| 4 | encoder B | 13 (GPIO27) |
| 5 | encoder push | 15 (GPIO22) |
| 6 | key 1 | 29 (GPIO5) |
| 7 | key 2 | 31 (GPIO6) |
| 8 | key 3 | 33 (GPIO13) |
| 9 | orange key | 5 (GPIO3) |
| 10 | GND | 9 |
| 11 to 15 | spare | |

All switches close to ground; the Pi's internal pull-ups are used. Nothing on this cable is driven above
3.3 V.

Software interface: stock device-tree overlays only. The lines below are a starting point and have not
been run; check each parameter name against `/boot/firmware/overlays/README` on the installed system.

```
dtoverlay=gpio-shutdown,gpio_pin=3,active_low=1,gpio_pull=up
dtoverlay=rotary-encoder,pin_a=17,pin_b=27,relative_axis=1
dtoverlay=gpio-key,gpio=22,active_low=1,gpio_pull=up,label=dial,keycode=28
dtoverlay=gpio-key,gpio=5,active_low=1,gpio_pull=up,label=key1,keycode=59
dtoverlay=gpio-key,gpio=6,active_low=1,gpio_pull=up,label=key2,keycode=60
dtoverlay=gpio-key,gpio=13,active_low=1,gpio_pull=up,label=key3,keycode=61
```

The encoder then appears as a relative input axis and the keys as ordinary key codes (Enter, F1, F2,
F3 above). What they do is up to the writing software. No media, battery or status function is claimed.

## 5. Display cable

- 15-way, 1.0 mm pitch FFC, 300 mm, the type sold as a Raspberry Pi camera or display cable. The
  designed route is 283 mm from socket to socket. The panel ships with 50 mm and 160 mm cables, which
  are too short for a lid-mounted panel.
- Contact side: predicted same-side (both ends' contacts on the same face), because the route has two
  45 degree folds and each fold turns the cable over. This is a prediction from the route, not a
  measurement. Dry-fit before powering: at each socket the blue stiffener must face the latch.
- The stiffened ends are 15 mm long and cannot go round a bend, so the cable is laid into the hinge
  guide with the cover off. It is never threaded.
- Flexing happens in one place: 27.75 mm of free cable between the guide's lips and the lid clamp.
  Computed smallest radius over the whole travel: 7.16 mm (design limit 5 mm). The computation is an
  elastica model; it is confirmed only by the coupon and by cycling the real hinge.

## 6. USB ports, radio and grounding

- **Keyboard receiver.** The TH40's 2.4 GHz nano receiver lives in the upper socket of the Pi's rear USB stack
  (the one further from the keyboard), behind the side shutter. It stays in with the shutter shut. The model's
  receiver stands 6.5 mm out of the socket; one standing more than about 7 mm out would not clear the shutter,
  so the real one must be measured (`OWNER_MEASUREMENTS.md`). The keyboard also works over its own USB-C
  cable through the divider notch.
- **Wireless adapter.** A Pi 2B has no radio of its own. A nano USB Wi-Fi or Bluetooth adapter, if wanted, takes
  another of the four sockets and has the same 7 mm limit behind a shut shutter. Anything longer means that
  shutter stays open. The case is plastic and does not screen either radio.
- **The other sockets** are for use with their shutter open (a shutter cannot shut on a plug: KNOWN_LIMITATIONS).
- **Grounding.** There is no metal structure to bond, and no exposed metal that is not already part of a bought
  device. Signal ground is the Pi's: the DSI cable carries the panel's ground, the AUX cable carries two ground
  conductors (1 and 10), the bank's ground arrives through the USB lead. No second ground path is added, so
  there is no loop to manage. Printed PETG holds static charge: touch the Pi's USB shells before handling the
  ribbon cables.
- **Protection.** None is added. The Pi 2B's own input polyfuse and the bank's or supply's own protection are
  what there is. The case contains no cell and no charging circuit of its own.

## 7. Tests the owner must run (none has been run)

| # | Test | Pass |
|---|---|---|
| EL1 | Continuity of the internal lead, dock to Pi plug, before first power | each pin to its pin, no shorts |
| EL2 | Bank mode: voltage across the Pi's 5 V and GND header pins (2 and 6) while booting and idle | 4.9 V or more; `vcgencmd get_throttled` returns `0x0` |
| EL3 | Same with the keyboard dongle in and the LCD at full brightness | 4.8 V or more, `0x0` |
| EL4 | Bank does not drop out during 30 minutes idle | Pi still up |
| EL5 | External mode: internal lead parked, supply in; then swap back | both modes boot; nothing warm at the dock |
| EL6 | Pull the cartridge while running (a deliberate dirty power cut) and re-seat it | dock plug and socket re-mate without being guided by hand |
| EL7 | DSI cable dry fit, then first light | image on the panel, touch works |
| EL8 | Open and close the lid 50 times with the system running | no flicker, no touch drop-out |
| EL9 | Orange key: shutdown, then start | clean halt; restart from the key |
| EL10 | Encoder and keys, with `evtest` | every event appears once per action |

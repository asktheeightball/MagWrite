# MW-02 electrical integration

> **Superseded.** This page describes the earlier design. The current build guide is `BUILD_GUIDE.md`; where the two differ, the guide is right.

Status: design complete on paper. Nothing has been printed, assembled, powered or measured. Every check in
section 7 is for the owner to run on the first build; the short list for the whole machine is in `TESTS.md`.

Sources for the figures quoted here are in `research/HARDWARE_LOOKUP.md` (sections 3, 4 and 5).

## 1. What is connected to what

```
                         LID
  +---------------------------------------------------------------+
  |  Waveshare 5" DSI LCD (touch)        control strip              |
  |  [DSI socket, rear]                  encoder  4 keys  1 LED     |
  |        |                                  \     |     /         |
  |        | 15-way FFC "DISPLAY"          perfboard (in the strip) |
  |        |                                     |                  |
  |        |                         15-way FFC "AUX"               |
  +--------|-------------------------------------|------------------+
           |   both cables: taped down inside the lid heel         |
           |   free span 27.75 mm across the hinge axis             |
           |   covered guide in base_rail                           |
  +--------|-------------------------------------|------------------+
  |        |      under the name plate           |                  |
  |   [Pi DSI "DISPLAY" socket]        FFC breakout board           |
  |                                         | 10 wires              |
  |   Raspberry Pi 2 Model B  <---- GPIO header (40 pin)            |
  |   [micro-USB PWR IN] <--- bank lead, through the bay partition  |
  |                                              |                  |
  |                                 plugged by hand at the bank     |
  |                                              |                  |
  |                            power bank in its slide-out tray     |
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
| Bank | the bank lead | default; its right-angle plug stays in the socket inside the POWER/AUX garage |
| External | a 5.1 V supply's micro-USB plug | open the POWER/AUX shutter, pull the bank lead's plug out, hang it on the two prongs on the panel, plug the supply in |

The two sources cannot be connected together because there is one socket and each needs it. That is
the whole of the dual-source design, and it is mechanical.

The bank sits in an open slide-out tray (`bank_carrier`), against the tray's inner end, with its port end toward
the pull. There is no dock and no blind-mating connector: the lead is plugged into the bank by hand. From the
bank's port it makes a U-turn in the 25 mm of tray left free at the pull end, runs back along the tray's rear
wall, leaves through the notch at the tray's inner end and the notch in the bay partition, and ends in the Pi's
micro-USB socket. To take the bank out or charge it: draw the tray out about 45 mm, unplug at the bank, then
draw the tray right out. The lead's end stays in the bay mouth. The bank is charged outside the case.

Figures (Raspberry Pi documentation, quoted in the lookup file):
- supply 5.1 V; recommended supply current for a Pi 2B 1.8 A; typical bare-board draw 350 mA
- the under-voltage warning trips at about 4.63 V
- the LCD takes its power through the DSI ribbon (about 1.2 W by the maker's figures); no separate lead

Budget, not measured: Pi about 1.75 W typical, LCD about 1.2 W, keyboard dongle and LED under 0.3 W.
About 3.3 W, or roughly 0.65 A at 5.1 V. A bank that can hold 5 V at 1.5 A covers it with margin.

Bank requirements (the bank is not chosen yet; see `OWNER_MEASUREMENTS.md`):
- a USB-A or USB-C output giving 5 V at 1.5 A or more
- it must NOT switch itself off at low current. Many banks drop a load under about 60 to 100 mA; the
  Pi draws more than that when running, but check the idle case
- it must fit 140.4 x 60.5 x 21.4 mm (length, width, thickness): the largest envelope the tray gives with
  the lead beside the bank, from the CAD. Its output port must be on an end face
- pass-through charging is not assumed and not used

Lead to obtain (a cable, not mechanical hardware), one only:
- the "bank lead": the bank's output plug (USB-A or USB-C, to suit the bank) to a right-angle micro-USB
  plug, 200 to 250 mm, rated 2 A, thin and flexible (`BOM.csv` item C02). The micro-USB end has to pass an
  8.6 x 16 mm window on its way to the Pi (`ASSEMBLY.md` step 7), so choose a small plug.

## 3. Shutdown and start

The orange key in the control strip is wired to GPIO3 (physical pin 5) and ground.
- Running: a press asks the system to shut down cleanly (stock `gpio-shutdown` overlay).
- Halted but still powered: a press on GPIO3 starts the Pi again. This is a property of that pin.
- Power is removed by unplugging the lead at the bank, with the tray drawn out 45 mm (bank mode), or by
  pulling the supply (external mode), after the green activity LED has stopped. The case has no power switch.

If the control electronics are not fitted, shut down from the keyboard as usual. Nothing else in the
case depends on them.

## 4. Control strip

The control electronics are fitted as standard (owner's decision, 2026-12-01): a jog dial with push, three keys, the
orange power key and one LED. What the dial and the three keys do is decided in software and is not settled yet;
the wiring below gives the Pi every control as a stock input device. Parts:

| Part | Qty | Note |
|---|---|---|
| EC11 rotary encoder with push switch, 15 mm D-shaft ("half shaft": 6 mm round with a flat, 4.5 mm across) | 1 | the 15 mm shaft is the only length that fits the lid; the dial's bore is keyed for the D-shaft and a knurled shaft does not enter it |
| 6 x 6 mm tact switch, 5.0 mm overall height | 4 | |
| 3 mm LED and a 1 kOhm resistor | 1 | on the 3V3 rail: shows the Pi is powered, nothing else |
| perfboard, about 22 x 78 mm | 1 | two 3.2 mm holes at the posts |
| 15-way 1.0 mm FFC, 250 mm, same-side contacts | 1 | the "AUX" cable; its route is 188 mm |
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
  designed route is 281 mm from socket to socket (`tables/CABLE.md`). The panel ships with 50 mm and 160 mm cables, which
  are too short for a lid-mounted panel.
- Contact side: predicted same-side (both ends' contacts on the same face), because the route has two
  45 degree folds and each fold turns the cable over. This is a prediction from the route, not a
  measurement. Dry-fit before powering: at each socket the blue stiffener must face the latch.
- The stiffened ends are 15 mm long and cannot go round a bend, so the cable is laid into the hinge
  guide with the cover off. It is never threaded.
- Flexing happens in one place: 27.75 mm of free cable between the guide's lips and the lid clamp.
  Computed smallest radius over the whole travel: 7.16 mm (design limit 5 mm). The computation is an
  elastica model; it is confirmed only by test piece T1 (`TESTS.md`) and by cycling the real hinge.

## 6. USB ports, radio and grounding

- **Keyboard receiver.** The TH40's 2.4 GHz nano receiver lives in the upper socket of the Pi's rear USB stack
  (the one further from the keyboard), behind the side shutter. It stays in with the shutter shut. The model's
  receiver stands 6.5 mm out of the socket; one standing more than about 7 mm out would not clear the shutter,
  so the real one must be measured (`OWNER_MEASUREMENTS.md`). The keyboard also works over its own USB-C
  cable through the divider notch.
- **Wireless adapter.** A Pi 2B has no radio of its own. A nano USB Wi-Fi or Bluetooth adapter, if wanted, takes
  another of the four sockets and has the same 7 mm limit behind a shut shutter. Anything longer means that
  shutter stays open. The case is plastic and does not screen either radio.
- **The other sockets** are for use with their shutter open. A shutter cannot shut on a plug.
- **Grounding.** There is no metal structure to bond, and no exposed metal that is not already part of a bought
  device. Signal ground is the Pi's: the DSI cable carries the panel's ground, the AUX cable carries two ground
  conductors (1 and 10), the bank's ground arrives through the bank lead. No second ground path is added, so
  there is no loop to manage. Printed plastic (the case is PLA) holds static charge: touch the Pi's USB shells before handling the
  ribbon cables.
- **Protection.** None is added. The Pi 2B's own input polyfuse and the bank's or supply's own protection are
  what there is. The case contains no cell and no charging circuit of its own.

## 7. Tests the owner must run (none has been run)

| # | Test | Pass |
|---|---|---|
| EL1 | Bank lead on the bench before it goes in the case: Pi and display running from the candidate bank (`TESTS.md` row 11) | boots; the bank stays on |
| EL2 | Bank mode: voltage across the Pi's 5 V and GND header pins (2 and 6) while booting and idle | 4.9 V or more; `vcgencmd get_throttled` returns `0x0` |
| EL3 | Same with the keyboard dongle in and the LCD at full brightness | 4.8 V or more, `0x0` |
| EL4 | Bank does not drop out during 30 minutes idle | Pi still up |
| EL5 | External mode: bank lead parked on its prongs, supply in; then swap back | both modes boot; the parked plug stays on its prongs |
| EL6 | Shut down, draw the tray 45 mm, unplug at the bank, take the tray out, refit and replug (`TESTS.md` row 8) | plug reachable with two fingers; the lead is not trapped or pulled tight; the tray clicks home; the Pi boots |
| EL7 | DSI cable dry fit, then first light | image on the panel, touch works |
| EL8 | Open and close the lid 50 times with the system running | no flicker, no touch drop-out |
| EL9 | Orange key: shutdown, then start | clean halt; restart from the key |
| EL10 | Encoder and keys, with `evtest` | every event appears once per action |

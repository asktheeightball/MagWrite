# MW-02 owner test plan

Everything physical that stands between this CAD and a working machine, in the order to do it. None of it has
been done. Record each result here or in a copy; a release gate (`RELEASE_GATES.md`) passes only on recorded
results.

Order: 1 measure (`OWNER_MEASUREMENTS.md`) and enter the numbers, 2 print and pass the coupons (`COUPONS.md`),
3 print the enclosure, 4 the tests below.

## 1. Print tolerances (on the first enclosure parts)
| # | Test | Pass |
|---|---|---|
| P1 | Base assembled across the seam: overall width | 296.0 +/- 0.6 mm |
| P2 | Keyboard pocket, inside | 260.0 x 99.0, each +/- 0.4 mm |
| P3 | Hinge axis height above the desk at both ends | equal within 0.4 mm |
| P4 | Colour changes on the base | graphite to orange at 6.0 mm, orange to ivory at 8.0 mm, each within one layer |
| P5 | Weigh every printed part | record; enter as `manufacturing/slicer_weights.json` style data or adjust `rho_print` |

## 2. Hardware fit
These are FIT1 to FIT7. (F1 to F5 are coupon F's tests, E1 to E5 coupon E's: `COUPONS.md`.)

| # | Test | Pass |
|---|---|---|
| FIT1 | Pi on its standoffs with both I/O panels in | every connector centred in its opening within 0.5 mm |
| FIT2 | `deck_pi` lowered | all four pegs enter the Pi's holes; the board cannot lift |
| FIT3 | LCD on its bars in the lid | glass 0.2 to 0.5 mm behind the bezel's inner lip; no contact with the bezel |
| FIT4 | Lid shut on the installed keyboard | closes onto the clasp without force; a sheet of paper laid on the keycaps is not gripped |
| FIT5 | R4 in its insert, door shut; then the Echo Mini | door latches; player does not rattle |
| FIT6 | Cartridge with the chosen bank | slides in, clicks, the dock mates without being guided |
| FIT7 | Every native plug, both shutters open | as coupon tests H1, H2, now on both faces |

## 3. Mechanisms
| # | Test | Pass |
|---|---|---|
| M1 | Hinge: repeat coupon tests A1, A2, A4 on the machine (two pawls: double the torque window) | 0.36 to 1.0 N.m; clicks at shut, 70, 85, 100, 115; rests on the stop |
| M2 | Hinge after a week of use | A1 at least 90 % of the first reading |
| M3 | Lid swung 50 times with the display running | no flicker, no touch drop-out (also test EL8) |
| M4 | Stabilizer: repeat C1, C2 | as the coupon |
| M5 | Interlock: bar stowed, try to open each keyboard latch | each stops before the keyboard is free |
| M6 | Interlock: a latch open, try to stow the bar | it will not go home |
| M7 | Keyboard retention: latches shut, lid shut, turn the machine upside down and shake | keyboard does not move; no key is pressed |
| M8 | Door retention: R4 in, door latched, shake the open lid face-down over a cushion | door stays shut |
| M9 | Cartridge retention: stand the machine on its left end, cartridge uppermost, then on its right end | cartridge does not slide out; 3 to 15 N to draw it |
| M10 | Shutters: 50 cycles each | still click; cannot be lifted out |
| M11 | Clasp: close and open 50 times | still snaps; no white marks on the strap |

## 4. Stability
Use a luggage scale hooked on the middle of the lid's top edge. Lid on its stop unless stated. Compare with
`docs/tables/STABILITY.md`.

| # | Configuration | Action | Pass |
|---|---|---|---|
| S1 | keyboard in, R4, bank, bar stowed | let go | stands; does not rock |
| S2 | same | pull straight back, slowly | record the force at which the front feet lift or the machine slides |
| S3 | same, bar out | pull back | slides before it tips |
| S4 | keyboard OUT, bar out (the only way the keyboard can be out) | let go, then pull back | stands; record the force |
| S5 | keyboard out, bank out, bar out | let go, then pull back | stands; record the force |
| S6 | keyboard in, bar stowed | press each corner of the touchscreen firmly, as in use | does not tip. If it does, the rule becomes: bar out whenever the lid is open |
| S7 | as S1 | push the lid's top corner sideways | slides before it tips |

Computed figures to compare with (R4 in, lid on its stop; from `validation.json`):

<!-- gen:s_computed -->
| Test | Configuration | Front feet lift at (pull at the lid's top edge) | Slides at |
|---|---|---|---|
| S2 | keyboard in, 220 g bank, bar stowed | 4.0 N | 5.7 N |
| S3 | same, bar out | 10.1 N | 5.7 N |
| S4 | keyboard out, 220 g bank, bar out | 5.6 N | 4.5 N |
| S5 | keyboard out, no bank, bar out | 4.5 N | 3.9 N |
<!-- /gen:s_computed -->

They use the masses of ENGINEERING_REVIEW section 10 and a desk friction of 0.25. They are for comparison, not
acceptance. Acceptance is S1, S4, S5 and S6.

## 5. Electrical
Tests EL1 to EL10 in `ELECTRICAL.md` (section 7), in that order. Add:

| # | Test | Pass |
|---|---|---|
| EL11 | Startup current and steady current, with a USB meter between bank and dock | record; steady under 1.0 A |
| EL12 | Runtime from a full bank, screen on, typing | record hours |
| EL13 | Bank's own low-load cut-off: Pi idle, screen off, 30 minutes | bank still on |

## 6. Thermal
Nothing has been measured, and two limits are not known: the R4's and the chosen bank's permitted case
temperatures (no maker figure was found). Those rows have a stop rule, not a pass mark.

Ambient: record it; run at 20 to 26 degC. Sensors: the Pi's own (`vcgencmd measure_temp`, `vcgencmd
get_throttled`, logged every 10 s); a thermocouple or probe thermometer for surfaces; the back of a finger for
"too hot to hold".

| # | Configuration | Load | Duration | Measure | Pass / stop |
|---|---|---|---|---|---|
| T1 | lid open on its stop, desk | `stress-ng --cpu 4` (or four `yes > /dev/null`), LCD full brightness | 30 min | SoC; air under `deck_pi` through a vent slot; underside of `deck_pi` above the SoC | SoC settles below 80 degC and `get_throttled` stays `0x0`. The Pi throttles from 80 and its limit is 85 (Raspberry Pi documentation) |
| T2 | same | normal writing use | 2 h | same | SoC below 70 degC |
| T3 | lid SHUT, powered, idle (forgotten on) | idle | 1 h | SoC; lid surface over the LCD | SoC below 80 degC; no printed surface above 50 degC |
| T4 | R4 playing, door shut, lid open | continuous playback at normal volume, the R4's Class A setting on if it has one | 2 h | R4 back through the lid grille; door window; R4's own battery warning | STOP if any surface passes 45 degC or the player warns. Limit unresolved: no maker figure |
| T5 | Echo Mini, same | same | 2 h | same | same stop rule |
| T6 | bank discharging into the running system, cartridge in | T1's load | until the bank is at half | bank surface (draw the cartridge 20 mm and touch) | STOP at 45 degC. Limit unresolved until a bank is chosen: use its data sheet |
| T7 | after T1 | - | - | hinge barrels, pawls, rear rail by touch | not warm: these carry load and PETG creeps faster warm |

For printed PETG the working rule used in this project is 50 degC on any loaded part: makers' data sheets put
its heat deflection temperature near 68 to 70 degC at low stress, and a loaded part creeps well below that.
That rule is an engineering judgement, not a tested limit.

If T1 fails: the path is floor slots, across the Pi, up through the deck slots, out between deck and lid.
Remedies in order: a stick-on heatsink on the SoC (14 mm of room above it), wider deck slots (registry), a 5 V
fan is not provided for.

## 7. What each result changes
| Result | Changes |
|---|---|
| P1, P2 out | slicer shrink compensation; reprint |
| FIT1 out | `pi_*_over`, `pi_sd_y`; reprint the I/O panels only |
| FIT3 out | `lcd_stack`, `lcd_pillar`; reprint the two carrier bars only |
| FIT4 fails | `kb_h`; the lid's fascia depth |
| M1 out | `det_t`; reprint the two pawls |
| S6 fails | operating rule (bar out with lid open), recorded in START_HERE and on the name plate label |
| T1 fails | heatsink, then deck slot area |

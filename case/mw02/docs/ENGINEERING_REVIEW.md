# MW-02 engineering review

Work package WP-MW02-001. This is the engineering record for the release candidate: what each mechanism is, the
numbers behind it, and what was and was not checked. `REVIEW.md` in the parent folder is the Option 3 baseline's
own log and is kept only as history.

Every number here is computed from the CAD or from the registry. Nothing was measured, printed or powered.
Generated tables: `docs/tables/`. Analysis output: `validation.json`. Kernel evidence: `evidence/`.

## 1. What changed, and what did not
Unchanged from Option 3: the silhouette; width 296 and depth 183 of the body; lid thickness 29; LCD on the left,
control strip in the middle, audio bay on the right with the R4 upright; the keyboard pocket; the Pi's place and
orientation; DATA / NETWORK on the left face and POWER / AUX on the rear, behind sliding shutters; the cartridge
drawn from the right-hand end; the slide-out rear bar; the colours.

Changed, all mechanical: every joint now has fasteners; the hinge holds by printed detents and a designed
stop; the stabilizer runs on printed T rails; the display cable has a real path; the audio door has a hinge, a
latch and a replaceable window; the keyboard is latched and interlocked with the bar; the shutters are captive
with stops and detents; the cartridge blind-mates; the control strip has real parts behind it. Exterior
differences are listed at the foot of `DECISIONS.md`.

By the owner's rule (DECISIONS E00) the case is printed, and the only mechanical hardware bought is M3 and M5
screws and nuts: 81 M3 screws, 19 M3 hex nuts, two M5 x 25 with nyloc nuts.

## 2. Structure and load path
Lid weight and any push on the lid go: lid shell, to the two hinge ears (each pinned in its pocket by two M3
screws in shear) and the M5 pivots, to the two towers that are part of the base halves, to the base floor, to
the two front feet and the rear bar.

At the stop the path is shorter: the stop rib on the lid's spine and right barrel bears on `base_rail`, which
sits on the solid rear wall there. `base_rail` also ties the base halves across the top rear; the keel ties
them underneath; so the seam at X = 148 is bridged top and bottom. The lid's two halves are tied by two tabs at
the back and by the spine, which is screwed to both.

Joint types, sizes and positions: `docs/tables/FASTENERS.md`. Loads on screws are small everywhere except the
ear screws (shear, shared with the pocket walls) and the pivots.

<!-- gen:stop -->
| Stop load case | Value |
|---|---|
| Lid on the stop, R4 in, plus a 20 N push at its top edge (lever 176 mm) | 3.92 N.m about the hinge |
| Force on the stop rib (6.25 mm from the axis) | 627 N |
| Bearing stress, rib on `base_rail` (353 mm2) | 1.8 MPa |
| Bearing stress, pivots in the two ear bores | 10.6 MPa |
| Printed PETG strength used (estimate) | 34 MPa |
<!-- /gen:stop -->

No finite-element model was made; these are bearing stresses, and local stress at the rib's root is higher.
Coupon A4 loads a real rib to the same pressure and then to twice it.

## 3. Hinge
The Option 3 hinge clamped printed faces with a screw and relied on friction. A printed clamp relaxes; the
earlier draft of this work added disc springs to take that up; the owner's rule removed them. So the hinge no
longer holds by friction.

- Pivots: M5 x 25 button screws through tower, ear and tower into captive nyloc nuts. Tightened for a light
  drag only.
- Detents: one printed pawl per side in a pocket in `base_rail`, its tip under one ring of the ribbed barrel.
  Notches at shut, 70, 85, 100 and 115 degrees. In a notch the pawl is straight and unloaded.
- Stop: at 115 degrees, where gravity also holds the lid back.

<!-- gen:hinge -->
| Quantity (R4 in the lid, the heavier case) | Value |
|---|---|
| Lid mass | 951 g (Echo Mini 800 g, empty 699 g) |
| Lid centre of gravity from the hinge axis | 89.8 mm |
| Gravity torque: shut / 70 / 85 / 100 / on the stop | -0.84 / -0.24 / -0.03 / +0.19 / +0.39 N.m (negative closes) |
| Pawl: finger 18 x 8 x 3.2 mm, lift 0.5 mm, flanks 60 degrees | stiffness 20 N/mm, tip force 10 N |
| Holding torque, both pawls, friction 0.25 | 0.57 N.m |
| Holding torque across friction 0.15 to 0.4 and modulus 1500 to 2200 MPa | 0.34 to 1.37 N.m |
| Safety over gravity at 70 and at 100 degrees | 2.3 and 3.0 (1.4 and 1.8 at the low end of both ranges); 1.5 is asked for |
| To open from shut | 1.40 N.m: 8.0 N at the lid's front edge |
| Pawl bending stress while between notches | 13 MPa (0.74 % strain); zero when parked |
<!-- /gen:hinge -->

What this does not give: any angle between the notches, and any certainty about the force. The holding torque
depends on friction on a 60 degree flank, and friction of printed PETG on itself is not known within a factor
of two. That is why the pawl is a separate ten-minute part and why coupon A exists.

The pawl on the left sits on a stretch of `base_rail` that spans the POWER / AUX garage (about 125 mm between
supports). Unsupported, the rail would give about 0.1 mm there under the tip load, a fifth of the lift. A 3 mm
partition across the garage now stands under that spot, through the garage's 1 mm roof. The roof is thin, so
the left detent may still be a little softer than the right; coupon A is cut from the right side and does not
show this, test M1 does.

The pivot screws' drag, for the record: four friction faces at a mean radius of 5.8 mm give 0.0058 N.m per
newton of clamp at friction 0.25. It is not counted on.

## 4. Stabilizer
Each rail is a printed T: web 12.7 x 4.6, flange 17.7 x 1.6, 6.2 deep, I = 292 mm4, least section modulus
88 mm3. Deployed, the bar's centre is 59 mm behind the edge of the slot roof, where the rail bears up on the
base; 75 mm of flange stays inside, held up by the gibs.

Load case: the machine on the point of tipping backward, all of its weight on the bar, shared by two rails.

<!-- gen:stabilizer -->
| Quantity | Heaviest (R4, keyboard in, 220 g bank: 2.32 kg) | Lightest that can occur (R4, keyboard out, no bank: 1.60 kg) |
|---|---|---|
| Load per rail | 11.4 N | 7.8 N |
| Bending stress | 7.6 MPa | 5.3 MPa |
| Safety on 34 MPa | 4.5 | 6.5 |
| Bar deflection, with guide play | 3.7 mm | 2.6 mm |
| Shear stress | 0.3 MPa | 0.2 MPa |
| Reaction on the slot roof / on the gibs | 20 N / 9 N | 14 N / 6 N |
| Bearing on the roof (over about 3 mm of flange length) | 0.4 MPa | 0.3 MPa |
| If one rail took everything: stress / deflection | 15.3 MPa / 6.8 mm | 10.5 MPa / 4.7 mm |

The foot gap is 5 mm. With both rails sharing, the bar carries the machine before the base's rear edge can reach the desk (3.7 mm against 5). If the heaviest machine tips diagonally so that one rail takes it all, the computed 6.8 mm exceeds the gap: the rear corner of the base touches first and the bar carries the rest. Nothing breaks, but the support line is then the base's corner.
<!-- /gen:stabilizer -->

Lateral margins are large (section 5), so the one-rail case is a corner case.

The result scales inversely with the modulus, which is an estimate (1800 MPa). Coupon C3 measures it.

Retention: a lug on each rail meets the front of its inner gib at 55 mm. A sprung finger in the inner gib
(2.0 mm thick, 14 mm to its bump) clicks into a notch in the rail at stowed and at deployed. Its bump has a 45
degree front flank and a 60 degree rear flank.

<!-- gen:stab_detent -->
Computed 8 N to pull the bar out of stowed and 17 N to push it back from deployed (both rails; friction 0.25; 12 to 34 N across the friction range). The largest force the desk can put on the bar is its friction times the machine's weight, about 5.7 N, so the detent holds the bar out with a margin of about 3.0 (2.2 at the low end).
<!-- /gen:stab_detent -->

## 5. Stability
`docs/tables/STABILITY.md` has every row. The support polygon is the hull of the two 14 mm front feet and
the bar's underside. Lid on its stop, R4 in:

<!-- gen:stability -->
| Configuration | Mass | Rear margin | Tips back at (lid top / screen centre) | Slides at |
|---|---|---|---|---|
| keyboard in, 220 g bank, bar stowed | 2.32 kg | 36 mm | 4.0 N / 5.5 N | 5.7 N |
| keyboard in, 220 g bank, bar out | 2.32 kg | 90 mm | 10.1 N / 14.0 N | 5.7 N |
| keyboard in, no bank, bar stowed | 2.10 kg | 35 mm | 3.5 N / 4.9 N | 5.1 N |
| keyboard out, 220 g bank, bar out | 1.82 kg | 64 mm | 5.6 N / 7.8 N | 4.5 N |
| keyboard out, no bank, bar out | 1.60 kg | 58 mm | 4.5 N / 6.3 N | 3.9 N |
| keyboard out, no bank, bar stowed (prevented by the interlock) | 1.60 kg | 5 mm | 0.3 N / 0.5 N | 3.9 N |

Reading it:
- Every configuration stands (144 rows). With the bar out, the machine slides before it tips in 18 of the 18 open-lid rows when pushed at the lid's top edge.
- With the keyboard in and the bar stowed it stands with 35 to 45 mm in hand, but a push of 3.5 to 4.5 N at the lid's top edge tips it before it slides. A firm touch on the screen (1 to 2 N, assumed) acts at the screen's centre, where it takes 4.9 N or more. A hand leaning on the lid tips it.
- With the keyboard out and the bar stowed there is 4.6 to 17 mm in hand and as little as 0.3 N tips it. That state cannot be reached: the latches will not release with the bar stowed.
- Sideways margins exceed 125 mm in every row. Opening the audio door moves the centre of gravity by 0.8 mm at most.
- If a warped bar touches on its front edge rather than its rear, every rear margin is 8 mm smaller.
<!-- /gen:stability -->

The masses are those of section 10 (its last line says where the printed weights come from) and the desk
friction is 0.25, an assumption for printed PETG feet. Tests S1 to S7 compare the real machine. See
KNOWN_LIMITATIONS 1 and 3 for what this means in use.

## 6. Display cable
Route and lengths: `docs/tables/CABLE.md`. The idea that makes it work is in DECISIONS E05: the guide ends on
the hinge axis.

| Quantity | Value |
|---|---|
| Guide exit direction / lid clamp direction (lid shut) | 116.5 / 174 degrees from rear toward up |
| Axis to lid clamp | 26 mm; free cable 27.75 mm |
| Smallest radius of the flexing span over 0 to 115 degrees | 7.16 mm, at both ends of travel |
| Design limit | 5 mm (an assumption: no maker publishes one for repeated flexing) |
| Static bend inside the guide | radius 6 mm |
| Slot | 1.6 mm for two cables of 0.3 mm |
| Display cable | 300 mm, route 283 mm; auxiliary cable 250 mm, route 203 mm |

The span was solved as an elastica (large-deflection beam, clamped both ends) every 2.5 degrees, following both
shapes the cable can take in mid-travel, where it has 1.75 mm of slack. The chamber in the lid heel is 12 mm
high against the 9 mm the span sweeps. The kernel checked the span's stand-in against lid, chamber, guide and
cover at 0, 30, 60, 90 and 115 degrees.

Strain relief: at the lid, a 5 degree wedge pushed in from the display cavity (self-locking down to a friction
of 0.09); at the base, a rib under the name plate pressing the pair onto the deck. Both are drawn line-to-line
on a 0.6 mm pair; coupon test B2 pulls on them.

## 7. Other mechanisms, briefly
- **Audio door.** 4 mm frame, front lip, four corner straps, printed window (bowed in at 0.9 % strain), three
  lid knuckles and two door knuckles on a 1.75 mm filament pin, sliding latch on two 32 mm flexure arms (0.73 %
  strain at 2.5 mm travel). Opens 90 degrees.
- **Inserts.** Open cradles for the R4 and the Echo Mini, hooked by two lugs and a sprung tab; printed straps
  and window pads steady the player. An insert tips out about its lugs (10.8 degrees to clear the lid's face;
  the tapered end face and the sockets allow 12) and is then drawn off them.
- **Keyboard.** Two quarter-turn latches over the case border; release at 41 degrees, blocked at 31 by the
  stowed rail.
- **Shutters.** Captive under 2 mm track plates on four screws each; 61 and 57 mm of travel between the ends of
  the thumb slots; ramped detent bumps on sprung strips 1.2 mm thick that print flat (about 0.8 N and 15 MPa when
  sprung 0.5 mm; DECISIONS E09).
- **Cartridge.** Slides 174 mm out of the right end; USB-A plug in a printed dock meets a socket in the
  cartridge; floor bump and sprung tab.
- **Pi.** On four standoffs, under four deck posts with pegs through its holes; no screws.
- **Control strip.** Encoder on a carrier with the dial keyed to its D-shaft, four keys on tact switches, LED,
  board on two posts; or two optional printed parts in their place (DECISIONS E11).

## 8. Power bank
The cartridge takes a bank up to **125.9 x 64.5 x 21.4 mm** with 14 mm left at its port end for the lead. The
dock is USB-A. Candidates, from makers' pages (`research/HARDWARE_LOOKUP.md` section 11); none has been bought
or tested:

| Bank | Size (mm) | Mass | Output | Fits | Unknowns |
|---|---|---|---|---|---|
| Nitecore NB10000 Gen3 (discontinued) | 122.0 x 59.2 x 10.6 | 150 g | 2 x USB-C, 5 V 3 A | Yes, 3.9 mm to spare in length | USB-C only: needs a C-to-A lead; low-current behaviour not published |
| Nitecore NB10000 Gen4 | 116 x 46.8 x 14.5 | 143 g | 2 x USB-C, 5 V 3 A; an "Eco" 5 V 1 A mode | Yes | as above; hibernates "after a while" with no stated threshold |
| Nitecore Carbo 10000 (first generation) | 124 x 59 x 11.5 | 157 g | 20 W max | Yes, 1.9 mm to spare | retailer data only |
| Nitecore Carbo 10000 Gen2 | 126.5 x 48.0 x 15.8 | 170 g | 2 x USB-C, 5 V 3 A | No: 0.6 mm too long | |
| Anker 313 / PowerCore Slim 10K | about 149 x 68 x 14 | 213 g | USB-A 2.4 A, trickle mode | No: too long and too wide | |
| INIU B41 | about 133 x 70 x 14 | 198 g | 5 V 3 A | No | |
| Anker Nano 10K 30 W | 104 x 52.3 x 26 | 215 g | USB-C | No: too thick | |
| Xiaomi UltraThin Magnetic 5000 | 98.5 x 71.5 x 6 | 98 g | USB-C 5 V 3 A | No: too wide | |

What a bank must do here, beyond fitting: give 5 V at 1.5 A from a port that reaches the dock; start supplying
when the cartridge is pushed in, without a button press (the button cannot be reached in the bay); and not
switch off at the Pi's idle current. No maker publishes that threshold. Tests EL2 to EL6 and EL13 decide. The three
that fit are 143 to 157 g, lighter than the 220 g placeholder: the "light bank" rows of the stability table
(110 g) bracket them from below.

## 9. Cooling
Geometry only. No flow or temperature was computed or measured.

| Path | Free area |
|---|---|
| In: eight slots in the base floor under the Pi (the 5 mm feet keep them off the desk) | 1056 mm2 |
| Up: ten slots in `deck_pi` over the Pi | 1320 mm2 |
| Out: the gap between deck and open lid; with the lid shut, the 2 mm gap round the keyboard | open |
| Display cavity: four slots in the strip, four in the lid back | 144 mm2 each |
| Audio bay: lid grille slots over the bay, door gap, open-backed insert | grille as Option 3 |

Heat sources: Pi about 1.8 W typical; LCD about 1.2 W; the R4 by its own battery and amplifier; the bank's
converter. The Pi's limits are published (throttle from 80 degC, limit 85). No limit was found for the R4 or
for any candidate bank; those are marked unresolved in the test plan rather than guessed. For printed PETG the
project works to 50 degC on loaded parts, an engineering judgement.

Closed-lid running is not a use case, but it will happen (test T3). The hinge parts are 60 mm from the Pi and
on the far side of `base_rail`; they are not in the air path.

## 10. Mass and envelope
From the kernel's volumes and boxes (`PARTS.csv`, `validation.json`). A printed part's mass is the slicer's
filament weight for that part on this revision (walls, infill, no supports); where a part has not been sliced it
is volume times 0.70 g/cm3. The line under the table says which applies. A scale will replace both.

<!-- gen:mass -->
| | This revision | Option 3 baseline (its own, hand-transcribed analysis) |
|---|---|---|
| Width x depth, body | 296.0 x 183.0 | 296.0 x 183.0 |
| Box, shut, with feet, clasp screws and shutter grip | 296.4 x 185.0 x 74.0 | height 73 |
| As carried: R4, keyboard, 220 g bank | 2.32 kg | 2.10 kg |
| As carried: Echo Mini, keyboard, 220 g bank | 2.17 kg | not reported |
| Case and electronics only: no player, no keyboard, no bank | 1.34 kg | not reported |
| Printed parts (R4 insert) | 1.03 kg | 0.91 kg |
| Screws and nuts | 84 g | none modelled |
| Lid with R4 | 951 g | 889 g |
| Gravity torque shut / on the stop | 0.84 / 0.39 N.m | 0.79 / 0.37 N.m |
| Bodies / print files / fasteners | 205 / 59 / 88 | 87 / 38 / 0 |

Mass basis: slicer filament weight, part only, for 59 print files (0.20 mm layers, 4 walls, 25 % gyroid, PETG); no printed part is on the density estimate. Heaviest printed bodies: `lid_display` 226 g, `base` 144 g, `lid_audio` 140 g, `base_plinth` 130 g, `insert_echo` 46 g.
<!-- /gen:mass -->

Open envelope (N01), from the kernel's bounding boxes of every body in each state (`chk_envelope`), feet on
the desk:

<!-- gen:envelope -->
| State | Width x depth x height (mm) |
|---|---|
| Shut | 296.4 x 185.0 x 74.0 |
| Open on the stop (115 degrees), bar stowed | 296.4 x 265.5 x 227.2 |
| Open on the stop, bar out | 296.4 x 265.5 x 227.2 |
| Open, audio door open 90 degrees | 296.4 x 265.5 x 246.9 |
<!-- /gen:envelope -->

The lid's top edge overhangs the rear of the base by 82 mm when open; the deployed bar (55 mm) stays inside
that. The Option 3 log gave 214 mm for the open height from a single reference point; the true box is 227.

## 11. Validation
One geometry revision throughout (named in `START_HERE.md`). `states.py` writes the check scripts from the
built body list; the kernel runs them; `evidence.py` stores each raw reply with the revision and judges it.

Interference rules. Every overlap the kernel reports must match one of these or the check fails:

| Rule | What it allows | Why it is intended |
|---|---|---|
| thread forming | a type P screw and the part it threads into, up to the thread's own volume | the screw is drawn at 3.0 mm in a 2.7 mm pilot hole |
| detent in transit | a named detent bump and its partner, a few mm3, only in states flagged as between detents | the model does not bend the finger |
| designed stop | lid spine or right barrel and `base_rail`, only past `open_angle` | the over-travel check drives the stop in on purpose |
| interlock demonstration | keyboard blocker and rail, only in the check that drives one into the other | shows the interlock blocks |
| switch travel | a key cap and its switch's plunger, only in the keys-pressed check | the stand-in for the switch does not move |

Checks and results are counted in `evidence/checks.json` and `evidence/clearances.json` and summarised in
`START_HERE.md`. What was not checked in the kernel, and why:
- the door latch's bolt travel and the front clasp: both bend, so a rigid-body move would report the bend as a
  collision. Their strains are computed; coupon F and test M11 try them
- continuous sweeps: the lid is sampled every 5 degrees and 1 past the stop, the door every 10, slides in four
  to eight steps, a player lifted out of its insert every 6 mm, an insert tipped out of the bay every 3 degrees
  to 12, then drawn off its lugs and lifted away. The tab at the insert's far end is taken as pressed: the model
  does not bend it. The parts that pass close to each other during those motions are concentric (barrel in its
  seat, door in its recess) or prismatic (rails, shutters, cartridge), so the gap does not vary between samples
- plugs for the players and for the keyboard: not modelled

### What may be done with cables in
| Operation | With native cables plugged in |
|---|---|
| Open and close the lid | Yes |
| Deploy and stow the bar | Yes (rear cables lie over it) |
| Close a shutter | No: it stops on the plug. Shutters stay open while their sockets are in use |
| Draw the cartridge | Yes |
| Remove the keyboard | Yes |

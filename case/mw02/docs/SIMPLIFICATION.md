# MW-02 simplification record (WP-MW02-002)

What was audited, what was decided for each part, fastener and mechanism, and what the numbers were before and after.
The earlier engineering revision is kept whole at the git tag `mw02-wp001-baseline` (geometry revision `05d2636b0e`).

The approved Option 3 shape, proportions and component arrangement are unchanged. The simplification itself left width,
depth, closed height and lid thickness the same to the tenth of a millimetre; the owner's measurements of the real
keyboard then made the case 4 mm deeper and 6 mm taller (296 x 187 x 80 mm shut, was 296 x 185 x 74). Lid thickness
and width are unchanged. The colours did change, at the owner's request
on 2026-12-01: the case is now all ivory with orange accents, and it is printed in PLA instead of PETG.

## Before and after

| | Before (WP-001) | After (this revision) | Note |
|---|---|---|---|
| Print files in the assembly | 59 | 47 (46 if only one player insert is printed) | the 2 optional control-strip dummy parts of WP-001 are also gone: the electronics are fitted as standard |
| Printed bodies | 61 | 49 | the base is one ivory part with an orange stripe from 6 to 8 mm and prints as two halves |
| Screws | 87 (81 M3, 2 M5, 4 M2.5) | 68 (66 M3, 2 M5) | no M2.5 left |
| Nuts | 21 (19 M3 hex, 2 M5 nyloc) | 15 (13 M3 hex, 2 M5 nyloc) | |
| Heat-set inserts | 0 | 18 | allowed by the owner on 2026-12-01; only on joints opened in service (bezels, name plate, cable cover, control board, pawls, track plates). The other 35 M3 screws still cut their own thread |
| Bought mechanical parts other than screws, nuts and inserts | 0 | 0 | |
| Bought cable parts for the bank | 2 (USB-A lead, USB-A extension) | 1 (one short lead) | |
| Interlocks | 1 (keyboard to stabilizer) | 0 | replaced by a rule of use |
| Material | PETG | PLA (Bambu PLA Basic) | owner's decision, 2026-12-01. Because the material changed too, the weights and times in the next three rows are not like for like |
| Filament, all print files, with supports | 1.13 kg (PETG) | 1.22 kg (PLA, and the case is now 6 mm taller and 4 mm deeper for the measured keyboard) | Bambu Studio, 0.20 mm, 4 walls, 25 % gyroid in both. Not like for like: the material changed as well as the parts |
| Print time, every file printed alone | 44 h (PETG) | 37 h (PLA) | same settings; not like for like |
| As carried (R4, keyboard, bank) | 2.32 kg with a 220 g placeholder bank (PETG) | 2.33 kg with a 150 g placeholder bank (PLA) | the bank placeholder changed to a real model class and the material changed, so this is not like for like either |
| Test pieces before the enclosure | 40 pieces in 7 coupons | 14 pieces in 3 tests, 6 of them production parts that are used afterwards | 215 g, about 8 h in PLA |
| Checks asked of the owner | 40 on the coupons, 50 on the machine | 12 on the test pieces, 12 on the machine | `TESTS.md` |
| Owner measurements asked for | 46 rows | 17 items (A to Q) | 7 dimensions now come from the makers' own CAD |
| Documents to read | 16 | 9 | `START_HERE.md` lists them |
| Kernel checks on this revision | 114 interference, 20 clearance, all passed | 112 interference, 20 clearance, all passed | the two interlock checks went with the interlock |

## Audit: every mechanism

| Mechanism | Decision | What was done | Why |
|---|---|---|---|
| Main hinge: M5 pivots, two printed click pawls, stop rib | **Retain** | Nothing changed | Looked for a simpler proven printable hinge first (`REFERENCES.md`). Clamped plastic friction is the common hobby answer and the sources that discuss it report loss of preload; the one build with a lid this heavy bought its hinges. A face-tooth (rosette) joint holds positively but must be slackened to move the lid. A pawl that clicks into a notch is the positive-engagement version that works one-handed, is unloaded when parked, and is a ten minute reprint. Past about 87 degrees the lid's own weight holds it open onto the stop |
| Hinge ears, barrels, spine | **Retain** | Nothing changed | Separate ears print flat so the layers wrap the pivot. The barrels were separate from the spine because they were a different colour. Since 2026-12-01 they are ivory like the spine, so colour is no longer a reason. They are still separate parts in this revision; merging the spine with its two barrels is a possible further simplification that has not been done |
| Rear stabilizer | **Consolidate** | Four guide strips became two U-shaped guides (one per rail); 10 screws for the two guides | The joined guide sets the gap that decides the sliding fit, instead of two strips placed by eye. Rail section, floor slot, click and stop are unchanged: a rail shallower than 6 mm does not carry the load |
| Keyboard retention and interlock | **Simplify / Eliminate** | Interlock, two blocker parts, two M3 x 35 bolts and nuts removed. Two turn buttons on one screw each | An interlock for an ordinary action is not worth four parts. The pocket and the shut lid hold the keyboard; the buttons hold it when the machine is tilted |
| Display cable through the hinge | **Retain**, wedge **eliminated** | Guide and cover kept; the printed wedge at the lid end is replaced by a strip of tape. A free service loop was drawn up and rejected | The guide that ends on the hinge axis means the moving span never changes length, so there is no slack to manage. This hinge shuts its spine to 1 mm above the rear rail: a loose loop there has somewhere to be pinched. The cover has two screws |
| Audio door | **Consolidate** | Frame, separate window and four corner straps became one translucent amber part | One part fewer, and an amber door as in the approved look. The surround (the door bezel) is ivory since 2026-12-01, not graphite; it is still a separate part because it traps the latch |
| Audio door hinge | **Retain** | Filament pin, five knuckles | It is the standard printable hinge. The reported weakness (brittle pins) is accepted: light door, one minute to replace. Use PETG filament for the pin if available; a PLA filament pin is the kind reported to go brittle |
| Audio door latch | **Retain** | Sliding printed bolt on two flexure arms, one part, no fasteners | Already one part. Strain 0.73 %, which was well inside what PETG takes repeatedly. The part is now PLA, which is more brittle, so the arms need care. A snap catch moulded into the door would have removed the orange pad the design shows |
| Player inserts | **Retain** | Two lugs and a sprung tab, part of the insert | No parts, no fasteners, tool-free; removal was checked in CAD |
| Power-bank cartridge | **Simplify** | Blind-mate dock, its screw, the fixed plug and socket and their ribs removed. Open tray, hand-plugged lead, 43 mm of room at the port end, cable channel along the rear wall | The one documented printed blind-mate dock needed glue to hold its plug. A plug you push in by hand always seats |
| Port shutters | **Simplify** | Sprung strips, their slits and the wall reliefs removed; one small bump and two dimples each. Track plates on 2 screws instead of 4 | A flat plate that prints flat. Light friction and a click are enough for a dust cover |
| LCD mount | **Simplify / Eliminate** | Two carrier bars, four M2.5 and four M3 screws removed. Four posts on the lid's back wall with pegs into the panel's own pillars; the screwed bezel holds it in | The panel was already located by its pillars; it did not also need to be screwed to them |
| Base seam (keel strap) | **Simplify** | 6 screws and nuts instead of 10 | The base is 296 mm wide and must print in two halves. Six with four pegs, plus the rear rail across the top, is plenty |
| Rear rail (`base_rail`) | **Retain** | 4 screws | It ties the base halves, carries the pawls and the cable guide |
| Decks, Pi hold-down | **Retain** | No screws at all: tongues, and posts over the Pi's holes | Already the simplest |
| Name plate | **Simplify** | 2 screws instead of 4 | It hoods and clamps the cable; two diagonal screws do that |
| LCD bezel and strip plate | **Consolidate** | One fascia part; the strip end keeps 2 screws instead of 4 | Both were the same colour in the same plane (both ivory now) |
| Keys | **Consolidate** | The three keys (ivory now) are one strip joined by two-layer webs (1.4 % strain, under 1 N extra per press); the orange power key stays separate | Two parts fewer; the orange key keeps its colour. In PLA the webs are the part most likely to crack; if they do, the strip is split back into separate keys |
| LCD bezel, door bezel, lid seam, spine | **Retain** | 4, 2, 2 and 7 screws | Each holds something in or carries hinge load |
| Control strip (dial, four keys, board) | **Retain**, dummies **eliminated** | Encoder, four keys and LED fitted as standard (owner, 2026-12-01); the two printed dummy parts are dropped | Part of the approved face, and controls that do nothing are not worth printing |
| Front clasp, feet, SD hatch, I/O panels, pull and accent inlays | **Retain** | Unchanged | Small, single-purpose. The SD hatch keeps its steel nut because the card is changed often |
| Cable and hinge "shield" sector, garage partition | **Retain** | Unchanged | Features of existing parts, no parts of their own |

## What was removed, consolidated, reused, simplified, retained

- **Removed:** keyboard blockers (2) and their long bolts; USB dock; LCD carrier bars (2); door window as a separate
  part; every M2.5 screw; the shutter detent strips; the cable wedge; the keyboard-to-stabilizer interlock; 19 screws and 6 nuts;
  26 test pieces; 66 of the 90 owner checks; 29 owner measurements; 10 documents.
- **Consolidated:** 4 stabilizer gibs into 2 guides; door frame and window into one door; LCD bezel and strip plate into one fascia; three keys into one strip.
- **Reused:** no third-party geometry. The model sites refused automated access, so nothing could be checked well
  enough to copy; every reference served as a dimensional or mechanical guide (`REFERENCES.md`). The makers' own
  CAD for the Pi and the display was read directly and replaced seven estimated dimensions.
- **Simplified:** keyboard retention, power-bank connection, shutters, LCD mount, and the screw counts on four plates.
- **Retained on purpose:** the hinge, the display cable path, the door hinge and latch, the inserts, the rail section.

## What the simplification costs

- The machine can now be put in its least stable state (keyboard and bank out, lid open, bar stowed). One rule covers
  it: bar out first.
- The LCD floats 0.15 mm on its posts and 0.3 mm under the bezel. A strip of thin foam tape under the bezel lip
  takes that up if it rattles.
- The shutters have a lighter click than a sprung strip would give.
- The bank is unplugged by hand after drawing the tray out about 45 mm.

## Changed at the owner's request on 2026-12-01, not by the simplification

- The two-tone look of Option 3 was given up: there is no graphite, and shell and trim are one colour, ivory. The
  only other colours are the orange accents (the 2 mm pinstripe in the base, the power key, the two keyboard
  buttons, the door latch, the tray pull, the rear bar inlay), the translucent amber audio door and the black TPU
  feet. This is the one change to the approved exterior appearance; the shape is unchanged.
- The whole case is printed in PLA instead of PETG. PLA is about 50 % stiffer, so the computed hinge holding torque
  is 0.85 N.m (was 0.57) and T1 is expected to ask for thinner pawls. It is more brittle, so the thin features need
  care and screws are driven by hand. It softens at about 55 to 60 degC, so the machine must not be left in a parked
  car or in direct sun.

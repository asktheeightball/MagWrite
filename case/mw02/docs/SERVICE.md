# MW-02 service procedures

What has to come off for each job. Step numbers refer to `ASSEMBLY.md`. None of this has been done on
printed parts yet.

Screws that cut their own thread in plastic (type P) tolerate a limited number of removals. Start each one
by turning it backward until it drops into the existing thread, then drive it. If a P thread strips, the
next longer screw usually bites; the joints that are opened routinely (SD hatch, keyboard latches, cartridge)
do not use P threads.

| Job | Tools | What comes off | Time |
|---|---|---|---|
| Remove the keyboard | none | nothing | seconds |
| Change the audio player or its insert | none | nothing | seconds |
| Remove the power bank | none | nothing | seconds |
| Change the microSD card | 2 mm hex key | SD hatch (1 screw) | 1 min |
| Change a port shutter | 2 mm hex key | its track plate (4 screws) | 5 min |
| Change a detent pawl | 2 mm, 3 mm hex keys | bezel, panel, cable wedge, then the lid off its hinge | 30 min |
| Service the hinge (ears, barrels) | same | as for a pawl; then ear or barrel screws | 40 min |
| Change stabilizer parts | 2 mm hex key | bar (4 screws); gibs (4 screws a side) | 15 min |
| Change the display | 2 mm hex key | bezel (4), panel (4) | 15 min |
| Change the display cable | 2 mm, 3 mm hex keys, 8 mm spanner | bezel, panel, name plate, lid, guide cover, `base_rail`, `deck_pi` | 45 min |
| Change the Pi | 2 mm hex key | name plate, lid, guide cover, `base_rail`, `deck_pi` | 40 min |

## Keyboard
Pull the rear bar out to its stop. Turn both orange latches 60 degrees outward. Lift the keyboard by the two
finger recesses. To refit: keyboard in, latches back over its case border, bar home. The latches cannot be
opened while the bar is stowed, and the bar cannot be stowed while a latch is open: the machine is never left
open without either the keyboard's weight or the bar behind it.

## Audio player and insert
Open the lid. Draw the orange latch pad toward the control strip and let the door swing out to 90 degrees.
The player lifts straight out of its insert. To change the insert: take the player out; press the sprung tab at
the insert's far end (the end away from the hinge) toward the middle and tip that end out of the bay, about the
two lugs at the hinge end, until it stands clear of the lid's face (about 11 degrees, 25 mm at the far end);
then draw the insert toward you off its lugs. To fit the other insert: hook its two lugs in at the same angle,
lower the far end and click its tab.

## Power bank
Hook a finger behind the orange pull at the right-hand end of the base and draw the cartridge out. The dock
unplugs itself. The bank lifts out of the carrier; its short lead unplugs from the socket clipped in the
carrier's inner end. Refit in reverse: push the cartridge home until it clicks.

## microSD card
Shut down and remove power. Stand the machine on its rear edge. Undo `sdhatch` (it runs in a steel nut, so it
can be undone as often as needed). The hatch comes away with its keeper tongue; push the card to release it
or draw it out with tweezers. On refitting, the keeper sits behind the card.

## Port shutter
Undo the four countersunk screws of the track plate (`trk_r...` rear, `trk_s...` left side). The plate lifts
off and the shutter comes out of its groove. Nothing else is disturbed.

## Detent pawls and hinge
The pawls sit under the hinge barrels, so the lid has to come off its axis, and the cables have no slack
for that: they must be freed from the lid first. This is the least convenient job on the machine; tune the
detent force on coupon A, not on the finished case.
1. Remove the cartridge and the keyboard. Open the lid onto its stop.
2. Display out and wedge out (first step of the display cable procedure below). The cables are now free to
   slide out of the lid.
3. Undo the two M5 hinge screws from the outer faces of the towers. The nyloc nuts stay in their pockets
   while the lid is in place; catch them as it lifts.
4. Lift the lid away, drawing the two cable ends back out through the spine window. The cables stay in the
   guide and in the base.
5. Pawls: one screw each (`pawl_l`, `pawl_r`). A new pawl drops in. Thicker pawls give firmer detents: the
   thickness is registry value `det_t`.
6. Ears and barrels: `ear_*` from the lid's sides; `sp1`, `sp2` from inside the display cavity; `sp6`, `sp7`
   from inside the audio bay with the insert out.
7. Refit: steps 18 to 20, then 22 and 23.

## Stabilizer
Bar: pull it out, undo `bar_l1`, `bar_l2`, `bar_r1`, `bar_r2` from the top of its bosses, lift it off the rail
ends. Rail: with the bar off, undo that side's two gibs (table in step 2; the N screws are under the Pi
deck on the left and in the cartridge bay on the right, so the left inner gib's front screw needs `deck_pi`
out) and lift the rail out of its slot from below. To change only a rail, removing the outer gib is enough:
the rail tips out sideways.

## Display
Undo `bezel1` to `bezel4`; lift the bezel. Undo `lcdlid_*` (four, at the ends of the two carrier bars). Tip
the panel forward out of the cavity, release its cable latch, and take it out. The bars stay on the panel
(four M2.5 screws) unless the panel itself is being replaced.

## Display cable (and auxiliary cable)
1. Display out, as above. Pull the wedge `ffc_clamp` forward out of its seat.
2. Name plate off (`plate1` to `plate4`). Unplug the auxiliary cable from its breakout if fitted.
3. Lid off its hinge (two M5 screws). Draw the cables back out of the lid through the spine window.
4. Guide cover off (`ffccover1`, `ffccover2`). Lift the cables out of the guide.
5. The display cable's base end is under `deck_pi`: undo `rail1` to `rail4`, lift `base_rail` off, lift
   `deck_pi` out by its rear edge, and release the cable at the Pi.
6. New cable: mark it (step 16), then steps 7, 9, 10, 17, 19, 20, 22 to 25.

## Raspberry Pi
Steps 2 to 5 of the cable procedure, then unplug the power lead, the display cable and the jumper leads.
Slide the Pi 2 mm to the right, out of `io_side`; lift its front edge and draw it forward out of `io_rear`.
Nothing is screwed to the Pi. The two I/O panels then lift up out of their slots if they are wanted out.
Refit as assembly step 7.

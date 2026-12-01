# MW-02 tests

Three small prints before the enclosure, then a short checklist on the assembled prototype. Nothing here needs a
rig, a force gauge or hundreds of cycles: a kitchen scale, a ruler, a bag of rice and your hands are enough.

Nothing in this file has been done yet. No part of MW-02 has been printed.

The earlier test programme (seven coupons, 40 pieces) is replaced by this one. It can be recovered from the git tag
`mw02-wp001-baseline`.

Files: `manufacturing/coupons/` (print-oriented STL per piece, STEP in `step/`, one 3MF per test). Pieces named
`*_real` are production parts printed whole; keep them, they go into the machine.

## Before printing the enclosure

### T1: hinge and display cable (8 pieces, the largest 140 mm long)

![Test T1 pieces on the print bed; orange pieces are production parts](../renders/final/tests_T1.png)

What it is: the left 132 mm of the hinge line, cut from the real model: a slice of the base with its tower, a slice
of the rear rail with the cable guide, a slice of the lid heel, a slice of the spine, and the real barrel, ear, pawl,
and cable cover. A cheek added to the rail slice and the lid slice carries the second pivot screw.

Build it as the assembly instructions build the real hinge (ASSEMBLY.md, hinge and cable steps), with both M5 screws.
Tape or screw a 300 mm stick (a steel rule will do) along the lid slice, pointing where the lid would.

| Check | How | Pass |
|---|---|---|
| Clicks | Swing the stick from shut to the stop and back | A distinct click at 70, 85, 100 and 115 degrees and at shut; no grinding |
| Holds | Clamp the base slice to the table edge. In the 70 degree notch, hang 75 g on the stick 250 mm from the axis (half the real lid's pull at that angle times 1.5, because the test has one pawl and the machine has two) | It stays in the notch. Add weight until it lets go and write the figure down |
| Stop | Push the stick back at 115 degrees with a firm hand | Solid; nothing creaks, the rib and the rail show no white marks |
| Wear | Open and shut 50 times | Still clicks; the pawl tip is not visibly rounded |
| Cable goes in | Lay the display cable in the guide, fit the cover (2 screws), tape the cable down on the lid slice just inside the heel with the lid slice open, cable just short of taut | The stiffened end passes without being bent; cover seats flat; the tape holds when you tug the cable gently |
| Cable moves | Open and shut 50 times, watching the cable through the gap | No kink, no fold, no shiny rubbed line on the cable, and the cable does not creep under the tape |

If the lid lets go too easily: reprint the pawl thicker (`det_t` in `reg_eng.py`, 3.2 now; try 3.6). If it is too
stiff to open: thinner (2.8). The pawl is a ten minute print and is the only thing that changes.

Expect "too stiff". The case is now PLA, which is about 50 % stiffer than the PETG the pawl was sized for (bending
modulus 2700 MPa used, was 1800). The computed holding torque is 0.85 N.m (was 0.57), which is about 10 N at the
lid's front edge to open it from shut. The likely result of T1 is `det_t` 2.8 instead of 3.2.

### T2: screws and nuts (2 small blocks)

![Test T2 pieces on the print bed; orange pieces are production parts](../renders/final/tests_T2.png)

| Check | How | Pass |
|---|---|---|
| Pilot size, upright holes | Drive an M3 screw by hand into each upright hole (2.5 to 2.9 mm, marked by a notch as wide as the hole) | Pick the smallest hole the screw enters without the block whitening or splitting, and that still holds when you pull on the screw with pliers |
| Pilot size, lying holes | Same in the holes that printed lying down | As above. Lying holes print tighter: expect to prefer one size up |
| Nut pockets | Press an M3 hex nut into each pocket (5.7, 5.9, 6.1 mm across flats as drawn) and run a screw into it | The nut goes in with a push and does not turn when the screw tightens |
| Insert holes | Melt an M3 heat-set insert into each of the three holes at the long end of the thread block (3.9, 4.0, 4.1 mm) | Pick the hole where the insert goes in straight with little plastic pushed up round it, and does not turn or pull out when a screw is tightened hard by hand |

The design is drawn with 2.7 mm pilots, pockets that match the 5.9 column and 4.0 mm insert holes (`INS_HOLE` in `eng_common.py`). If your result differs, change
`m3_pilot` or `nut_slot_clr` in `reg_eng.py` and rebuild before printing the shells. If only the lying holes are
tight, leave the model alone and ease those holes with a 2.5 mm drill at assembly.

### T3: stabilizer slide (4 pieces)

![Test T3 pieces on the print bed; orange pieces are production parts](../renders/final/tests_T3.png)

What it is: the right-hand strip of the base floor with its rail slot, a slice of the rear bar, and the real rail and
rail guide.

| Check | How | Pass |
|---|---|---|
| Slides | Screw the guide under the floor strip with the rail in it | The rail moves with one finger over its whole 55 mm, after normal clean-up of the edges |
| Clicks and stops | Pull to the end, push back | A click at stowed and at deployed; a hard stop at deployed; it takes a deliberate push to send it back in. Computed for PLA: about 12 N to pull out and 25 N to push back |
| Carries | Clamp the floor strip upside down at the table edge with the rail deployed, screw on the bar slice, and hang 1.2 kg (a bag of rice) from the bar slice | The bar end drops less than 4 mm and comes back; nothing cracks or whitens |

If the slide binds: the clearances are `rail_side_clr` (0.3) and `rail_z_clr` (0.2) in `reg_eng.py`.

### Real parts worth printing early as fit gauges

Each is a small production part that tells you something about your own hardware. Print it, try it, keep it.

| Part | Try it against | Tells you |
|---|---|---|
| `io_rear`, `io_side` | The Pi, with your own plugs pushed through | Openings line up with the sockets; your plugs seat fully |
| `insert_r4`, `insert_echo` | The players | Fit, and where the notches for buttons and sockets must move (OWNER_MEASUREMENTS items M and O) |
| `bank_carrier` | The bank you choose and its cable | The bank fits between the ribs with the cable beside it and room to plug in |
| `kb_latch_l` | The keyboard on a desk, button held at pocket-floor height plus 3 mm | The arm passes over the case border (item G) |
| `audio_door` | Daylight | Whether translucent amber PLA is clear enough for you. If not, nothing else changes: only this part |

`key_strip` is also worth printing early. Its webs see 1.4 % strain per press and are the part most likely to crack
in PLA. If they do, the strip is split back into separate keys.

## On the assembled prototype

Do these once the machine is together. They are the tests that need the whole machine.

| # | Check | How | Pass | If it fails |
|---|---|---|---|---|
| 1 | Stands, bar stowed | Lid open on its stop, keyboard and bank in, on a desk. Push the top of the lid back with one finger | It resists a light push. Computed: it tips at roughly 4 N (400 g of push) | Use it with the bar out; that is the intended way |
| 2 | Stands, bar out | Same with the bar pulled out | It slides on the desk before it tips | TPU feet; check the bar clicked fully out |
| 3 | Keyboard out | Bar out, lift the keyboard out, type on the touchscreen | Stays put | Do not use it this way with the bar stowed: it will go over backward |
| 4 | Lid holds | Park the lid in each notch and tap the desk | Stays in every notch; does not fall shut from 70 degrees; opens from shut with one hand | Thicker pawls if it falls, thinner if it is too stiff (the likelier case in PLA) |
| 5 | Lid cable | Open and shut 50 times with the display running | Picture never flickers | Re-tape the cable with a little more slack |
| 6 | Keyboard | Turn both buttons, lift out by the finger recesses, put back | No tools, no wrestling; held when the machine is tilted 45 degrees forward | Reprint the buttons to the measured border height |
| 7 | Audio door | Open, change the player, shut; shake gently, lid upright | Latch clicks; door stays shut with the R4 in | Latch is a 15 minute reprint |
| 8 | Bank tray | Draw out 45 mm, unplug, remove, refit | Plug reachable with two fingers; tray clicks home | Shorter or right-angle cable |
| 9 | Shutters | Slide each open and shut | Light drag, a click at each end, cannot fall out | Sand the shutter's back face; a shutter is a 15 minute reprint |
| 10 | SD card | Undo the hatch screw, change the card | Card reachable with a fingernail | - |
| 11 | Power | Run from the bank for an hour, idle at the writing screen | No brown-out, the bank does not switch itself off | Another bank; this one decides the purchase, so try it on the bench before you build |
| 12 | Heat | One hour of normal use, then `vcgencmd measure_temp` | Under 70 degC | Open the lid a notch further; check the floor slots are clear |

Row 12 reads the Pi's chip, not the plastic. The case is PLA, which softens at about 55 to 60 degC. Normal Pi heat is
not expected to bring the case to that, but a parked car or direct sun will: do not leave the machine there.

Row 11 does not need the case: put the Pi and display on the bench with the candidate bank as soon as you have it.

## What was dropped, and why

| Earlier test | Now |
|---|---|
| Destructive rail and stop-rib tests to twice the design load | Dropped. The computed stresses are a quarter of the material's strength; T3 and row 1 show the behaviour that matters |
| Shutter clearance series (three shutters) | Dropped. A shutter is a 15 minute reprint on the real machine (row 9) |
| Keyboard dock coupon with interlock | Dropped with the interlock |
| Door, window strap and latch coupon | Dropped. The door is now one part; the latch is tried on the machine (row 7) |
| Keel joint and lid seam coupons | Dropped. T2 covers the screw joints they were made of |
| Thermal, electrical and stability test series (27 numbered tests) | Reduced to rows 1 to 3, 11 and 12 |

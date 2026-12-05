# Fasteners

Generated from `scripts/meta.json`, geometry revision `05d2636b0e`. 88 entries.

| Type | Meaning |
|---|---|
| P | screw cuts its own thread in a printed pilot hole |
| N | screw into a steel nut held in a printed pocket or slot |
| T | screw into the LCD's own threaded pillar |
| F | length of 1.75 mm filament used as a hinge pin |

Position is the point on the face the head sits against (mm, model frame); axis is the direction the screw points.

| Id | Type | Screw | Head | Through | Into | Thread or nut engagement | Position | Axis | Step | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| `hinge_l` | N | M5 x 25 | btn | base, hinge_ear_l | HW_hinge_nut_l | 5 | 0, 175, 48 | +X | clamshell | hinge pivot; tighten until the lid moves with a light drag, no further |
| `ear_l1` | P | M3 x 20 | csk | lid_display, hinge_ear_l | lid_display | 5 | 0, 154.5, 50 | +X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `ear_l2` | P | M3 x 20 | csk | lid_display, hinge_ear_l | lid_display | 5 | 0, 161.5, 50 | +X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `hinge_r` | N | M5 x 25 | btn | base, hinge_ear_r | HW_hinge_nut_r | 5 | 296, 175, 48 | -X | clamshell | hinge pivot; tighten until the lid moves with a light drag, no further |
| `ear_r1` | P | M3 x 20 | csk | lid_audio, hinge_ear_r | lid_audio | 5 | 296, 154.5, 50 | -X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `ear_r2` | P | M3 x 20 | csk | lid_audio, hinge_ear_r | lid_audio | 5 | 296, 161.5, 50 | -X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `sp1` | P | M3 x 20 | btn | lid_display | hinge_barrel_l | 8 | 34, 153, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp2` | P | M3 x 20 | btn | lid_display | hinge_barrel_l | 8 | 62, 153, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp3` | P | M3 x 20 | btn | lid_display | lid_spine | 8 | 130, 153, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp4` | P | M3 x 20 | btn | lid_display | lid_spine | 8 | 165.65, 153, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp5` | P | M3 x 8 | btn | lid_audio | lid_spine | 5 | 212, 162, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp6` | P | M3 x 8 | btn | lid_audio | hinge_barrel_r | 5 | 240, 162, 50 | +Y | lid | spine or barrel web to the lid heel |
| `sp7` | P | M3 x 8 | btn | lid_audio | hinge_barrel_r | 5 | 262, 162, 50 | +Y | lid | spine or barrel web to the lid heel |
| `pawl_l` | P | M3 x 10 | csk | hinge_pawl_l | base_rail | 6.8 | 76, 175, 39 | -Z | base | detent pawl root to base_rail; the pawl is a wear part |
| `pawl_r` | P | M3 x 10 | csk | hinge_pawl_r | base_rail | 6.8 | 220, 175, 39 | -Z | base | detent pawl root to base_rail; the pawl is a wear part |
| `ffccover1` | P | M3 x 10 | csk | ffc_cover | base_rail | 5.8 | 96.1, 170.7, 39 | -Z | cables | cable guide cover to base_rail; fitted before the lid goes on its hinge |
| `ffccover2` | P | M3 x 10 | csk | ffc_cover | base_rail | 5.8 | 122.1, 170.7, 39 | -Z | cables | cable guide cover to base_rail; fitted before the lid goes on its hinge |
| `gib_l1` | P | M3 x 10 | csk | rail_gib_lo | base | 5.4 | 6.3, 100.5, -4.6 | +Z | stabilizer | gib strip to the base, from below into solid plastic |
| `gib_l2` | P | M3 x 10 | csk | rail_gib_lo | base | 5.4 | 6.3, 170, -4.6 | +Z | stabilizer | gib strip to the base, from below into solid plastic |
| `gib_l3` | N | M3 x 6 | csk | base | rail_gib_li | 2.4 | 29.5, 116, 3 | -Z | stabilizer | gib strip to the base through the 3 mm floor; hex nut in a pocket in the gib's top face |
| `gib_l4` | P | M3 x 10 | csk | rail_gib_li | base | 5.4 | 29.5, 170, -4.6 | +Z | stabilizer | gib strip to the base, from below into solid plastic |
| `bar_l1` | P | M3 x 8 | csk | rear_bar | rail_l | 5 | 14.5, 179, 4.8 | -Z | stabilizer | bar to rail, from the top of the bar's boss (reached with the bar pulled out) |
| `bar_l2` | P | M3 x 8 | csk | rear_bar | rail_l | 5 | 21.5, 179, 4.8 | -Z | stabilizer | bar to rail, from the top of the bar's boss (reached with the bar pulled out) |
| `foot_l` | P | M3 x 8 | btn | foot_l | base | 5 | 9, 12, -3 | +Z | feet | printed foot (TPU if the owner has it, otherwise PETG); screw head sunk 0.35 mm below the sole |
| `gib_r1` | P | M3 x 10 | csk | rail_gib_ro | base | 5.4 | 289.7, 100.5, -4.6 | +Z | stabilizer | gib strip to the base, from below into solid plastic |
| `gib_r2` | N | M3 x 6 | csk | base | rail_gib_ro | 2.4 | 289.7, 170, 3 | -Z | stabilizer | gib strip to the base through the 3 mm floor; hex nut in a pocket in the gib's top face |
| `gib_r3` | N | M3 x 6 | csk | base | rail_gib_ri | 2.4 | 266.5, 116, 3 | -Z | stabilizer | gib strip to the base through the 3 mm floor; hex nut in a pocket in the gib's top face |
| `gib_r4` | N | M3 x 6 | csk | base | rail_gib_ri | 2.4 | 266.5, 170, 3 | -Z | stabilizer | gib strip to the base through the 3 mm floor; hex nut in a pocket in the gib's top face |
| `bar_r1` | P | M3 x 8 | csk | rear_bar | rail_r | 5 | 274.5, 179, 4.8 | -Z | stabilizer | bar to rail, from the top of the bar's boss (reached with the bar pulled out) |
| `bar_r2` | P | M3 x 8 | csk | rear_bar | rail_r | 5 | 281.5, 179, 4.8 | -Z | stabilizer | bar to rail, from the top of the bar's boss (reached with the bar pulled out) |
| `foot_r` | P | M3 x 8 | btn | foot_r | base | 5 | 287, 12, -3 | +Z | feet | printed foot (TPU if the owner has it, otherwise PETG); screw head sunk 0.35 mm below the sole |
| `keel1` | N | M3 x 6 | csk | base | base_keel | 2.4 | 142, 15, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel2` | N | M3 x 6 | csk | base | base_keel | 2.4 | 154, 15, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel3` | N | M3 x 6 | csk | base | base_keel | 2.4 | 142, 55, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel4` | N | M3 x 6 | csk | base | base_keel | 2.4 | 154, 55, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel5` | N | M3 x 6 | csk | base | base_keel | 2.4 | 142, 95, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel6` | N | M3 x 6 | csk | base | base_keel | 2.4 | 154, 95, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel7` | N | M3 x 6 | csk | base | base_keel | 2.4 | 142, 115, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel8` | N | M3 x 6 | csk | base | base_keel | 2.4 | 154, 115, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel9` | N | M3 x 6 | csk | base | base_keel | 2.4 | 142, 165, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `keel10` | N | M3 x 6 | csk | base | base_keel | 2.4 | 154, 165, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, hex nut in a pocket in the keel's top face |
| `rail2` | P | M3 x 35 | csk | base | base_rail | 9 | 174, 178.6, 2 | +Z | base | base_rail to the rear wall, from below |
| `rail3` | P | M3 x 35 | csk | base | base_rail | 9 | 204, 178.6, 2 | +Z | base | base_rail to the rear wall, from below |
| `rail4` | P | M3 x 35 | csk | base | base_rail | 9 | 262, 178.6, 2 | +Z | base | base_rail to the rear wall, from below |
| `rail1` | P | M3 x 16 | csk | base_rail | base | 5 | 31.5, 178.6, 39 | -Z | base | base_rail's left end to the rear-left corner, from above, before the lid goes on |
| `plate1` | P | M3 x 16 | csk | name_plate | deck_pi | 8 | 109, 122, 38 | -Z | cables | name plate to deck_pi, from above; the last part on before the lid is closed |
| `plate2` | P | M3 x 16 | csk | name_plate | deck_pi | 8 | 96.5, 156, 38 | -Z | cables | name plate to deck_pi, from above; the last part on before the lid is closed |
| `plate3` | P | M3 x 10 | csk | name_plate | deck_bank | 5 | 187, 122, 38 | -Z | cables | name plate to a boss on deck_bank, from above; the last part on before the lid is closed |
| `plate4` | P | M3 x 10 | csk | name_plate | deck_bank | 5 | 199, 156, 38 | -Z | cables | name plate to a boss on deck_bank, from above; the last part on before the lid is closed |
| `lidseam1` | P | M3 x 20 | csk | lid_audio | lid_display | 6.5 | 188.1, 17, 44.5 | +Z | lid | lid halves; head under the door bezel's latch stile |
| `lidseam2` | P | M3 x 20 | csk | lid_audio | lid_display | 6.5 | 188.1, 136, 44.5 | +Z | lid | lid halves; head under the door bezel's latch stile |
| `bezel1` | P | M3 x 8 | csk | lcd_bezel | lid_display | 5.5 | 20, 9.5, 40.5 | +Z | lid | LCD bezel to the lid, visible graphite screw |
| `bezel2` | P | M3 x 8 | csk | lcd_bezel | lid_display | 5.5 | 132, 9.5, 40.5 | +Z | lid | LCD bezel to the lid, visible graphite screw |
| `bezel3` | P | M3 x 8 | csk | lcd_bezel | lid_display | 5.5 | 20, 143.5, 40.5 | +Z | lid | LCD bezel to the lid, visible graphite screw |
| `bezel4` | P | M3 x 8 | csk | lcd_bezel | lid_display | 5.5 | 132, 143.5, 40.5 | +Z | lid | LCD bezel to the lid, visible graphite screw |
| `clasp1` | N | M3 x 6 | btn | front_latch, lid_display | HW_nut_clasp1 | 2.4 | 138, 0, 27.5 | +Y | clamshell | clasp to the lid skirt; nut held from inside the skirt |
| `clasp2` | N | M3 x 6 | btn | front_latch, lid_display | HW_nut_clasp2 | 2.4 | 158, 0, 27.5 | +Y | clamshell | clasp to the lid skirt; nut held from inside the skirt |
| `door_pin` | F | 1.75 mm filament x 144.3 | bent end | lid_audio, audio_door | HW_door_pin | 0 | 289.2, 0.5, 42.5 | +Y | audio | door hinge pin: a length of printer filament pushed in from the lid's front edge; its end is bent over into a recess |
| `dbezel1` | P | M3 x 10 | csk | door_bezel | lid_audio | 6 | 188.5, 11.5, 40.5 | +Z | audio | door bezel stile to the lid |
| `dbezel2` | P | M3 x 10 | csk | door_bezel | lid_audio | 6 | 188.5, 141.5, 40.5 | +Z | audio | door bezel stile to the lid |
| `lcd_l1` | T | M2.5 x 5 | btn | lcd_bar_l | PROXY_lcd | 2.5 | 20.5, 42.5, 58.8 | -Z | lcd | carrier bar to the LCD's threaded pillar, before the panel goes into the lid |
| `lcd_l2` | T | M2.5 x 5 | btn | lcd_bar_l | PROXY_lcd | 2.5 | 20.5, 110.5, 58.8 | -Z | lcd | carrier bar to the LCD's threaded pillar, before the panel goes into the lid |
| `lcdlid_l1` | P | M3 x 8 | csk | lcd_bar_l | lid_display | 5.4 | 20.5, 22, 56.3 | +Z | lcd | LCD carrier bar to a lid boss, reachable with the bezel off |
| `lcdlid_l2` | P | M3 x 8 | csk | lcd_bar_l | lid_display | 5.4 | 20.5, 131, 56.3 | +Z | lcd | LCD carrier bar to a lid boss, reachable with the bezel off |
| `lcd_r1` | T | M2.5 x 5 | btn | lcd_bar_r | PROXY_lcd | 2.5 | 133.5, 42.5, 58.8 | -Z | lcd | carrier bar to the LCD's threaded pillar, before the panel goes into the lid |
| `lcd_r2` | T | M2.5 x 5 | btn | lcd_bar_r | PROXY_lcd | 2.5 | 133.5, 110.5, 58.8 | -Z | lcd | carrier bar to the LCD's threaded pillar, before the panel goes into the lid |
| `lcdlid_r1` | P | M3 x 8 | csk | lcd_bar_r | lid_display | 5.4 | 133.5, 22, 56.3 | +Z | lcd | LCD carrier bar to a lid boss, reachable with the bezel off |
| `lcdlid_r2` | P | M3 x 8 | csk | lcd_bar_r | lid_display | 5.4 | 133.5, 131, 56.3 | +Z | lcd | LCD carrier bar to a lid boss, reachable with the bezel off |
| `strip1` | P | M3 x 8 | csk | strip_plate | lid_display | 5.5 | 155.65, 8.8, 40.5 | +Z | controls | strip plate to the lid, visible graphite screw |
| `strip2` | P | M3 x 8 | csk | strip_plate | lid_display | 5.5 | 175.65, 8.8, 40.5 | +Z | controls | strip plate to the lid, visible graphite screw |
| `strip3` | P | M3 x 8 | csk | strip_plate | lid_display | 5.5 | 155.65, 144.2, 40.5 | +Z | controls | strip plate to the lid, visible graphite screw |
| `strip4` | P | M3 x 8 | csk | strip_plate | lid_display | 5.5 | 175.65, 144.2, 40.5 | +Z | controls | strip plate to the lid, visible graphite screw |
| `dial1` | P | M3 x 8 | csk | dial_carrier | lid_display | 5.9 | 165.65, 40.5, 52.9 | +Z | controls | dial carrier to a post on the lid's back wall |
| `dial2` | P | M3 x 8 | csk | dial_carrier | lid_display | 5.9 | 165.65, 63.5, 52.9 | +Z | controls | dial carrier to a post on the lid's back wall |
| `board1` | P | M3 x 8 | btn | - | lid_display | 6.3 | 158.65, 73, 49.1 | +Z | controls | control board to a post on the lid's back wall (hole in the perfboard) |
| `board2` | P | M3 x 8 | btn | - | lid_display | 6.3 | 172.65, 136, 49.1 | +Z | controls | control board to a post on the lid's back wall (hole in the perfboard) |
| `kblatch_l` | N | M3 x 35 | btn | kb_latch_l, kb_block_l | HW_nut_kblatch_l | 2.4 | 8, 37, 30.6 | -Z | keyboard | clamps latch top, shaft and blocker together; tightened until the latch turns stiffly |
| `kblatch_r` | N | M3 x 35 | btn | kb_latch_r, kb_block_r | HW_nut_kblatch_r | 2.4 | 288, 37, 30.6 | -Z | keyboard | clamps latch top, shaft and blocker together; tightened until the latch turns stiffly |
| `trk_rl1` | P | M3 x 6 | csk | track_rear | base | 4 | 31.2, 183, 12 | -Y | io | POWER/AUX track plate to the rear wall |
| `trk_rl2` | P | M3 x 6 | csk | track_rear | base | 4 | 31.2, 183, 19 | -Y | io | POWER/AUX track plate to the rear wall |
| `trk_rr1` | P | M3 x 6 | csk | track_rear | base | 4 | 164.8, 183, 12 | -Y | io | POWER/AUX track plate to the rear wall |
| `trk_rr2` | P | M3 x 6 | csk | track_rear | base | 4 | 164.8, 183, 19 | -Y | io | POWER/AUX track plate to the rear wall |
| `trk_sf1` | P | M3 x 6 | csk | track_side | base | 4 | 0, 43.7, 12 | +X | io | DATA/NETWORK track plate to the left wall |
| `trk_sf2` | P | M3 x 6 | csk | track_side | base | 4 | 0, 43.7, 19 | +X | io | DATA/NETWORK track plate to the left wall |
| `trk_sr1` | P | M3 x 6 | csk | track_side | base | 4 | 0, 167.8, 12 | +X | io | DATA/NETWORK track plate to the left wall |
| `trk_sr2` | P | M3 x 6 | csk | track_side | base | 4 | 0, 167.8, 19 | +X | io | DATA/NETWORK track plate to the left wall |
| `sdhatch` | N | M3 x 10 | csk | sd_hatch | base | 2.4 | 102, 149, -2 | +Z | service | microSD hatch; the one screw to undo to change the card |
| `usbdock` | P | M3 x 8 | csk | base | usb_dock | 4.9 | 112, 164.9, 0 | +Z | power | USB dock block to the floor, head under the base |

Type P joints with less than 5 mm of thread (9): `trk_rl1` 4, `trk_rl2` 4, `trk_rr1` 4, `trk_rr2` 4, `trk_sf1` 4, `trk_sf2` 4, `trk_sr1` 4, `trk_sr2` 4, `usbdock` 4.9.
They are held to that by what is behind them (the cartridge bay behind the rear track ears, the latch bore behind the side track ears,
the dock's cable channel). Coupon G measures what a 4 mm thread holds.

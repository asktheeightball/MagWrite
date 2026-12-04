# Fasteners

Generated from `scripts/meta.json`, geometry revision `8ee28b5f8d`. 53 entries.

| Type | Meaning |
|---|---|
| P | screw cuts its own thread in a printed pilot hole |
| N | screw into a steel nut held in a printed pocket or slot |
| F | length of 1.75 mm filament used as a hinge pin |

Position is the point on the face the head sits against (mm, model frame); axis is the direction the screw points.

| Id | Type | Screw | Head | Through | Into | Thread or nut engagement | Position | Axis | Step | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| `hinge_l` | N | M5 x 25 | cap | base, hinge_ear_l | HW_hinge_nut_l | 5 | 0, 175, 54 | +X | clamshell | hinge pivot; tighten until the lid moves with a light drag, no further. The nut does not lock: check it now and then |
| `ear_l1` | P | M3 x 16 | csk | lid_display, hinge_ear_l | lid_display | 5 | 4, 154.5, 56 | +X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `ear_l2` | P | M3 x 16 | csk | lid_display, hinge_ear_l | lid_display | 5 | 4, 161.5, 56 | +X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `hinge_r` | N | M5 x 25 | cap | base, hinge_ear_r | HW_hinge_nut_r | 5 | 296, 175, 54 | -X | clamshell | hinge pivot; tighten until the lid moves with a light drag, no further. The nut does not lock: check it now and then |
| `ear_r1` | P | M3 x 16 | csk | lid_audio, hinge_ear_r | lid_audio | 5 | 292, 154.5, 56 | -X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `ear_r2` | P | M3 x 16 | csk | lid_audio, hinge_ear_r | lid_audio | 5 | 292, 161.5, 56 | -X | clamshell | pins the hinge ear in its pocket; loaded in shear |
| `sp1` | P | M3 x 16 | csk | lid_display | hinge_barrel_l | 8 | 34, 157, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp2` | P | M3 x 16 | csk | lid_display | hinge_barrel_l | 8 | 62, 157, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp3` | P | M3 x 16 | csk | lid_display | lid_spine | 8 | 130, 157, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp4` | P | M3 x 16 | csk | lid_display | lid_spine | 8 | 165.65, 157, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp5` | P | M3 x 10 | csk | lid_audio | lid_spine | 7 | 212, 162, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp6` | P | M3 x 10 | csk | lid_audio | hinge_barrel_r | 7 | 240, 162, 56 | +Y | lid | spine or barrel web to the lid heel |
| `sp7` | P | M3 x 10 | csk | lid_audio | hinge_barrel_r | 7 | 262, 162, 56 | +Y | lid | spine or barrel web to the lid heel |
| `pawl_l` | P | M3 x 10 | csk | hinge_pawl_l | base_rail | 6.8 | 76, 175, 45 | -Z | base | detent pawl root to base_rail; the pawl is a wear part |
| `pawl_r` | P | M3 x 10 | csk | hinge_pawl_r | base_rail | 6.8 | 220, 175, 45 | -Z | base | detent pawl root to base_rail; the pawl is a wear part |
| `ffccover1` | P | M3 x 10 | csk | ffc_cover | base_rail | 6.2 | 96.1, 170.7, 45 | -Z | cables | cable guide cover to base_rail; fitted before the lid goes on its hinge |
| `ffccover2` | P | M3 x 10 | csk | ffc_cover | base_rail | 6.2 | 122.1, 170.7, 45 | -Z | cables | cable guide cover to base_rail; fitted before the lid goes on its hinge |
| `foot_l` | P | M3 x 10 | csk | foot_l | base | 6 | 9, 8, -4 | +Z | feet | printed foot (TPU if the owner has it); the screw head sits at the bottom of the foot's counterbore |
| `foot_r` | P | M3 x 10 | csk | foot_r | base | 6 | 287, 8, -4 | +Z | feet | printed foot (TPU if the owner has it); the screw head sits at the bottom of the foot's counterbore |
| `foot_rl` | P | M3 x 10 | csk | foot_rl | base | 6 | 12, 178.6, -4 | +Z | feet | printed foot (TPU if the owner has it); the screw head sits at the bottom of the foot's counterbore |
| `foot_rr` | P | M3 x 10 | csk | foot_rr | base | 6 | 284, 178.6, -4 | +Z | feet | printed foot (TPU if the owner has it); the screw head sits at the bottom of the foot's counterbore |
| `keel1` | P | M3 x 10 | csk | base | base_keel | 7 | 142, 15, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `keel2` | P | M3 x 10 | csk | base | base_keel | 7 | 154, 15, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `keel3` | P | M3 x 10 | csk | base | base_keel | 7 | 142, 95, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `keel4` | P | M3 x 10 | csk | base | base_keel | 7 | 154, 95, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `keel5` | P | M3 x 10 | csk | base | base_keel | 7 | 142, 165, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `keel6` | P | M3 x 10 | csk | base | base_keel | 7 | 154, 165, 3 | -Z | base | keel to one base half; head flush in the pocket or bay floor, the screw cuts its thread in the 7 mm keel |
| `rail1` | P | M3 x 16 | csk | base_rail | base | 5 | 31.5, 178.6, 45 | -Z | base | base_rail to the rear wall, from above, before the lid goes on |
| `rail2` | P | M3 x 16 | csk | base_rail | base | 5 | 174, 178.6, 45 | -Z | base | base_rail to the rear wall, from above, before the lid goes on |
| `rail3` | P | M3 x 16 | csk | base_rail | base | 5 | 204, 178.6, 45 | -Z | base | base_rail to the rear wall, from above, before the lid goes on |
| `rail4` | P | M3 x 16 | csk | base_rail | base | 5 | 262, 178.6, 45 | -Z | base | base_rail to the rear wall, from above, before the lid goes on |
| `plate1` | P | M3 x 16 | csk | name_plate | deck_pi | 8 | 96.5, 156, 44 | -Z | cables | name plate to deck_pi, from above; the last part on before the lid is closed |
| `plate2` | P | M3 x 10 | csk | name_plate | deck_bank | 5 | 187, 122, 44 | -Z | cables | name plate to a boss on deck_bank, from above; the last part on before the lid is closed |
| `lidseam1` | P | M3 x 16 | csk | lid_audio | lid_display | 6.5 | 188.1, 17, 54.5 | +Z | lid | lid halves; head under the door bezel's latch stile |
| `lidseam2` | P | M3 x 16 | csk | lid_audio | lid_display | 6.5 | 188.1, 136, 54.5 | +Z | lid | lid halves; head under the door bezel's latch stile |
| `bezel1` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 20, 9.5, 46.5 | +Z | lid | LCD bezel to the lid, visible screw; heat-set insert, because the fascia comes off for service (owner, 2026-12-03) |
| `bezel2` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 138, 9.5, 46.5 | +Z | lid | LCD bezel to the lid, visible screw; heat-set insert, because the fascia comes off for service (owner, 2026-12-03) |
| `bezel3` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 20, 143.5, 46.5 | +Z | lid | LCD bezel to the lid, visible screw; heat-set insert, because the fascia comes off for service (owner, 2026-12-03) |
| `bezel4` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 138, 143.5, 46.5 | +Z | lid | LCD bezel to the lid, visible screw; heat-set insert, because the fascia comes off for service (owner, 2026-12-03) |
| `clasp1` | N | M3 x 10 | csk | front_latch, lid_display | HW_nut_clasp1 | 2.4 | 138, -8.7, 38.5 | +Y | clamshell | clasp to the lid skirt; nut held from inside the skirt |
| `clasp2` | N | M3 x 10 | csk | front_latch, lid_display | HW_nut_clasp2 | 2.4 | 158, -8.7, 38.5 | +Y | clamshell | clasp to the lid skirt; nut held from inside the skirt |
| `door_pin` | F | 1.75 mm filament x 148.3 | bent end | lid_audio, audio_door | HW_door_pin | 0 | 289.2, -3.5, 48.5 | +Y | audio | door hinge pin: a length of printer filament pushed in from the lid's front edge; its end is bent over into a recess |
| `dbezel1` | P | M3 x 10 | csk | door_bezel | lid_audio | 6 | 188.5, 11.5, 46.5 | +Z | audio | door bezel stile to the lid |
| `dbezel2` | P | M3 x 10 | csk | door_bezel | lid_audio | 6 | 188.5, 141.5, 46.5 | +Z | audio | door bezel stile to the lid |
| `strip1` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 155.65, 8.8, 46.5 | +Z | controls | strip end of the fascia to the lid, visible screw; heat-set insert, as the bezel's four |
| `strip2` | I | M3 x 10 | csk | lcd_bezel | lid_display | 5.7 | 175.65, 144.2, 46.5 | +Z | controls | strip end of the fascia to the lid, visible screw; heat-set insert, as the bezel's four |
| `dial1` | P | M3 x 10 | csk | dial_carrier | lid_display | 7.9 | 165.65, 40.5, 58.9 | +Z | controls | dial carrier to a post on the lid's back wall |
| `dial2` | P | M3 x 10 | csk | dial_carrier | lid_display | 7.9 | 165.65, 63.5, 58.9 | +Z | controls | dial carrier to a post on the lid's back wall |
| `board1` | P | M3 x 10 | csk | switch_tray | lid_display | 7.9 | 158.65, 72, 59.1 | +Z | controls | switch tray to a post on the lid's back wall |
| `board2` | P | M3 x 10 | csk | switch_tray | lid_display | 7.9 | 172.65, 136, 59.1 | +Z | controls | switch tray to a post on the lid's back wall |
| `kbbtn_l` | P | M3 x 16 | btn | - | base | 16 | 8, 49.5, 41.8 | -Z | keyboard | keyboard turn button: tighten fully onto the boss; the button stays free to turn |
| `kbbtn_r` | P | M3 x 16 | btn | - | base | 16 | 288, 49.5, 41.8 | -Z | keyboard | keyboard turn button: tighten fully onto the boss; the button stays free to turn |
| `sdhatch` | N | M3 x 10 | csk | sd_hatch | base | 2.4 | 102, 149, -2 | +Z | service | microSD hatch; the one screw to undo to change the card |

Type P joints with less than 5 mm of thread (0): .
Test piece T2 shows what a short thread holds.

# Kernel checks

Generated from `evidence/checks.json` and `evidence/clearances.json`. Geometry revision `c3d1cdafdc`.
Raw replies: `evidence/raw/<script>.json`. A check passes when every overlap the kernel reports matches a named rule
(the allow-list in `evidence.py`) and nothing was left unchecked or truncated.

## Interference

| Script | States or samples | Passed | Overlaps allowed, by rule |
|---|---|---|---|
| `chk_cable_flex` | 5 | 5 | detent in transit: 6, thread forming: 175 |
| `chk_keys` | 1 | 1 | switch travel: 4, thread forming: 35 |
| `chk_static1` | 5 | 5 | thread forming: 175 |
| `chk_static2` | 5 | 5 | thread forming: 175 |
| `chk_static3` | 4 | 4 | detent in transit: 2, thread forming: 140 |
| `chk_sweep_audio_echo` | 12 | 12 | thread forming: 420 |
| `chk_sweep_audio_r4` | 12 | 12 | thread forming: 420 |
| `chk_sweep_door_echo` | 9 | 9 | thread forming: 315 |
| `chk_sweep_door_r4` | 9 | 9 | thread forming: 315 |
| `chk_sweep_keyboard` | 10 | 10 | thread forming: 350 |
| `chk_sweep_lid` | 24 | 24 | designed stop: 2, detent in transit: 38, thread forming: 840 |
| `chk_sweep_slides` | 17 | 17 | detent in transit: 14, thread forming: 595 |

Total: 113 interference checks, 113 passed, 0 failed.

### Every state and sample

| Script | State | Bodies checked | Overlaps reported | Passed |
|---|---|---|---|---|
| `chk_cable_flex` | cable at lid 0 | 179 | 35 | yes |
| `chk_cable_flex` | cable at lid 30 | 179 | 37 | yes |
| `chk_cable_flex` | cable at lid 60 | 179 | 37 | yes |
| `chk_cable_flex` | cable at lid 90 | 179 | 37 | yes |
| `chk_cable_flex` | cable at lid 115 | 179 | 35 | yes |
| `chk_keys` | all four keys pressed 0.3 mm (0.1 free play + 0.2 of switch travel) | 179 | 39 | yes |
| `chk_static1` | closed | 179 | 35 | yes |
| `chk_static1` | closed, Echo Mini | 179 | 35 | yes |
| `chk_static1` | closed, no player | 177 | 35 | yes |
| `chk_static1` | closed, shutters open, cables in | 185 | 35 | yes |
| `chk_static1` | closed, bar out | 179 | 35 | yes |
| `chk_static2` | open 115, bar out | 179 | 35 | yes |
| `chk_static2` | open 115, bar stowed | 179 | 35 | yes |
| `chk_static2` | open 115, bar out, door open, R4 | 179 | 35 | yes |
| `chk_static2` | open 115, bar out, door open, Echo Mini | 179 | 35 | yes |
| `chk_static2` | open 115, bar out, door open, bay empty | 177 | 35 | yes |
| `chk_static3` | open 115, bar out, latches open, keyboard out | 179 | 35 | yes |
| `chk_static3` | open 115, bar out, cartridge out | 179 | 35 | yes |
| `chk_static3` | open 115, bar out, shutters open, cables in | 185 | 35 | yes |
| `chk_static3` | open 60, bar out | 179 | 37 | yes |
| `chk_sweep_audio_echo` | echo: door open 90 | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 6 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 12 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 18 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 24 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 30 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 3 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 6 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 9 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 12 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert drawn 3 mm off its lugs | 179 | 35 | yes |
| `chk_sweep_audio_echo` | echo: insert lifted 40 mm clear | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: door open 90 | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 6 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 12 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 18 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 24 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 30 mm out of its insert | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 3 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 6 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 9 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 12 deg about its lugs (tab pressed) | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert drawn 3 mm off its lugs | 179 | 35 | yes |
| `chk_sweep_audio_r4` | r4: insert lifted 40 mm clear | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 10, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 20, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 30, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 40, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 50, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 60, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 70, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 80, echo | 179 | 35 | yes |
| `chk_sweep_door_echo` | door 90, echo | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 10, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 20, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 30, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 40, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 50, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 60, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 70, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 80, r4 | 179 | 35 | yes |
| `chk_sweep_door_r4` | door 90, r4 | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 15 deg | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 30 deg | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 45 deg | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 60 deg | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 8 mm | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 16 mm | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 24 mm | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 32 mm | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 40 mm | 179 | 35 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 48 mm | 179 | 35 | yes |
| `chk_sweep_lid` | lid 5 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 10 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 15 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 20 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 25 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 30 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 35 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 40 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 45 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 50 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 55 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 60 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 65 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 70 | 178 | 35 | yes |
| `chk_sweep_lid` | lid 75 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 80 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 85 | 178 | 35 | yes |
| `chk_sweep_lid` | lid 90 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 95 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 100 | 178 | 35 | yes |
| `chk_sweep_lid` | lid 105 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 110 | 178 | 37 | yes |
| `chk_sweep_lid` | lid 115 | 178 | 35 | yes |
| `chk_sweep_lid` | lid 116 (1 deg past the stop: the stop rib, and the pawls 1 deg out of their notch, must be the only overlaps) | 178 | 37 | yes |
| `chk_sweep_slides` | bar 11 mm | 179 | 37 | yes |
| `chk_sweep_slides` | bar 22 mm | 179 | 37 | yes |
| `chk_sweep_slides` | bar 33 mm | 179 | 37 | yes |
| `chk_sweep_slides` | bar 44 mm | 179 | 37 | yes |
| `chk_sweep_slides` | bar 55 mm | 179 | 35 | yes |
| `chk_sweep_slides` | shutters 25 % open | 179 | 37 | yes |
| `chk_sweep_slides` | shutters 50 % open | 179 | 37 | yes |
| `chk_sweep_slides` | shutters 75 % open | 179 | 37 | yes |
| `chk_sweep_slides` | shutters 100 % open | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 25 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 50 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 75 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 100 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 125 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 150 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 175 mm out | 179 | 35 | yes |
| `chk_sweep_slides` | cartridge 200 mm out | 179 | 35 | yes |

## Minimum clearances

The smallest distance the kernel found between two groups of bodies, in the state named. 'Need' is the least the design
allows. Pairs that touch by design are listed, not counted. 'More than 6' means nothing came within the 6 mm searched.

| Check | Smallest gap (mm) | Between | Need (mm) | Passed | Touching by design |
|---|---|---|---|---|---|
| keycaps to everything on the shut lid's face (bezel, strip, dial, keys, door, LCD) | 1.40 | knob / PROXY_th40 | 1.3 | yes | - |
| keyboard to the shut lid's skirt (sideways) | 1.00 | lid_display / PROXY_th40 | 0.5 | yes | - |
| keyboard to its latches, decks and name plate | 0.50 | kb_latch_r / PROXY_th40 | 0.25 | yes | - |
| LCD to bezel, lid and strip (it stands on four lid posts behind its pillars; its cable plugs into it) | 0.15 | lid_display / PROXY_lcd | 0.1 | yes | - |
| R4 to door, window pads and insert | 0.20 | insert_r4 / PROXY_hiby_r4 | 0.15 | yes | - |
| Pi to base, deck posts, panels (it stands on four standoffs and under four posts) | 0.17 | deck_pi / PROXY_pi2b | 0.15 | yes | base / PROXY_pi2b |
| power bank to cartridge and deck | 0.40 | bank_carrier / PROXY_power_bank | 0.3 | yes | - |
| shutters to their tracks, grooves and panels | 0.20 | shutter_rear / track_rear | 0.15 | yes | - |
| stabilizer rails to gibs and floor slots, stowed | 0.20 | base_plinth / rail_l | 0.15 | yes | - |
| screws and nuts to bought hardware | 0.20 | PROXY_th40 / HW_scr_keel3 | 0.15 | yes | PROXY_ctrl_board / HW_scr_board1; PROXY_ctrl_board / HW_scr_board2 |
| shut lid to name plate, decks, rear rail and cable post | 0.70 | base_rail / lid_spine | 0.5 | yes | - |
| cable in the guide to guide walls and cover | 0.50 | base_rail / PROXY_ffc_base | 0 | yes | deck_pi / PROXY_ffc_base; name_plate / PROXY_ffc_base |
| Echo Mini to door, window pads and insert | 0.50 | insert_echo / PROXY_echo_mini | 0.15 | yes | - |
| native plugs to openings, track plates and each other | 0.50 | io_side / PROXY_plug_usb1a | 0.5 | yes | - |
| stabilizer rails to gibs and floor slots, deployed | 0.20 | base_plinth / rail_l | 0.15 | yes | - |
| flexing cable to hinge, chamber and guide, lid 0 | 0.39 | lid_display / PROXY_ffc_flex_000 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 30 | 0.36 | lid_display / PROXY_ffc_flex_030 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 60 | 0.34 | lid_display / PROXY_ffc_flex_060 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 90 | 0.47 | lid_display / PROXY_ffc_flex_090 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 115 | 0.61 | lid_display / PROXY_ffc_flex_115 | 0.2 | yes | - |

Total: 20 clearance checks, 20 passed.

# Kernel checks

Generated from `evidence/checks.json` and `evidence/clearances.json`. Geometry revision `05d2636b0e`.
Raw replies: `evidence/raw/<script>.json`. A check passes when every overlap the kernel reports matches a named rule
(ENGINEERING_REVIEW section 11) and nothing was left unchecked or truncated.

## Interference

| Script | States or samples | Passed | Overlaps allowed, by rule |
|---|---|---|---|
| `chk_cable_flex` | 5 | 5 | detent in transit: 6, thread forming: 310 |
| `chk_interlock` | 2 | 2 | interlock demonstration: 2, thread forming: 124 |
| `chk_keys` | 1 | 1 | switch travel: 4, thread forming: 62 |
| `chk_static1` | 5 | 5 | thread forming: 310 |
| `chk_static2` | 5 | 5 | thread forming: 310 |
| `chk_static3` | 4 | 4 | detent in transit: 2, thread forming: 248 |
| `chk_sweep_audio_echo` | 12 | 12 | thread forming: 744 |
| `chk_sweep_audio_r4` | 12 | 12 | thread forming: 744 |
| `chk_sweep_door_echo` | 9 | 9 | thread forming: 558 |
| `chk_sweep_door_r4` | 9 | 9 | thread forming: 558 |
| `chk_sweep_keyboard` | 9 | 9 | thread forming: 558 |
| `chk_sweep_lid` | 24 | 24 | designed stop: 2, detent in transit: 38, thread forming: 1488 |
| `chk_sweep_slides` | 17 | 17 | detent in transit: 14, thread forming: 1054 |

Total: 114 interference checks, 114 passed, 0 failed.

### Every state and sample

| Script | State | Bodies checked | Overlaps reported | Passed |
|---|---|---|---|---|
| `chk_cable_flex` | cable at lid 0 | 192 | 62 | yes |
| `chk_cable_flex` | cable at lid 30 | 192 | 64 | yes |
| `chk_cable_flex` | cable at lid 60 | 192 | 64 | yes |
| `chk_cable_flex` | cable at lid 90 | 192 | 64 | yes |
| `chk_cable_flex` | cable at lid 115 | 192 | 62 | yes |
| `chk_interlock` | bar stowed, latches 2 deg short of the block: free | 192 | 62 | yes |
| `chk_interlock` | bar stowed, latches 2 deg past the block: must hit the rail | 192 | 64 | yes |
| `chk_keys` | all four keys pressed 0.3 mm (0.1 free play + 0.2 of switch travel) | 192 | 66 | yes |
| `chk_static1` | closed | 192 | 62 | yes |
| `chk_static1` | closed, Echo Mini | 192 | 62 | yes |
| `chk_static1` | closed, no player | 190 | 62 | yes |
| `chk_static1` | closed, shutters open, cables in | 198 | 62 | yes |
| `chk_static1` | closed, bar out | 192 | 62 | yes |
| `chk_static2` | open 115, bar out | 192 | 62 | yes |
| `chk_static2` | open 115, bar stowed | 192 | 62 | yes |
| `chk_static2` | open 115, bar out, door open, R4 | 192 | 62 | yes |
| `chk_static2` | open 115, bar out, door open, Echo Mini | 192 | 62 | yes |
| `chk_static2` | open 115, bar out, door open, bay empty | 190 | 62 | yes |
| `chk_static3` | open 115, bar out, latches open, keyboard out | 192 | 62 | yes |
| `chk_static3` | open 115, bar out, cartridge out | 192 | 62 | yes |
| `chk_static3` | open 115, bar out, shutters open, cables in | 198 | 62 | yes |
| `chk_static3` | open 60, bar out | 192 | 64 | yes |
| `chk_sweep_audio_echo` | echo: door open 90 | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 6 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 12 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 18 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 24 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 30 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 3 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 6 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 9 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 12 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert drawn 3 mm off its lugs | 192 | 62 | yes |
| `chk_sweep_audio_echo` | echo: insert lifted 40 mm clear | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: door open 90 | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 6 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 12 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 18 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 24 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 30 mm out of its insert | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 3 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 6 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 9 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 12 deg about its lugs (tab pressed) | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert drawn 3 mm off its lugs | 192 | 62 | yes |
| `chk_sweep_audio_r4` | r4: insert lifted 40 mm clear | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 10, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 20, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 30, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 40, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 50, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 60, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 70, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 80, echo | 192 | 62 | yes |
| `chk_sweep_door_echo` | door 90, echo | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 10, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 20, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 30, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 40, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 50, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 60, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 70, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 80, r4 | 192 | 62 | yes |
| `chk_sweep_door_r4` | door 90, r4 | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 15 deg | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 30 deg | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 45 deg | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, bar out, latches 60 deg | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 8 mm | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 16 mm | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 24 mm | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 32 mm | 192 | 62 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 40 mm | 192 | 62 | yes |
| `chk_sweep_lid` | lid 5 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 10 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 15 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 20 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 25 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 30 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 35 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 40 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 45 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 50 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 55 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 60 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 65 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 70 | 191 | 62 | yes |
| `chk_sweep_lid` | lid 75 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 80 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 85 | 191 | 62 | yes |
| `chk_sweep_lid` | lid 90 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 95 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 100 | 191 | 62 | yes |
| `chk_sweep_lid` | lid 105 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 110 | 191 | 64 | yes |
| `chk_sweep_lid` | lid 115 | 191 | 62 | yes |
| `chk_sweep_lid` | lid 116 (1 deg past the stop: the stop rib, and the pawls 1 deg out of their notch, must be the only overlaps) | 191 | 64 | yes |
| `chk_sweep_slides` | bar 11 mm | 192 | 64 | yes |
| `chk_sweep_slides` | bar 22 mm | 192 | 64 | yes |
| `chk_sweep_slides` | bar 33 mm | 192 | 64 | yes |
| `chk_sweep_slides` | bar 44 mm | 192 | 64 | yes |
| `chk_sweep_slides` | bar 55 mm | 192 | 62 | yes |
| `chk_sweep_slides` | shutters 25 % open | 192 | 64 | yes |
| `chk_sweep_slides` | shutters 50 % open | 192 | 64 | yes |
| `chk_sweep_slides` | shutters 75 % open | 192 | 64 | yes |
| `chk_sweep_slides` | shutters 100 % open | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 25 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 50 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 75 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 100 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 125 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 150 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 175 mm out | 192 | 62 | yes |
| `chk_sweep_slides` | cartridge 200 mm out | 192 | 62 | yes |

## Minimum clearances

The smallest distance the kernel found between two groups of bodies, in the state named. 'Need' is the least the design
allows. Pairs that touch by design are listed, not counted. 'More than 6' means nothing came within the 6 mm searched.

| Check | Smallest gap (mm) | Between | Need (mm) | Passed | Touching by design |
|---|---|---|---|---|---|
| keycaps to everything on the shut lid's face (bezel, strip, dial, keys, door, LCD) | 1.40 | knob / PROXY_th40 | 1.3 | yes | - |
| keyboard to the shut lid's skirt (sideways) | 1.00 | lid_display / PROXY_th40 | 0.5 | yes | - |
| keyboard to its latches, decks and name plate | 0.50 | kb_latch_l / PROXY_th40 | 0.25 | yes | - |
| LCD to bezel, lid and strip (it touches only its two carrier bars; its cable plugs into it) | 0.30 | lcd_bezel / PROXY_lcd | 0.25 | yes | - |
| R4 to door, window pads and insert | 0.20 | insert_r4 / PROXY_hiby_r4 | 0.15 | yes | - |
| Pi to base, deck posts, panels (it stands on four standoffs and under four posts) | 0.17 | deck_pi / PROXY_pi2b | 0.15 | yes | base / PROXY_pi2b |
| power bank to cartridge and deck | 0.40 | bank_carrier / PROXY_power_bank | 0.3 | yes | - |
| shutters to their tracks, grooves and panels | 0.20 | shutter_rear / track_rear | 0.15 | yes | - |
| stabilizer rails to gibs and floor slots, stowed | 0.20 | base_plinth / rail_l | 0.15 | yes | - |
| screws and nuts to bought hardware | 0.20 | PROXY_th40 / HW_scr_keel5 | 0.15 | yes | PROXY_ctrl_board / HW_scr_board1; PROXY_ctrl_board / HW_scr_board2; PROXY_lcd / HW_scr_lcd_l1; PROXY_lcd / HW_scr_lcd_l2; PROXY_lcd / HW_scr_lcd_r1; PROXY_lcd / HW_scr_lcd_r2 |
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

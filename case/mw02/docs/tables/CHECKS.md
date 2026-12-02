# Kernel checks

Generated from `evidence/checks.json` and `evidence/clearances.json`. Geometry revision `a026d34ef2`.
Raw replies: `evidence/raw/<script>.json`. A check passes when every overlap the kernel reports matches a named rule
(the allow-list in `evidence.py`) and nothing was left unchecked or truncated.

## Interference

| Script | States or samples | Passed | Overlaps allowed, by rule |
|---|---|---|---|
| `chk_cable_flex` | 5 | 5 | detent in transit: 6, thread forming: 235 |
| `chk_keys` | 1 | 1 | switch travel: 4, thread forming: 47 |
| `chk_static1` | 5 | 5 | thread forming: 235 |
| `chk_static2` | 5 | 5 | thread forming: 235 |
| `chk_static3` | 2 | 2 | detent in transit: 2, thread forming: 94 |
| `chk_sweep_audio_echo` | 12 | 12 | thread forming: 564 |
| `chk_sweep_audio_r4` | 12 | 12 | thread forming: 564 |
| `chk_sweep_door_echo` | 9 | 9 | thread forming: 423 |
| `chk_sweep_door_r4` | 9 | 9 | thread forming: 423 |
| `chk_sweep_keyboard` | 10 | 10 | thread forming: 470 |
| `chk_sweep_lid` | 24 | 24 | designed stop: 2, detent in transit: 38, thread forming: 1128 |
| `chk_sweep_slides` | 8 | 8 | thread forming: 376 |

Total: 102 interference checks, 102 passed, 0 failed.

### Every state and sample

| Script | State | Bodies checked | Overlaps reported | Passed |
|---|---|---|---|---|
| `chk_cable_flex` | cable at lid 0 | 123 | 47 | yes |
| `chk_cable_flex` | cable at lid 30 | 123 | 49 | yes |
| `chk_cable_flex` | cable at lid 60 | 123 | 49 | yes |
| `chk_cable_flex` | cable at lid 90 | 123 | 49 | yes |
| `chk_cable_flex` | cable at lid 115 | 123 | 47 | yes |
| `chk_keys` | all four keys pressed 0.3 mm (0.1 free play + 0.2 of switch travel) | 123 | 51 | yes |
| `chk_static1` | closed | 123 | 47 | yes |
| `chk_static1` | closed, Echo Mini | 123 | 47 | yes |
| `chk_static1` | closed, no player | 121 | 47 | yes |
| `chk_static1` | closed, cables in | 129 | 47 | yes |
| `chk_static1` | open 115 | 123 | 47 | yes |
| `chk_static2` | open 115, door open, R4 | 123 | 47 | yes |
| `chk_static2` | open 115, door open, Echo Mini | 123 | 47 | yes |
| `chk_static2` | open 115, door open, bay empty | 121 | 47 | yes |
| `chk_static2` | open 115, latches open, keyboard out | 123 | 47 | yes |
| `chk_static2` | open 115, cartridge out | 123 | 47 | yes |
| `chk_static3` | open 115, cables in | 129 | 47 | yes |
| `chk_static3` | open 60 | 123 | 49 | yes |
| `chk_sweep_audio_echo` | echo: door open 90 | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 6 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 12 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 18 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 24 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: player lifted 30 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 3 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 6 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 9 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert tipped 12 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert drawn 3 mm off its lugs | 123 | 47 | yes |
| `chk_sweep_audio_echo` | echo: insert lifted 40 mm clear | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: door open 90 | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 6 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 12 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 18 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 24 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: player lifted 30 mm out of its insert | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 3 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 6 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 9 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert tipped 12 deg about its lugs (tab pressed) | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert drawn 3 mm off its lugs | 123 | 47 | yes |
| `chk_sweep_audio_r4` | r4: insert lifted 40 mm clear | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 10, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 20, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 30, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 40, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 50, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 60, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 70, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 80, echo | 123 | 47 | yes |
| `chk_sweep_door_echo` | door 90, echo | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 10, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 20, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 30, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 40, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 50, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 60, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 70, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 80, r4 | 123 | 47 | yes |
| `chk_sweep_door_r4` | door 90, r4 | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, latches 15 deg | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, latches 30 deg | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, latches 45 deg | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, latches 60 deg | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 8 mm | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 16 mm | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 24 mm | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 32 mm | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 40 mm | 123 | 47 | yes |
| `chk_sweep_keyboard` | lid open, keyboard lifted 48 mm | 123 | 47 | yes |
| `chk_sweep_lid` | lid 5 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 10 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 15 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 20 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 25 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 30 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 35 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 40 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 45 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 50 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 55 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 60 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 65 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 70 | 122 | 47 | yes |
| `chk_sweep_lid` | lid 75 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 80 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 85 | 122 | 47 | yes |
| `chk_sweep_lid` | lid 90 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 95 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 100 | 122 | 47 | yes |
| `chk_sweep_lid` | lid 105 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 110 | 122 | 49 | yes |
| `chk_sweep_lid` | lid 115 | 122 | 47 | yes |
| `chk_sweep_lid` | lid 116 (1 deg past the stop: the stop rib, and the pawls 1 deg out of their notch, must be the only overlaps) | 122 | 49 | yes |
| `chk_sweep_slides` | cartridge 25 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 50 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 75 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 100 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 125 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 150 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 175 mm out | 123 | 47 | yes |
| `chk_sweep_slides` | cartridge 200 mm out | 123 | 47 | yes |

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
| screws and nuts to bought hardware | 0.20 | PROXY_th40 / HW_scr_keel3 | 0.15 | yes | - |
| shut lid to name plate, decks, rear rail and cable post | 0.70 | base_rail / lid_spine | 0.5 | yes | - |
| cable in the guide to guide walls and cover | 0.70 | ffc_cover / PROXY_ffc_base | 0 | yes | deck_pi / PROXY_ffc_base |
| Echo Mini to door, window pads and insert | 0.50 | insert_echo / PROXY_echo_mini | 0.15 | yes | - |
| native plugs to openings, windows and each other | 0.50 | io_side / PROXY_plug_usb1a | 0.5 | yes | - |
| flexing cable to hinge, chamber and guide, lid 0 | 0.39 | lid_display / PROXY_ffc_flex_000 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 30 | 0.36 | lid_display / PROXY_ffc_flex_030 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 60 | 0.34 | lid_display / PROXY_ffc_flex_060 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 90 | 0.47 | lid_display / PROXY_ffc_flex_090 | 0.2 | yes | - |
| flexing cable to hinge, chamber and guide, lid 115 | 0.61 | lid_display / PROXY_ffc_flex_115 | 0.2 | yes | - |

Total: 17 clearance checks, 17 passed.

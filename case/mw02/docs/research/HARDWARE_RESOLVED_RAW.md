# Hardware resolved (raw) - owner-measurement rows against drawings and models

Compiled 2026-12-01 by web lookup and by reading official CAD files. Nothing here was measured on a physical part.
Companion to `HARDWARE_LOOKUP.md` (2026-11-30); row numbers are those of `../OWNER_MEASUREMENTS.md`.

## How the numbers were obtained

- **Pi DXF** = Raspberry Pi's own Model B+ drawing, RPI-BPLUS-V1_2, as DXF:
  https://pip-assets.raspberrypi.com/categories/576-raspberry-pi-model-b/documents/RP-008352-DS-1-raspberry-pi-b-plus-mechanical-drawing.dxf
  (PDF twin: .../RP-008351-DS-1-raspberry-pi-b-plus-mechanical-drawing.pdf). The DXF has layers BOARD, TOP_COMPONENTS and
  BOTTOM_COMPONENTS in mm with the origin at the board corner by the micro-USB / microSD end. Component outlines were read
  out as coordinates with a small text parser, so overhangs are the drawn outline, not pixel scaling. The Pi 2B is stated
  by Raspberry Pi to be form-factor identical to the B+ (see HARDWARE_LOOKUP 2.1). The DXF carries no heights.
- **WS STEP** = Waveshare's own 3D model, `5inch-dsi-lcd_asm.stp` (Creo, dated 2024-05-17, sub-assembly named
  `5INCH_DSI_LCD_V2_2_ASM`, i.e. Rev2.2): https://files.waveshare.com/upload/e/ed/5inch_DSI_LCD_3D_Drawing.zip
  Read by parsing the STEP text (assembly transforms applied, extents taken from true vertices). No CAD kernel was used,
  so values are vertex extents of each part, good to 0.01 but blind to anything not modelled.
- **WS PDF** = https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch%20DSI%20LCD.pdf (opened and read).

Confidence tags: **MFR-CAD** (number read from the maker's CAD file), **MFR-DWG** (printed dimension on the maker's
drawing), **MFR-PAGE** (maker's page or manual), **MFR-SCALED** (scaled from a maker line drawing, +/- stated),
**3P** (single third-party claim), **3P-x2** (two independent third parties agree), *(excerpt)* (page refused fetching;
search excerpt only).

## (a) The 46 rows

Status: **RESOLVED** = owner need not measure (confirm at first fit); **PARTLY** = narrowed, a check remains;
**MEASURE** = still needs the owner.

| # | Parameter | Now | Status | Value found | Source | Confidence |
|---|---|---|---|---|---|---|
| 1 | `pi_pcb_t` | 1.4 | MEASURE | Not on the drawing or DXF. Third parties disagree: 1.4 and 1.6 are both quoted. Stays inside the permitted 1.2 to 1.6 either way. | element14 thread (search excerpt): https://community.element14.com/products/raspberry-pi/f/forum/6960/thickness-of-raspberrypi3-pcb | 3P *(excerpt)*, conflicting |
| 2 | `pi_jack_over` | 2.5 | RESOLVED | **2.50**. Jack body x 50.0 to 57.0 (7.0 wide, centre 53.5), barrel 6.0 wide drawn to y = -2.50. | Pi DXF | MFR-CAD |
| 3 | `pi_hdmi_over` | 1.2 | RESOLVED, **differs** | **1.50**. HDMI shell x 24.75 to 39.25 (14.5 wide, centre 32.0), drawn to y = -1.50, 12.15 deep. Inside the permitted 0.7 to 1.7. | Pi DXF | MFR-CAD |
| 4 | `pi_sd_over` | 2.3 | RESOLVED | **2.33**. Card outline drawn from x = -2.33 to 0.47; socket x 0.47 to 14.53. | Pi DXF, BOTTOM_COMPONENTS | MFR-CAD (drawn card; a real card can differ by its lip) |
| 5 | `pi_sd_y` | 28 | RESOLVED | **28.0** from the micro-USB / HDMI long edge. Card y 22.5 to 33.5 (11.0 wide); socket y 22.28 to 35.38. | Pi DXF | MFR-CAD |
| 6 | under / over board | 5.0 / 18 | PARTLY | Above the board: USB 16.0 is the tallest (drawing). Below: no maker figure; one unofficial guide says 2.5 to 3.0 for the microSD socket and solder joints, under the 4.5 limit. Heatsink is owner-specific. | Pi PDF; https://salivity.github.io/sbc/article/raspberry-pi-model-b-board-dimensions-guide | MFR-DWG (above) / 3P *(excerpt)* (below) |
| 7 | `lcd_rear_clr` | 5 | RESOLVED, **differs** | **5.68** above the PCB rear face: the DSI connector (`DISPLAY_CAM`), which is 1.68 proud of the 4.00 pillars. Next tallest are the two FPC connectors at 2.00; everything else is 1.5 or less. | WS STEP | MFR-CAD |
| 8 | `lcd_stack` | 9.0 | RESOLVED | **9.00** = touch + LCD 5.40, foam (`EVA-SPONG`) 2.00, PCB 1.60. Matches the 9.00 on the PDF. | WS STEP; WS PDF | MFR-CAD + MFR-DWG |
| 9 | `lcd_pillar` | 4.0 | RESOLVED | **4.00**, part name `SMTSO-M2_5-4ET` (SMT standoff, M2.5, 4 long), 5.5 outside diameter, 8 off. Overall 13.00. Screws: the product page lists a screws pack; count in the box not stated. | WS STEP; WS PDF; https://www.waveshare.com/5inch-dsi-lcd.htm | MFR-CAD + MFR-DWG |
| 10 | `lcd_mass` | 150 | MEASURE | No net mass found. 0.208 kg on the product page is a shipping weight. | - | NOT FOUND |
| 11 | `lcd_dsi_from_left` | 107 | RESOLVED | **106.6** (connector centre 14.4 from the right PCB edge, back view). Body 5.07 x 22.40, long axis parallel to the 76 edges. | WS STEP | MFR-CAD |
| 12 | `lcd_dsi_from_top` | 37 | RESOLVED, **differs** | **38.0**, exactly on the PCB's horizontal centreline (body spans 26.8 to 49.2 from the top edge). Cable leaves perpendicular to the PCB (top-entry connector 5.68 tall). **Contact side not determined from the model: still a look.** | WS STEP | MFR-CAD; contact side MEASURE |
| 13 | Pi DISPLAY contacts | USB end | RESOLVED | Contacts face the USB / Ethernet end. Connector body x 1.50 to 5.45 from the microSD-end edge (centre 3.48), y 16.8 to 39.2 (22.4 long, centre 28.0). | https://www.raspberrypi.com/documentation/accessories/display.html ; Pi DXF | MFR-PAGE; MFR-CAD |
| 14 | `ffc_t, ffc_stiff` | 0.3 / 15 | PARTLY | Generic 15-way 1.0 pitch cable: 0.29 to 0.34 at the contact end, stiffener **10** long (not 15), width 16.0. Waveshare publishes nothing for its own cable beyond "50 mm, opposite sides". | https://www.we-online.com/components/products/datasheet/686715050001.pdf | MFR-DWG (Wurth, not the supplied cable) |
| 15 | HiBy R4 positions | edges only | MEASURE | Edges confirmed by the manual; no dimension drawing, no orthographic image, no proven printable model. | https://guide.hiby.com/en/docs/products/audio_player/hiby_r4/guide | NOT FOUND |
| 16 | owner's plugs | right-angle | MEASURE | Owner-specific parts. | - | - |
| 17 | Echo Mini positions | 3P edges | RESOLVED (edges), PARTLY (positions) | Edges now from FiiO's Quick Start Guide. Top, left to right: power, vol+/prev and vol-/next (one rocker), play, menu, return. Left, top down: microSD, USB-C, lanyard hole. Right, top down: reset hole, 3.5, 4.4. Bottom: nothing. Positions in section (c). | http://fiio-instruction.oss-us-west-1.aliyuncs.com/%E5%BF%AB%E9%80%9F%E5%85%A5%E9%97%A8/2025/ECHO%20MINI%20EN.pdf (linked from fiio.com/echomini_faq) | MFR-PAGE (edges); MFR-SCALED +/- 2 (positions) |
| 18 | `kb_case_h` | 20 | MEASURE | Only the overall 35 is published, and nobody says what it includes. | - | NOT FOUND |
| 19 | `kb_h` | 35.0 | MEASURE | As row 18. | - | NOT FOUND |
| 20 | `kb_l, kb_w` | 258 x 97 | PARTLY | 258 x 97 x 35 on Epomaker's page and in reviews. Corner radius and wall draft not published. | https://epomaker.com/products/epomaker-th40 | MFR-PAGE *(excerpt)*; radius NOT FOUND |
| 21 | USB-C and mode switch | unknown | PARTLY | Rear edge, at the **left end** ("top left side facing away from the user"), switch and a flush USB-C side by side, both on a daughterboard in the bottom shell, so low on the wall. No mm. Consistent with the 12 to 52 placeholder but does not confirm it. | https://techpowerup.com/review/epomaker-th40-wireless-mechanical-keyboard/3.html | 3P *(excerpt)* |
| 22 | strap loop | no relief | PARTLY, **design consequence** | The strap unscrews; the plastic loop is moulded to the case and is **not removable**. It sits at the left edge, toward the bottom. Protrusion and position in mm not published. A relief in the pocket's left wall is therefore required, not optional. | https://www.notebookcheck.net/Epomaker-TH40-mechanical-keyboard-hands-on-review-Tiny-keyboard-hides-big-keyboard-energy.916447.0.html ; https://aphnetworks.com/reviews/epomaker-th40/2 | 3P-x2 |
| 23 | `bank_l` | 122 | PARTLY (owner's choice) | Best-documented fit, Nitecore NB10000 (first generation): **121.9**. | https://www.nitecore.com/storage/images/album/uploads/FLASHLIGHTS/download/nb10000.pdf | MFR-PAGE |
| 24 | `bank_w` | 60 | PARTLY | Same bank: **59**. | same | MFR-PAGE |
| 25 | `bank_t` | 16 | PARTLY, **differs** | Same bank: **10.6**. | same | MFR-PAGE |
| 26 | `bank_mass` | 220 | PARTLY, **differs** | Same bank: **150 g**. Port position on the end face (USB-A, USB-C and button all on one end): mm NOT FOUND. | same | MFR-PAGE |
| 27-40 | cable overmoulds `plug_*` | various | MEASURE | The owner's own cables; overmoulds are not standardised. Useful fixed facts from the Pi DXF for the openings: USB shells drawn to 2.00 past the board edge (centres y 29 and 47), Ethernet to 2.00 past (y 2.5 to 18.0), micro-USB body 0.60 past with a flange to 1.22 (x 6.58 to 14.62, centre 10.6). | Pi DXF | MFR-CAD (receptacles only) |
| 41 | receiver / adapters | 6.5 out, 14 x 5 | MEASURE | Owner-specific parts. | - | - |
| 42 | `tact_h` and EC11 | 5 | MEASURE (purchase check) | See HARDWARE_LOOKUP 12; depends on the part bought. | - | - |
| 43 | `hinge_mu` | 0.25 | MEASURE | Coupon test. | - | - |
| 44 | `print_E` | 1800 | MEASURE | Coupon test. | - | - |
| 45 | `print_sy` | 34 | MEASURE | Coupon test. | - | - |
| 46 | `rho_print` | 0.7 | MEASURE | Weigh the prints. | - | - |

Counts: 11 rows resolved (2, 3, 4, 5, 7, 8, 9, 11, 12, 13, and 17 for edges), 9 narrowed (6, 14, 20, 21, 22, 23 to 26),
26 still with the owner (1, 10, 15, 16, 18, 19, 27 to 46). Of those 26, fourteen are the owner's own cables and five are
print or purchase checks that no drawing can settle.

## (b) Extra facts read from the official CAD (not rows, but they move geometry)

### Raspberry Pi B+ / 2B (Pi DXF, MFR-CAD; origin at the corner nearest micro-USB and microSD, x along the 85 edge)

| Feature | Outline | Past the board edge |
|---|---|---|
| Board | 85.0 x 56.0; 4 holes on 58 x 49, 3.5 from the edges | - |
| micro-USB power | x 6.85 to 14.35 (body 7.5), flange x 6.58 to 14.62 | body 0.60, flange 1.22 |
| HDMI | x 24.75 to 39.25 | 1.50 |
| A/V jack | body x 50.0 to 57.0; barrel x 50.5 to 56.5 | 2.50 |
| Ethernet | y 2.50 to 18.0 (15.5 wide), 21.35 deep | 2.00 |
| USB stack 1 | y 21.65 to 35.57 (13.92 wide), 17.7 deep; lip to y 36.35 | 2.00 |
| USB stack 2 | y 39.65 to 53.57; lip to y 54.35 | 2.00 |
| DSI "DISPLAY" | x 1.50 to 5.45, y 16.8 to 39.2 | none |
| microSD socket (underside) | x 0.47 to 14.53, y 22.28 to 35.38 | card 2.33 |

Heights above the board (PDF, MFR-DWG): USB 16.0, Ethernet 13.5, GPIO 8.5, HDMI 6.5, jack 6, DSI / CSI 5.5.

### Waveshare 5inch DSI LCD Rev2.2 (WS STEP, MFR-CAD; "back view" as in HARDWARE_LOOKUP 1.2)

| Feature | Value |
|---|---|
| PCB | 121.00 x 76.00 x **1.60** |
| Stack, front to back | touch + LCD 5.40; foam 2.00; PCB 1.60; pillars 4.00; total 13.00 |
| Glass | 120.70 wide; top glass edge 0.11 below the top PCB edge; the glass overhangs the bottom PCB edge by about 1.3 (77.2 lens on a 76.0 board) |
| LCD module | 120.70 x 76.80 |
| Pillars | 8 off, 5.5 outside diameter, 4.00 tall. Outer four 113 x 68, 4.00 in from the edges. Inner four 58 x 49: 25.59 from the left and 13.47 from the top and bottom |
| DSI connector | centre 106.6 from the left, 38.0 from the top; body 5.07 x 22.40; **5.68 tall** |
| LCD FPC connector | 23.5 x 6.0, 2.00 tall; 24.6 to 48.1 from the right edge, 30.9 to 36.9 from the top |
| Touch FPC connector | 6.5 x 6.8, 2.00 tall; 16.9 to 23.4 from the left edge, 40.2 to 47.0 from the top |

Handedness check: the pillar pattern (25.59 from the left) and the placement of all three connectors agree with the
dimensioned back view in the PDF.

Design consequence: a carrier bar that sits on the 4.00 pillars must be open, or relieved by at least 1.7 plus clearance,
over the DSI connector (a 5.1 x 22.4 patch centred 14.4 from the PCB's right edge on the centreline, back view).

## (c) Echo Mini positions (MFR-SCALED from FiiO's quick-start line drawing, +/- 2; body 80 x 54.5 x 14.5)

| Feature | Position |
|---|---|
| Power button (top) | 8 to 16 from the left corner |
| Volume rocker (top) | 20 to 37 |
| Play / pause (top) | 40.5 to 48.5 |
| Menu (top) | 52 to 60 |
| Return (top) | 64 to 72 |
| microSD slot (left) | 11.5 to 24.5 down from the top corner |
| USB-C (left) | 26 to 35.5 down (centre about 30.5) |
| Lanyard hole (left) | about 50.5 down |
| Reset hole (right) | about 10.5 down |
| 3.5 mm centre (right) | about 18 down |
| 4.4 mm centre (right) | about 29 down |

The buttons stand slightly proud of the top edge. These are good enough to place generous notches, not to print a
tight-fitting shell. The Printables body model below would be better if its licence allows.

## (d) Power bank against the 126 x 64.5 x 21 bay

| Bank | Size, mass | Ports | Low-current behaviour | Fits |
|---|---|---|---|---|
| Nitecore NB10000 (first generation) | 121.9 x 59 x 10.6, 150 g | USB-A out, USB-C in / out, button; all on one end | Hold the mode button for Low Current Mode (white LED); the manual gives no timeout. One reviewer measured normal mode holding at 0.08 A on USB-A and needing about 0.13 A on USB-C. A Pi 2B at 0.25 to 0.35 A is above both. | Yes |
| Nitecore NB10000 Gen3 (discontinued) | 122.0 x 59.2 x 10.6, 150 g | 2 x USB-C | Automatic only; users report drop-outs on very small loads. Threshold NOT FOUND. | Yes |
| Nitecore NB10000 Gen4 | 116 x 46.8 x 14.5, 143 g | 2 x USB-C on one end | No low-current mode; "hibernates" with no load. Threshold NOT FOUND. | Yes |
| Nitecore Carbo 10000 (first generation) | 124 x 59 x 11.5, 157 g | USB-A + USB-C | Low Current Mode by long press (retailer text) | Yes |
| Nitecore Carbo 10000 Gen2 | 126.5 x 48.0 x 15.8, 170 g | 2 x USB-C | Not documented | **No**, 0.5 too long |
| Voltaic V25 | 80 x 82 x 24, 230 g, 6700 mAh | 2 x USB-A, USB-C | True Always On, no cutoff | **No**, 82 wide and 24 thick |
| Anker models with trickle mode | - | - | Trickle mode times out after 2 h (Anker support text, excerpt) | not suitable |

Sources: https://www.nitecore.com/storage/images/album/uploads/FLASHLIGHTS/download/nb10000.pdf (MFR-PAGE);
https://zeroair.org/2020/05/21/nitecore-nb10000-powerbank-charger-review/ (3P);
https://www.nitecore.com/product/nb10000gen3 and https://www.nitecore.com/product/nb10000gen4 (MFR-PAGE);
https://backpackinglight.com/forums/topic/problems-remote-charging-a-nitecore-tube/ (3P);
https://voltaicsystems.com/V25 (MFR-PAGE).

No maker publishes an auto-off current, and no report of any of these banks running a Raspberry Pi was found. "Should hold
at 0.25 A" is an inference from one reviewer's measurement on the first-generation unit. Bench-test the bank actually
bought. Every fitting bank is 10.6 to 14.5 thick and 143 to 157 g, so the sheet's 16 and 220 g are both high.

## (e) Reference models

Printables, Thingiverse, MakerWorld and Cults all refused automated fetching (HTTP 403), so **licence and makes counts
could not be verified for any model below**. They are leads, not proven references. Open each in a browser before use.

| Subject | Model | URL | Evidence |
|---|---|---|---|
| Waveshare 5inch DSI LCD | Official STEP, Rev2.2 | https://files.waveshare.com/upload/e/ed/5inch_DSI_LCD_3D_Drawing.zip | Opened and read; agrees with the PDF on every shared dimension. No licence text in the zip. |
| Waveshare 5inch DSI LCD | Official DXF | https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch-dsi-lcd_2D_Drawing.zip | Downloaded; 22 dimensions, same as the PDF. |
| Waveshare 5inch DSI LCD | "Waveshare 5 DSI LCD frame" | https://www.printables.com/model/551303-waveshare-5-dsi-lcd-frame | Search listing only; variant fitted not confirmed. |
| Waveshare 5inch DSI LCD | Mount for RatRig V-Core 3030 | https://printables.com/model/461535-waveshare-5-dsi-lcd-mount-for-ratrig-v-core-3030-f | Search listing only; uses M2.5 screws. |
| Raspberry Pi B+ / 2B / 3B | Official B+ DXF | (URL at the top) | Opened and read. Raspberry Pi drawing; licence not stated in the file. |
| Raspberry Pi B+ / 2B / 3B | "Raspberry Pi 3 (B/B+), Pi 2 B, and Pi 1 B+ case with VESA mounts and more" | https://www.thingiverse.com/thing:922740 | Long-standing Thingiverse case covering exactly these boards; makes and licence not retrieved. |
| Raspberry Pi B+ / 2B / 3B | "Raspberry Pi 3, 2 or B+ Case" | https://www.thingiverse.com/thing:410003 | Search listing only. |
| Echo Mini | Body model "made with Fusion and calipers" | https://www.printables.com/model/1261151-fiio-snowsky-echo-mini | Search excerpt. Best candidate for a body model. |
| Echo Mini | Two-part case with player model | https://www.printables.com/model/1296162-two-part-esthetic-case-for-fiio-snowsky-echo-mini | Search excerpt; author suggests about 0.1 smaller per dimension for a flush fit. |
| Echo Mini | Cassette-look hard case | https://makerworld.com/models/1596691 | Search excerpt. |
| HiBy R4 | "Cyber-Dock" stand | https://makerworld.com/models/2612842 | Search excerpt; one review. Not proven. |
| Epomaker TH40 | none | - | No TH40 model found on any site. Epomaker's STL library (https://epomaker.com/pages/maker-downloads, CC BY-NC 4.0) shows TH60 and Galaxy65 parts only; https://github.com/epomaker/th40 is firmware. |

Also not opened: the TH40 manual PDF (https://epomaker.com/cdn/shop/files/TH40_manual.pdf) is image-only; it may carry a
labelled port diagram and is worth a look by eye.

## Not found, stated plainly

- Pi PCB thickness and under-board height from Raspberry Pi itself.
- Waveshare net mass; which side the DSI ribbon's contacts face on the LCD board.
- Any position in mm on the HiBy R4.
- TH40 front and rear heights, keycap-top height, corner radius, port offsets, lug protrusion. TH40 mass conflicts:
  445.3 g measured by one reviewer (https://www.mister-gadget.net/en/epomaker-th40/) against "about 0.5 kg" on the maker's page.
- Auto-off current for any power bank.

# Hardware lookup - verified facts with sources

Compiled 2026-11-30 by web lookup only. Nothing here was measured on a physical part.

## How to read this file

Confidence tags used on every fact:

- **MANUFACTURER** - the maker's own page, drawing, datasheet or manual (a maker document hosted on a
  reseller's server is still tagged MANUFACTURER, with the host noted).
- **THIRD-PARTY** - reviewer, forum, retailer or distributor.
- **NOT FOUND** - looked for and not found. No value is given.
- **TYPICAL-NOT-VERIFIED** - a commonly quoted value that no source opened here confirms. Do not design to it.

Qualifiers added where they matter:

- *(scaled)* - measured off a manufacturer photo or drawing by pixel scaling; it is not a printed dimension. Treat as +/- 1 mm.
- *(derived)* - arithmetic on sourced numbers.
- *(excerpt)* - taken from a search-result excerpt because the page itself refused automated fetching
  (HTTP 402 / 403 / 429). Re-check by opening the page in a browser before relying on it.

All dimensions are in mm unless a unit is given.

---

## 1. Waveshare "5inch DSI LCD" (800x480, original model, board Rev2.2)

Sources:

- Wiki: https://www.waveshare.com/wiki/5inch_DSI_LCD
- Product page: https://www.waveshare.com/5inch-dsi-lcd.htm
- Dimension drawing (PDF): https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch%20DSI%20LCD.pdf
- Dimension drawing (DXF, zipped): https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch-dsi-lcd_2D_Drawing.zip
- 3D model (zipped): https://files.waveshare.com/upload/e/ed/5inch_DSI_LCD_3D_Drawing.zip
- Dimensioned back-view image (shows "Rev2.2" silkscreen): https://www.waveshare.com/img/devkit/LCD/5inch-DSI-LCD/Exterior-Size.jpg
- Back photos: https://www.waveshare.com/img/devkit/LCD/5inch-DSI-LCD/5inch-DSI-LCD-3.jpg (flat),
  https://www.waveshare.com/img/devkit/LCD/5inch-DSI-LCD/5inch-DSI-LCD-4.jpg (oblique),
  https://www.waveshare.com/img/devkit/LCD/5inch-DSI-LCD/5inch-DSI-LCD-5.jpg (with a Pi 4 fitted)

### 1.1 Power

| Fact | Value | Source | Confidence |
|---|---|---|---|
| How it is powered | Through the Raspberry Pi's DSI interface. The wiki FAQ says the panel runs from the DSI interface "with a power consumption of approximately 1.2W". | wiki | MANUFACTURER |
| Which pins carry power | DSI connector pins 14 and 15 are 3V3; pins 1, 4, 7, 10, 13 are GND. So the supply is the Pi's 3.3 V rail, carried by the 15-pin ribbon. | wiki, "Interface Definition" table | MANUFACTURER |
| Separate 5 V input (pogo pins, header, pads) | None documented for this model. The Rev2.2 back photos show no pogo pins and no power header: only the 15-pin DSI connector, the 40-pin LCD FPC connector, a 6-pin touch FPC connector and two unpopulated 4-pad footprints. | wiki; back photos | MANUFACTURER (absence read from photos) |
| Do other variants differ? | Yes. The (B) and (D) variants are listed as powered through a pogo pin. Do not carry their wiring over to this model. | https://www.waveshare.com/5inch-dsi-lcd-b.htm | MANUFACTURER *(excerpt)* |
| Power draw | About 1.2 W | wiki | MANUFACTURER |
| Current | About 0.36 A at 3.3 V (1.2 W / 3.3 V) | - | *(derived)* |
| Supply-current limit of the Pi 3.3 V rail at the DSI connector | - | - | NOT FOUND |
| Signals on the ribbon | Two DSI data lanes plus clock, I2C (SCL0 / SDA0 on pins 11 / 12) for touch, 3V3, GND. Touch is I2C; no USB or extra wire is needed. | wiki; product page | MANUFACTURER |
| Pi 2 Model B supported | Yes, listed (Pi 5 / 4B / CM4 / 3B+ / 3A+ / 3B / CM3 / CM3+ / 2B / B+ / A+). | wiki | MANUFACTURER |
| Backlight | Software brightness by default (0-255 through `/sys/class/backlight/*/brightness`). Optional hardware PWM needs a resistor moved and a wire to the Pi (GPIO 18). | wiki | MANUFACTURER |
| Board revisions | Rev2.2 is current. Rev2.1 and older can fail to boot **on a Pi 5 only** (large capacitors trip the Pi 5 power check). Not relevant to a Pi 2B. | wiki FAQ | MANUFACTURER |

**Answer to the design question:** when the Pi is not bolted to the back, the 15-pin DSI ribbon alone powers the display. No 5 V lead is required.

### 1.2 Outline, thickness and mounting holes

All from the manufacturer's 2D drawing and the dimensioned back-view image. "Back view" means looking at the PCB with the Waveshare silkscreen text upright.

| Fact | Value | Confidence |
|---|---|---|
| PCB outline | 121.00 x 76.00 | MANUFACTURER |
| Cover glass (lens) outline | 120.70 +/- 0.1 x 77.20 +/- 0.1 | MANUFACTURER |
| Viewing area (VA) | 109.00 +/- 0.2 x 65.80 +/- 0.2 | MANUFACTURER |
| VA position on the glass | 5.85 from the left glass edge, 3.10 from the top glass edge | MANUFACTURER |
| VA margins, right and bottom | 5.85 right, 8.30 bottom (the wide margin is the edge the LCD flex tail wraps around) | *(derived)* |
| Cover glass / touch panel thickness | 2.00 +/- 0.15 | MANUFACTURER |
| Touch panel + LCD thickness | 5.40 +/- 0.2 | MANUFACTURER |
| Glass front face to rear face of PCB | 9.00 | MANUFACTURER (my reading of the side view) |
| Height of the threaded pillars above the PCB rear face | (4.00), a reference dimension | MANUFACTURER |
| **Overall thickness**, glass front to pillar tips | 13.00 | MANUFACTURER |
| Mounting points | 8 x M2.5 threaded pillars on the PCB rear face. Screws go in from behind; the glass covers the front. | MANUFACTURER (drawing note "8*M2.50"; FAQ confirms M2.5) |
| Outer four (corner) pillars | 113.00 x 68.00 rectangle, each 4.00 in from the PCB edges | MANUFACTURER |
| Inner four pillars (the Raspberry Pi pattern) | 58.00 x 49.00 rectangle | MANUFACTURER |
| Inner pattern position, back view | 25.59 from the left PCB edge and 37.41 from the right; 13.47 from the top and from the bottom. The PDF gives the same thing as 21.6 and 9.50 from the outer pillars. | MANUFACTURER |
| Inner pattern symmetry | Centred top-to-bottom, **not** centred left-to-right (5.9 off centre toward the left in back view) | *(derived)* |
| Thread depth of the pillars | - | NOT FOUND |
| Weight | 0.208 kg is listed on the product page; it is probably the shipping weight with accessories. | MANUFACTURER, meaning uncertain |

Pi orientation in Waveshare's own photo: the Pi sits component side out on the four inner pillars, USB / Ethernet end toward the left of the back view, microSD end toward the right. That puts the Pi's DISPLAY connector next to the LCD's DSI connector.

### 1.3 DSI FFC connector on the LCD board

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Which face | Rear face of the PCB | back photos | MANUFACTURER |
| Position, back view | Connector centre about 107 from the left PCB edge (about 14 from the right edge) and about 37 down from the top edge, so essentially on the horizontal centreline (38). Not dimensioned on the drawing. | Exterior-Size.jpg and photo -3 | MANUFACTURER *(scaled)* |
| Position seen from the screen side | Behind the left-hand side of the screen, if the wide-margin (flex tail) edge is taken as the bottom | - | *(derived)* |
| Orientation | Long axis parallel to the 76 mm edges. Body roughly 22 x 5. | photos | MANUFACTURER *(scaled)* |
| Position relative to the Pi pattern | Outside the footprint of a mounted Pi: about 20 beyond the Pi's microSD-end PCB edge, about 24 centre-to-centre from the Pi's own DISPLAY connector | - | *(derived from scaled values)* |
| Connector style | Top-entry (vertical) 15-way, 1.0 mm pitch ZIF with a black pull-up locking bar, the same style as the connector on the Pi | oblique photo -4 | MANUFACTURER (read from photo) |
| **Which way the cable exits** | Straight out, perpendicular to the PCB rear face, away from the screen. In the stock arrangement the 50 mm ribbon forms an arch over to the Pi's connector. | photo -5 | MANUFACTURER (read from photo) |
| Which way the ribbon contacts face | The cream contact housing is on the board-centre side and the black locking bar is on the side nearer the short PCB edge, so the ribbon's exposed contacts face the board centre. **Inferred from the photo; confirm on the part.** | photo -3, -4 | MANUFACTURER *(inferred)* |
| Connector height above the PCB | Not dimensioned. In the side view it stands slightly proud of the 4.00 pillars. The same-style connector on the Pi is drawn at 5.5 high (item 2). | drawing | NOT FOUND (5.5 is TYPICAL-NOT-VERIFIED for this part) |
| Supplied cables | 15-pin, 1.0 pitch, 50 long, opposite-side contacts x1; same in 160 long x1; a 12 cm 22-pin-to-15-pin cable for Pi 5 / CM x1; M2.5 screws and pillars. The page lists the short one as "FPC 15PIN 1.0 pitch 50mm (opposite sides)". | product page | MANUFACTURER |

### 1.4 Not found for this model

- Operating temperature: **NOT FOUND** (not on the wiki, the product page or the drawing).
- Schematic: **NOT FOUND** (the wiki lists none).
- Which edge is "up" in the panel's default scan orientation: **NOT FOUND**.

---

## 2. Raspberry Pi 2 Model B

Sources:

- Model B+ mechanical drawing, RPI-BPLUS-V1_2, dated 07/03/2014 (PDF): https://pip-assets.raspberrypi.com/categories/576-raspberry-pi-model-b/documents/RP-008351-DS-1-raspberry-pi-b-plus-mechanical-drawing.pdf
- Same drawing as DXF: https://pip-assets.raspberrypi.com/categories/576-raspberry-pi-model-b/documents/RP-008352-DS-1-raspberry-pi-b-plus-mechanical-drawing.dxf
- Portal page that lists them: https://pip.raspberrypi.com/categories/576-raspberry-pi-model-b
- Launch post: https://www.raspberrypi.com/news/raspberry-pi-2-on-sale/
- Hardware documentation (power table): https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
- config.txt documentation (thermal limits): https://www.raspberrypi.com/documentation/computers/config_txt.html
- Touch Display documentation (cable orientation): https://www.raspberrypi.com/documentation/accessories/display.html
- Product page: https://www.raspberrypi.com/products/raspberry-pi-2-model-b/

### 2.1 Mechanical drawing

| Fact | Value | Source | Confidence |
|---|---|---|---|
| A drawing specific to the 2 Model B | None located. The product page links none and the obvious datasheet URL returns 404. | product page | NOT FOUND |
| Why the B+ drawing applies | The launch post says the Pi 2 has an "identical form-factor" to the Model B+, with all connectors in the same place. | launch post | MANUFACTURER |
| Board outline | 85 x 56, corner radius 3.0 | B+ drawing | MANUFACTURER |
| Mounting holes | 4 holes for M2.5, drilled 2.75 +/- 0.05 | B+ drawing | MANUFACTURER |
| Hole positions | 58 x 49 rectangle; first hole 3.5 from the short edge and 3.5 from the long edge | B+ drawing | MANUFACTURER |
| Clear pad around each hole | 6.2 diameter (the 6.2 callout sits next to the 2.75 hole callout) | B+ drawing | MANUFACTURER (my reading of the callout) |
| Component heights above the PCB top | USB 16.0, Ethernet 13.5, GPIO header 8.5, HDMI 6.5, audio jack 6, DSI and CSI connectors 5.5 | B+ drawing | MANUFACTURER |
| Connector centres along the long edge, from the microSD-end short edge | micro-USB power 10.6, HDMI 32, CSI camera 45 (32 + 13), audio jack 53.5 | B+ drawing | MANUFACTURER |
| USB / Ethernet centres, from the connector-side long edge | USB 29 and 47, Ethernet 10.25 | B+ drawing | MANUFACTURER |

### 2.2 DSI "DISPLAY" connector

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Position | On the short edge at the microSD end, opposite the USB / Ethernet end. Centre is 28 from the long edge that carries micro-USB / HDMI / audio, which is the mid-width of the 56 board. | B+ drawing | MANUFACTURER |
| Distance in from the short edge | Not dimensioned. Body spans roughly 2 to 5.5 from the edge, centre about 3.8; length about 22. | B+ drawing | MANUFACTURER *(scaled)* |
| Height | 5.5 | B+ drawing | MANUFACTURER |
| Does the FFC enter vertically? | Yes. It is a top-entry connector; the instructions are to slide the retaining clip upwards, insert, then push the clip back down. | display documentation | MANUFACTURER |
| Which way the contacts face | "The metal contacts must face towards the Ethernet and USB-A ports." That is, toward the middle of the board, away from the microSD edge. | display documentation | MANUFACTURER |

### 2.3 FFC specification

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Pin count | 15-way at the Pi end on every model except Pi 5 (which uses 22-way) | display documentation | MANUFACTURER |
| Pitch | 1.0 mm. Raspberry Pi's page does not state the pitch; Waveshare's cable description does, and resellers describe 15-way 1 mm as the standard format. | https://www.waveshare.com/5inch-dsi-lcd.htm | MANUFACTURER (Waveshare) / THIRD-PARTY |
| Same-side or opposite-side contacts, **for the Waveshare display in item 1** | Opposite-side. Both cables Waveshare ships with that display are listed as opposite sides. | product page | MANUFACTURER (Waveshare) |
| Same-side or opposite-side, for Raspberry Pi's own Touch Display cable | Not stated in the official documentation | display documentation | NOT FOUND |
| Cable width, 15 conductors at 1.0 pitch | 16.0 +/- 0.1 wide; exposed contact length 5; stiffener length 10 | Wurth datasheet, item 6 | MANUFACTURER (Wurth) |

Design caution: whether a relocated Pi needs a same-side or an opposite-side ribbon depends on how the ribbon is routed between the two connectors (each fold or U-turn swaps which face is presented). The fixed facts are the two contact directions: Pi contacts face the USB end of the Pi (official); LCD contacts face the LCD board centre (inferred from photo, item 1.3).

### 2.4 Power

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Supply voltage | 5.1 V, stated for all models | hardware documentation | MANUFACTURER |
| Recommended PSU current, Pi 2 Model B | 1.8 A | hardware documentation, power table | MANUFACTURER |
| Maximum total USB peripheral current, Pi 2 Model B | 1.2 A | same table | MANUFACTURER |
| Typical bare-board active current, Pi 2 Model B | 350 mA | same table | MANUFACTURER |
| Under-voltage detection | Triggers below 4.63 V (+/- 5 %) on boards since the B+ | hardware documentation | MANUFACTURER |
| GPIO current | 16 mA per pin, 50 mA for all GPIO pins combined | hardware documentation | MANUFACTURER |
| `max_usb_current` setting (older 600 mA / 1.2 A switch) | Not mentioned in the current config.txt page | config.txt documentation | NOT FOUND |

### 2.5 SoC temperature

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Hard limit | 85 C on all models (`temp_limit` defaults to 85 and higher settings are clamped to 85) | config.txt documentation | MANUFACTURER |
| Throttling | ARM cores are progressively throttled between 80 C and 85 C; above 85 C both the ARM cores and the GPU are throttled | config.txt and hardware documentation | MANUFACTURER |
| `temp_soft_limit` (60 C default) | Applies to 3A+ / 3B+ only, not to the 2B | config.txt documentation | MANUFACTURER |

---

## 3. HiBy R4 portable player

Sources:

- User manual: https://guide.hiby.com/en/docs/products/audio_player/hiby_r4/guide
- Device diagram from the manual: https://guide.hiby.com/en/assets/images/hiby_r4_1-29275d1d632e9bf0a0ab8d910d0db9c3.png
- Spec sheet: https://guide.hiby.com/en/docs/products/audio_player/hiby_r4/spec
- Store page (refused automated fetch): https://store.hiby.com/products/hiby-r4
- Reviews: https://moonstarreviews.net/hiby-r4-review/ , https://www.hifioasis.com/reviews/hiby-r4-review/ , https://www.hifioasis.com/dap/hiby-r4/

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Top edge | A lever / toggle switch on the right-hand side of the top (seen from the front). Its function can be customised. | manual | MANUFACTURER |
| Top edge, reviewer descriptions | One review calls it a customisable FN button; another calls it a function switch (slider, top right) that locks the buttons by default. Both agree it is one control on the top. | Moonstar; HiFi Oasis | THIRD-PARTY (they disagree on button vs slider; the manual says lever) |
| Lanyard point | Bevelled top-left corner | Moonstar; HiFi Oasis | THIRD-PARTY |
| Right edge, top to bottom | Power, Previous, Play / Pause, Next | manual | MANUFACTURER |
| Left edge, top to bottom | microSD (TF) slot, Volume up, Volume down | manual | MANUFACTURER |
| Bottom edge, left to right seen from the front | 4.4 mm balanced (BAL), 3.5 mm (PO, can act as line out), USB Type-C | manual | MANUFACTURER |
| Volume control type | Two push buttons. The spec sheet lists knob: none. | spec sheet; manual | MANUFACTURER |
| Indicators | LED at the upper right of the front; ambient light at the upper right of the back glass | manual | MANUFACTURER |
| Dimensions | 129.6 x 68.3 x 18.5 | store page | MANUFACTURER *(excerpt)*; reviews agree |
| Dimensions, conflict | One review's spec list says 129.3 long; its own text says 129.6 | HiFi Oasis | THIRD-PARTY |
| Weight | 231 g | store page | MANUFACTURER *(excerpt)*; reviews agree |
| Screen | 4.7 in. HiBy's spec sheet says 750 x 1334; reviews say 720 x 1280. | spec sheet; reviews | conflict, both listed |
| Battery | 4500 mAh | spec sheet | MANUFACTURER |
| Charging | PD fast charge up to 18 W with a PD charger and C-to-C cable; ordinary chargers 5 V 2 A. Charger IC supports 12 V 1.5 A / 9 V 2 A / 5 V 3 A. | manual; spec sheet | MANUFACTURER |
| USB-C port | USB 3.2 Gen 1, PD 2.0; also carries coaxial S/PDIF on the SBU pins | spec sheet | MANUFACTURER |
| microSD | One slot, up to 2 TB | spec sheet | MANUFACTURER |
| **Screen rotation by 180 degrees** | Supported. The manual lists Auto-rotate (uses the motion sensor) and a "Lock vertical flip" option that fixes the display upside down, described as making top-side connection easier. | manual | MANUFACTURER |
| Motion sensor fitted | Yes (KXTJ2-1009) | spec sheet | MANUFACTURER |
| Operating or charging temperature | Not stated in the manual or the spec sheet | - | NOT FOUND |

---

## 4. FiiO / Snowsky Echo Mini

Sources:

- Parameters: https://fiio.com/echomini_parameters
- Product page: https://www.fiio.com/echomini
- FAQ: https://www.fiio.com/echomini_faq
- Reviews: https://www.hifioasis.com/?p=11040 , https://www.audioreviews.org/fiio-snowsky-echo-mini-review/ ,
  https://headfonics.com/fiio-snowsky-echo-mini-review/ , https://mezha.ua/reviews/oglyad-fiio-snowsky-echo-mini-309910/ ,
  https://root-nation.com/audio-en/audio-equipment-en/en-snowsky-echo-mini-review/

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Dimensions | 80 x 54.5 x 14.5 | parameters page | MANUFACTURER |
| Weight | About 55 g | parameters page | MANUFACTURER |
| Display | 1.99 in IPS, 170 x 320 | parameters page | MANUFACTURER |
| Battery | 1100 mAh | parameters page | MANUFACTURER |
| Ports and controls that exist | USB Type-C (charge and data), 3.5 mm single-ended, 4.4 mm balanced, microSD slot (up to 256 GB), multifunction button, reset hole | parameters page | MANUFACTURER |
| Control and connector positions | FiiO's pages give no positions | product page; FAQ | NOT FOUND from the manufacturer |
| Top edge | All control buttons: power (also screen on / off), one elongated volume / previous-next bar, play / pause, menu, back | HiFi Oasis; audioreviews confirms top-mounted buttons | THIRD-PARTY |
| Right edge | 3.5 mm and 4.4 mm outputs | HiFi Oasis | THIRD-PARTY |
| Left edge | USB-C and microSD slot, USB-C below the slot, no cover on the slot | HiFi Oasis; Headfonics *(excerpt)*; Mezha *(excerpt)* | THIRD-PARTY |
| Conflict | One review places USB-C and microSD on the back | Root Nation *(excerpt)* | THIRD-PARTY, outvoted three to one |
| Lanyard hole | At a bottom corner | HiFi Oasis; Mezha *(excerpt)* | THIRD-PARTY |
| Reset hole position | - | - | NOT FOUND |
| Body material | PC + ABS plastic with metallic paint | HiFi Oasis | THIRD-PARTY |
| Operating temperature | Not listed | parameters page | NOT FOUND |

---

## 5. Epomaker TH40 keyboard

Sources:

- Product page (refused automated fetch): https://epomaker.com/products/epomaker-th40
- Notebookcheck hands-on: https://www.notebookcheck.net/Epomaker-TH40-mechanical-keyboard-hands-on-review-Tiny-keyboard-hides-big-keyboard-energy.916447.0.html
- APH Networks review: https://aphnetworks.com/reviews/epomaker-th40/2
- TechPowerUp review (refused automated fetch): https://techpowerup.com/review/epomaker-th40-wireless-mechanical-keyboard/3.html

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Dimensions | 258 x 97 x 35 | product page | MANUFACTURER *(excerpt)*; both reviews agree |
| Weight | About 0.5 kg ("just over 500 g" in one review) | product page; APH; TechPowerUp *(excerpt)* | MANUFACTURER *(excerpt)* / THIRD-PARTY |
| Keys | 44, 40 % layout with split space bars | Notebookcheck | THIRD-PARTY |
| Case height at front and at rear | Only the overall 35 is published | - | NOT FOUND |
| Typing angle | 7 degrees and 11 degrees (two positions) | Notebookcheck | THIRD-PARTY |
| Feet | Four fixed rubber feet (two long horizontal at the front, two at the rear) plus two single-stage flip-out feet at the back edge | Notebookcheck; APH | THIRD-PARTY |
| USB-C port | On the back edge. Left / centre / right position is not stated. | APH | THIRD-PARTY; lateral position NOT FOUND |
| Mode switch | On the back edge beside the USB-C port; a slide switch with 2.4 GHz / USB / Bluetooth positions | APH; Notebookcheck | THIRD-PARTY |
| Separate power switch or Mac / Win switch | None mentioned by either review | - | NOT FOUND |
| 2.4 G dongle storage slot | None. The reviewer notes the case has no slot for the dongle. | Notebookcheck | THIRD-PARTY |
| Carry strap | Removable strap on the left edge; its mounting loop stays on the case | Notebookcheck | THIRD-PARTY |
| Keycap profile and material | Cherry profile, dye-sublimated PBT | product page *(excerpt)*; both reviews | MANUFACTURER *(excerpt)* / THIRD-PARTY |
| Top-of-keycap height above the desk | - | - | NOT FOUND |
| Case / plate | ABS case, polycarbonate plate, gasket mount, hot-swap | Notebookcheck | THIRD-PARTY |
| Battery | 3000 mAh | product page | MANUFACTURER *(excerpt)* |
| Connectivity | Bluetooth, 2.4 GHz dongle, USB-C wired | product page; reviews | MANUFACTURER *(excerpt)* / THIRD-PARTY |

---

## 6. Flat flexible cable (FFC) bend guidance, 1.00 mm pitch

Sources:

- Molex Premo-Flex datasheet 987650-6631 Rev. 1 (2015), copy at https://cdn.hackaday.io/files/1956458370475680/Data%20Sheet%20-%20987650-6631.pdf
  (Molex's own link https://www.content.molex.com/dxdam/2d/2d73ee52-1c37-44c5-8b5e-787e4af51b13/987650-6631.pdf failed with a certificate error)
- Wurth WR-FFC 15-pin 1.00 mm 50 mm, Type 1: https://www.we-online.com/components/products/datasheet/686615050001.pdf
- Wurth WR-FFC 15-pin 1.00 mm 50 mm, Type 2: https://www.we-online.com/components/products/datasheet/686715050001.pdf
- pro-POWER FFC datasheet (distributor house brand), hosted at https://www.talmir.co.il/gallery/1565020316.pdf

### 6.1 Minimum bend radius

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Explicit minimum bend radius, static | Not stated by Molex or Wurth in the documents above | - | NOT FOUND |
| Explicit minimum bend radius, dynamic | Not stated | - | NOT FOUND |
| Amphenol, TE Connectivity, Sumida statements | Nothing located | - | NOT FOUND |
| Molex fold qualification test | Folded by hand through 180 degrees over a 4.00 radius, at least 20 cycles | Molex datasheet | MANUFACTURER |
| Wurth flex qualification test | 180 degrees, at least 20 times; no radius given | Wurth datasheets | MANUFACTURER |
| Only published radius-with-cycles figure found at 1.00 pitch | At a 5 bend radius, at least 30,000 cycles for the flexible version, tested between two plates until a conductor breaks | pro-POWER datasheet | MANUFACTURER (house brand; treat as indicative) |
| "10 x cable thickness" static rule | Often repeated; no manufacturer document opened here states it | - | TYPICAL-NOT-VERIFIED |

The two numeric anchors that exist are therefore 4.0 (a 20-cycle fold test, not a service rating) and 5.0 (30,000 cycles on ordinary flexible cable).

### 6.2 Rated flex cycles (Molex Premo-Flex)

| Series at 1.00 pitch | Cable thickness | Flex life | Circuits | Confidence |
|---|---|---|---|---|
| 15167 (tin) | 0.12 | 2.5 million | 6 to 60 | MANUFACTURER |
| 98267 (tin) | 0.22 | 100,000 | 4 to 50 | MANUFACTURER |
| 15267 (tin), 15039 (gold) | 0.27 | 10,000 | 4 to 50 | MANUFACTURER |

- The test radius and stroke behind these cycle counts are not given in the datasheet: **NOT FOUND**.
- Conflict inside Molex's own material: the same datasheet's feature list credits the extra-flexible cable with 900,000 cycles against 6,000 for a standard jumper, and other Molex guides reportedly list 50,000 for the 0.27 series *(excerpt, not opened)*. Use the table as an order-of-magnitude guide only.
- Other Premo-Flex ratings: -40 to +105 C, 60 V, 1.2 A maximum per conductor at 1.00 pitch. Type A is same-side contacts, Type D is opposite-side. Standard lengths 30 to 305. (MANUFACTURER)

### 6.3 Is "high-flex" 15-pin 1.0 mm FFC a catalogue item?

Yes. Example family: **Molex Premo-Flex 15167 series** (0.12 thick, 1.00 pitch, 6 to 60 circuits, Type A or D). (MANUFACTURER)

Two 15-circuit part numbers surfaced in distributor listings, both *(excerpt)* and THIRD-PARTY:

- 15167-0835: 15 circuits, Type A (same side), 51 long, 0.12 thick - https://heilind.com/mol15167-0835.html
- 0151670844: 15 circuits, Type D (opposite side), 178 long - https://mouser.com/datasheet/2/276/0151670844_CABLE-697945.pdf

### 6.4 Standard 15-pin 1.00 mm cable geometry (Wurth WR-FFC, 50 long)

| Fact | Value | Confidence |
|---|---|---|
| Width | 16.0 +/- 0.1 | MANUFACTURER |
| Conductor | 0.7 wide x 0.035 thick, tinned copper | MANUFACTURER |
| Insulation | PET, 0.043 per layer | MANUFACTURER |
| Stiffener (support tape) | 0.225 thick, 10 long at each end; exposed contacts 5 long | MANUFACTURER |
| Thickness at the contact end | Drawing callout 0.29 to 0.34 | MANUFACTURER (my reading of the callout) |
| Ratings | -30 to +105 C, 1 A, 60 V, 20 mating cycles | MANUFACTURER |
| Type 1 vs Type 2 | Type 1 (order code 6866...) has both stiffeners on the same face, so contacts on the same side. Type 2 (6867...) has them on opposite faces. | MANUFACTURER (read from the section drawings) |

---

## 7. Heat-set threaded inserts (M2.5, M3, M5)

Sources:

- CNC Kitchen size table as reproduced by a reseller: https://www.3djake.com/cnc-kitchen/threaded-inserts-m25-standard and https://www.3djake.com/cnc-kitchen/threaded-inserts-m5-standard
- Ruthex tables as reproduced by the same reseller: https://www.3djake.com/ruthex/threaded-insert-m25-70-pieces ,
  https://www.3djake.com/ruthex/threaded-insert-m3-100-pieces , https://www.3djake.com/ruthex/threaded-inserts-m5s-50-pieces
- Installation text on another reseller: https://www.prusa3d.com/product/heat-set-inserts-m5-standard-50-pcs/
- CNC Kitchen's own shop (https://cnckitchen.store) refused automated fetching, so the tables below are tagged THIRD-PARTY even though they reproduce the makers' charts.

### 7.1 CNC Kitchen family

D1 = insert outer diameter, D2 = diameter of the lead-in tip, D3 = hole diameter to print, W = minimum wall around the hole.

| Size | Length | D1 | D2 | **Hole D3** | Min wall W | Confidence |
|---|---|---|---|---|---|---|
| M2.5 standard | 4.0 | 4.6 | 3.9 | **4.0** | 1.6 | THIRD-PARTY |
| M3 standard | 5.7 | 4.6 | 3.9 | **4.0** | 1.6 | THIRD-PARTY |
| M3 short | 3.0 | 4.6 | 3.9 | **4.0** | 1.6 | THIRD-PARTY |
| M3 "Voron" (the M3x5x4 style) | 4.0 | 5.0 | 4.25 | **4.4** | 1.3 | THIRD-PARTY |
| M4 standard | 8.1 | 6.3 | 5.5 | **5.6** | 2.1 | THIRD-PARTY |
| M5 standard | 9.5 | 7.1 | 6.3 | **6.4** | 2.6 | THIRD-PARTY |
| M5 short | 5.8 | 7.1 | 6.3 | **6.4** | 2.6 | THIRD-PARTY |

### 7.2 Ruthex family

| Part | Length | D1 | D2 | **Hole D3** | Min wall W | Confidence |
|---|---|---|---|---|---|---|
| RX-M2.5x5.7 | 5.7 | 4.6 | 3.9 | **4.0** | 1.6 | THIRD-PARTY |
| RX-M3x5.7 | 5.7 | 4.6 | 3.9 | **4.0** | 1.6 | THIRD-PARTY |
| RX-M5Sx5.8 (short) | 5.8 | 7.1 | 6.3 | **6.4** | 2.6 | THIRD-PARTY |
| Ruthex M5 standard (long) | - | - | - | - | - | NOT FOUND |

The reseller's Ruthex pages do not label D1 / D2 / D3. The meanings above are taken from the CNC Kitchen table, whose numbers are identical for the matching sizes.

### 7.3 Installation and strength

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Installation temperature | Soldering iron at the filament's print temperature plus 10 to 20 C | 3DJake; Prusa | THIRD-PARTY |
| Technique | Melt the insert in to about 90 % of its depth, then press it flush with a flat tool | 3DJake | THIRD-PARTY |
| Hole depth | No figure given by either family in the pages opened | - | NOT FOUND (insert length + 1 is TYPICAL-NOT-VERIFIED) |
| Manufacturer pull-out or torque-out figures in PETG or PLA | None published in the pages opened | - | NOT FOUND |
| Independent test, M3 | Heat-set insert, plain screw in plastic and Helicoil all pulled out at about 120 kg (about 1.2 kN). Heat-set gave the best torque-out, 3 N.m. The print material is not stated in the report. | https://www.embeddedcomputing.com/guest-blogs/3d-printed-fasteners-part-1-inserts (reporting a CNC Kitchen test) | THIRD-PARTY |
| Independent test, M3 torque | No real difference between insert types; the M3 bolt itself failed first | https://hackaday.com/2019/12/12/are-you-getting-your-moneys-worth-from-threaded-inserts/ | THIRD-PARTY |
| Independent test in MJF PA12 (a different plastic) | M2.5 about 825 N; M3 short about 813 N, M3 long about 1258 N; M5 above 1800 N | https://www.sculpteo.com/en/3d-learning-hub/design-guidelines/pull-out-resistance-of-threaded-inserts-testing-and-results/ | THIRD-PARTY *(excerpt)* |
| M5 pull-out or torque-out in PETG or PLA | - | - | NOT FOUND |

---

## 8. Disc springs to DIN 2093 (now DIN EN 16983) for an M5 bolt

Sources:

- Spirol item 660014 (10 x 5.2 x 0.5): https://shop.spirol.com/item/disc-springs/disc-springs-to-din-en-16983/660014?pcat=euro
- Spirol item 660013 (10 x 5.2 x 0.4): https://shop.spirol.com/item/disc-springs/disc-springs-to-din-en-16983/660013?pcat=euro
- Aspen Fasteners DIN 2093 table: https://aspenfasteners.com/content/pdf/Metric_DIN_2093_spec.pdf
- fasten.it DIN 2093 table: https://fasten.it/norms/norm/din_2093
- Schnorr and Mubea tables were not opened. Spirol is a disc-spring manufacturer and is used instead.

| Spring (De x Di x t) | Series | Cone height h0 | Free height l0 | Deflection at 0.75 h0 | Force at 0.75 h0 | Source | Confidence |
|---|---|---|---|---|---|---|---|
| 10 x 5.2 x 0.5 | A | 0.25 | 0.75 | 0.1875 *(derived)* | **325 N** | Spirol | MANUFACTURER |
| 10 x 5.2 x 0.5 | A (group 1) | 0.25 | 0.75 | 0.19 (loaded height 0.56) | 329 N | Aspen | THIRD-PARTY (differs by 4 N; both listed) |
| 10 x 5.2 x 0.5 | A | 0.25 | - | - | 325 N | fasten.it | THIRD-PARTY *(excerpt)* |
| 10 x 5.2 x 0.4 | B | 0.30 | 0.70 | 0.225 *(derived)* | **209 N** | Spirol | MANUFACTURER |
| 10 x 5.2 x 0.4 | B | 0.30 | - | - | 209 N | fasten.it | THIRD-PARTY *(excerpt)* |

- Material for the Spirol parts: high-carbon steel, HV 425-510, phosphate and oil finish. (MANUFACTURER)
- The 5.2 bore suits an M5 shank. A flat washer under the spring is needed on plastic: **TYPICAL-NOT-VERIFIED**, no source opened.
- Stacking: n springs nested the same way multiply the force by n; n springs alternated multiply the travel by n. This is general disc-spring practice, not taken from a source opened here: **TYPICAL-NOT-VERIFIED**.

---

## 9. Bambu Lab X1 Carbon

Sources:

- Bambu wiki, print volume limitations: https://wiki.bambulab.com/en/knowledge-sharing/print-volume-limitations (returned HTTP 402 to automated fetching; quoted only through search excerpts and forum posts)
- Bambu Studio machine profiles in the official repository:
  https://raw.githubusercontent.com/bambulab/BambuStudio/master/resources/profiles/BBL/machine/Bambu%20Lab%20X1%20Carbon%200.4%20nozzle.json ,
  https://raw.githubusercontent.com/bambulab/BambuStudio/master/resources/profiles/BBL/machine/fdm_bbl_3dp_001_common.json ,
  https://raw.githubusercontent.com/bambulab/BambuStudio/master/resources/profiles/BBL/machine/fdm_machine_common.json
- Forum: https://forum.bambulab.com/t/what-is-the-real-maximum-print-volume/12875 , https://forum.bambulab.com/t/exclusion-zone-and-bed-volume/1253
- Bambu Studio command-line wiki: https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage

### 9.1 Build volume and exclusions

| Fact | Value | Source | Confidence |
|---|---|---|---|
| Official build volume | 256 x 256 x 256 | wiki | MANUFACTURER *(excerpt)* |
| Printable area in the slicer profile | 0,0 to 256,256 | fdm_bbl_3dp_001_common.json | MANUFACTURER |
| **Excluded plate area** | A rectangle 18 x 28 at the front-left corner: profile key `bed_exclude_area` = 0x0, 18x0, 18x28, 0x28 | X1 Carbon 0.4 nozzle profile | MANUFACTURER |
| Why | The front-left corner is where the tool head presses the filament-cutter lever against a stop | wiki (Chinese edition) | MANUFACTURER *(excerpt)* |
| **Default printable height** | 250, not 256 (`printable_height` in the common machine profile; the X1 Carbon profile does not override it) | fdm_machine_common.json | MANUFACTURER |
| Z-hop limit | Z-hop of 0.4 is applied only below 249 (`retract_lift_below`) | X1 Carbon profile | MANUFACTURER |
| Unlocking the full 256 cube | Clear the excluded-area list and raise the printable height from 250 to 256 in the printer settings | wiki, as reported in forum posts | MANUFACTURER *(excerpt)* / THIRD-PARTY |
| AMS consequence | The full volume is available only when the AMS is not used; removing the corner exclusion removes the cutter clearance that filament changes rely on | wiki as quoted in the forum; forum user | THIRD-PARTY |
| Largest footprint with the exclusion left on | Full-depth part: 238 wide x 256 deep x 249 high. Full-width part: 256 wide x 228 deep x 249 high. | forum user | THIRD-PARTY *(consistent with 256 - 18 and 256 - 28)* |
| "Print by object" clearances in the profile | Radius 57, maximum radius 68, height to lid 90 | fdm_bbl_3dp_001_common.json | MANUFACTURER |
| Any further reduced area for AMS purging | No extra plate exclusion found; a prime tower takes plate space when used | - | NOT FOUND as an official figure |

### 9.2 Command-line slicing

Bambu Lab documents command-line slicing on the official repository wiki (URL above). The page does not use the word "supported", but it gives the usage line, the option list and three worked slicing examples. (MANUFACTURER)

Usage line: `bambu-studio [ OPTIONS ] [ file.3mf/file.stl ... ]`

| Flag | Meaning (paraphrased) |
|---|---|
| `--slice <plate>` | Slice plates: 0 = all plates, i = plate i |
| `--load-settings "machine.json;process.json"` | Load at most one machine and one process settings file |
| `--load-filaments "f1.json;f2.json;..."` | Load filament settings; leave an entry empty to keep that slot's settings from the 3MF |
| `--export-3mf <file.3mf>` | Export the (sliced) project as 3MF |
| `--arrange <n>` | 0 = off, 1 = on, anything else = automatic |
| `--orient` | Auto-orient the model |
| `--outputdir <dir>` | Directory for exported files |
| `--export-slicedata <dir>` / `--load-slicedata <dir>` | Write or reuse cached slicing data |
| `--export-settings <file.json>` | Export settings to a file |
| `--scale <factor>` | Scale the model |
| `--info` | Print model information |
| `--uptodate` | Update the 3MF's configuration values to the latest |
| `--debug <0-5>` | Log level, 0 fatal to 5 trace |
| `--pipe <name>` | Send progress to a named pipe |
| `--help`, `-h` | Help |

Points that matter in practice (all MANUFACTURER, from the same page):

- The JSON files given to `--load-settings` and `--load-filaments` must be **full** configurations. The stock inheritance-based profiles under `resources/profiles/BBL/` cannot be passed directly.
- Precedence: a `--key=value` on the command line beats the loaded settings files, which beat the settings stored in the 3MF. The page's example key is `--curr-bed-type`.
- Worked example for STL input combines `--orient --arrange 1 --load-settings ... --load-filaments ... --slice ... --export-3mf ...`.
- Not documented on that page: `--min-save`, `--repetitions`, `--ensure-on-bed`, `--assemble`. **NOT FOUND**.

---

## 10. Filament mechanical data from technical data sheets

### 10.1 Bambu PETG HF

Sources: values relayed on a reseller's product page, https://www.matterhackers.com/store/l/bambu-lab-petg-hf-filament-175mm-1kg/sk/MJ4HMHGD
(its TDS link: https://www.matterhackers.com/r/dGwc6z ). A TDS V1.0 mirror at
https://device.report/m/786f742fa054b8cdfea6c523800949d26b5fa3639447ef2cc6199ea0b27ad72e.pdf refused fetching and is known only by excerpt.
Bambu's own store page returned HTTP 402.

| Property | Value | Confidence |
|---|---|---|
| Density | 1.28 g/cm3 | MANUFACTURER data relayed by reseller |
| Vicat softening temperature | 70 C | MANUFACTURER data relayed by reseller |
| Heat deflection temperature | 69 C (a second reseller attributes this to the 0.45 MPa load) | MANUFACTURER data relayed by reseller |
| Melting temperature | 214 C | MANUFACTURER data relayed by reseller |
| Tensile strength, X-Y | 34 +/- 4 MPa | MANUFACTURER data relayed by reseller |
| Tensile strength, Z | 23 +/- 4 MPa | *(excerpt)*; row label not confirmed - verify on the TDS |
| Young's modulus, X-Y | 1810 +/- 190 MPa | *(excerpt)* |
| Young's modulus, Z | 1540 MPa | *(excerpt)*; row label not confirmed |
| Bending modulus | 2050 +/- 120 MPa | MANUFACTURER data relayed by reseller |
| Bending strength | 64 +/- 3 MPa | MANUFACTURER data relayed by reseller |
| Elongation at break, X-Y | 8.6 +/- 1.2 % | MANUFACTURER data relayed by reseller |
| Impact strength | 31.5 +/- 2.2 kJ/m2 | MANUFACTURER data relayed by reseller |
| Print settings | Nozzle 230-260 C, bed 65-75 C, dry at 65 C for 8 h | MANUFACTURER data relayed by reseller |
| HDT at 1.8 MPa | - | NOT FOUND |

### 10.2 Prusament PETG

Source: Prusa Polymers technical data sheet (2020 edition, 2 pages), hosted at https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf . MANUFACTURER.

| Property | Horizontal (flat) | Vertical, X-Y axis (on edge) | Vertical, Z axis (standing) |
|---|---|---|---|
| Tensile yield strength, MPa | 47 +/- 2 | 50 +/- 1 | 30 +/- 5 |
| Tensile modulus, GPa | 1.5 +/- 0.1 | 1.5 +/- 0.1 | 1.4 +/- 0.1 |
| Elongation at yield, % | 5.1 +/- 0.1 | 5.1 +/- 0.1 | 2.5 +/- 0.5 |
| Charpy unnotched, kJ/m2 | no break | no break | 5 +/- 1 |

- Density 1.27 g/cm3 (ISO 1183). HDT at 0.45 MPa: 68 C (ISO 75). Filament tensile yield 46 +/- 1 MPa.
- Specimens: 0.2 layers, 100 % rectilinear infill, 260 C nozzle, 90 C bed.
- Flexural modulus is not in this edition. A later edition reportedly gives 1.7 +/- 0.1 GPa horizontal and 1.6 +/- 0.1 GPa vertical *(excerpt, not opened)*.
- HDT at 1.8 MPa and Vicat: **NOT FOUND**.

### 10.3 Bambu PLA Basic (for comparison)

Source: Bambu Filament Technical Data Sheet V2.0, hosted at https://cdn.shopify.com/s/files/1/0380/5149/files/Bambu_PLA_Basic_Technical_Data_Sheet.pdf . MANUFACTURER.

| Property | X-Y | Z |
|---|---|---|
| Tensile strength, MPa | 39 +/- 2 | 35 +/- 3 |
| Young's modulus, MPa | 2680 +/- 130 | 2160 +/- 90 |
| Elongation at break, % | 12.2 +/- 0.4 | 7.5 +/- 0.3 |
| Bending modulus, MPa | 2750 +/- 60 | 2370 +/- 50 |
| Bending strength, MPa | 76 +/- 3 | 68 +/- 2 |
| Impact strength, kJ/m2 | 26.6 +/- 2.8 (7.9 +/- 1.2 notched) | 13.8 +/- 0.9 |

- Density 1.24 g/cm3. Vicat 57 C. HDT 57 C at 0.45 MPa and 54 C at 1.8 MPa. Glass transition 60 C.
- Specimens: 220 C nozzle, 35 C bed, 200 mm/s, 100 % infill, dried at 55 C for 8 h.

### 10.4 What the comparison shows

- Stiffness: PLA Basic is about 1.5 to 1.8 times stiffer than either PETG (2.7 GPa against 1.5 to 1.8 GPa in-plane).
- Heat: PETG softens about 11 to 13 C higher (HDT 68 to 69 C against 57 C at 0.45 MPa).
- Layer direction: the PETG sheets show a large Z knock-down (Prusament 30 against 47 MPa); Bambu's PLA Basic sheet shows a small one (35 against 39 MPa).
- The three sheets use different specimens, printers and conditioning, so cross-brand differences of a few MPa mean nothing.

---

## 11. Slim USB power banks for a 165 x 66 x 22 internal space

Sources:

- Nitecore NB10000 Gen3 (marked discontinued): https://www.nitecore.com/product/nb10000gen3
- Nitecore NB10000 Gen4: https://www.nitecore.com/product/nb10000gen4
- NB10000 Gen4 user manual (Nitecore document on a retailer's server): https://media-live.faie.at/media/86/a1/e9/1779257083/134389_Bedienungsanleitung_NB10000_GEN4.pdf
- Nitecore Carbo 10000 Gen2: https://www.nitecore.com/Product/carbo10000_gen2
- Anker 313 / PowerCore Slim 10K (A1229): https://www.anker.com/products/a1229
- Anker Nano 10K 30 W (A1259): https://www.anker.com/products/a1259-built-in-cable-power-bank-10000mah
- INIU B41: https://iniushop.com/products/iniu-b41-portable-charger-15w-fast-charging-slimmest-10000mah (refused fetch),
  https://www.techradar.com/phones/phone-accessories/iniu-b41-power-bank-review
- Xiaomi: https://www.mi.com/global/product/xiaomi-ultra-slim-power-bank-5000mah/ (refused fetch),
  https://www.mi.com/in/product/xiaomi-ultrathin-magnetic-power-bank-5000-15w/specs/

| Model | Dimensions | Weight | Output ports, 5 V rating | Fits 165 x 66 x 22? | Confidence |
|---|---|---|---|---|---|
| Nitecore NB10000 Gen3 | 122.0 x 59.2 x 10.6 | 150 +/- 5 g | 2 x USB-C; 5 V 3 A each, 5 V 3 A total (15 W) with both in use; up to 22.5 W on one port | Yes | MANUFACTURER |
| Nitecore NB10000 Gen4 | 116 x 46.8 x 14.5 | 143 +/- 5 g | 2 x USB-C; 5 V 3 A each, 5 V 3 A total (15 W); up to 22.5 W on one port | Yes | MANUFACTURER |
| Nitecore Carbo 10000 Gen2 | 126.5 x 48.0 x 15.8 | 170 +/- 5 g | 2 x USB-C; 5 V 3 A each, 5 V 3 A total (15 W); up to 30 W on one port | Yes | MANUFACTURER |
| Nitecore Carbo 10000 (first generation) | 124 x 59 x 11.5 | 157 g | 20 W maximum; 5 V current not confirmed | Yes | THIRD-PARTY *(excerpt, retailer listings)* |
| INIU B41 10000 | About 133 x 70 x 14 | 198 g | 5 V 3 A maximum (15 W) | **No**, 70 wide | MANUFACTURER *(excerpt)* / THIRD-PARTY |
| Anker 313 / PowerCore Slim 10K (A1229) | 5.87 x 2.68 x 0.55 in, about 149 x 68 x 14 (the page also shows 5.89 x 2.70 x 0.57 in) | 7.5 oz, about 213 g | USB-A output, up to 2.4 A. The page says the USB-C port is input only, yet elsewhere mentions a 15 W USB-C output; treat USB-C output as unconfirmed. | **No**, 68 wide | MANUFACTURER (page is internally inconsistent) |
| Anker Nano 10K 30 W (A1259) | 104 x 52.3 x 26 | 215 g | USB-C plus built-in USB-C cable, 30 W maximum; 5 V current not captured | **No**, 26 thick | MANUFACTURER *(excerpt)* |
| Xiaomi Ultra Slim Power Bank 5000 | About 10 thick; length and width not captured | About 93 g | 20 W maximum; rated capacity 2700 mAh at 5 V | Unknown | MANUFACTURER *(excerpt)* |
| Xiaomi UltraThin Magnetic Power Bank 5000 15W | 98.5 x 71.5 x 6 | 98 g | USB-C 5 V 3 A (22.5 W maximum) | **No**, 71.5 wide | MANUFACTURER *(excerpt)* |
| Xiaomi 10000 "ultra slim" | - | - | - | - | NOT FOUND (no such model located) |

### 11.1 Low-current behaviour

| Model | What is documented | Source | Confidence |
|---|---|---|---|
| NB10000 Gen4 | Two output modes: Regular (default) and Eco (5 V 1 A), toggled by a long press with nothing connected. The unit goes into hibernation when there is no input or output for a while. **No current threshold and no time are given.** | manual | MANUFACTURER |
| NB10000 Gen4, pass-through | While charging through IN / OUT1, the OUT2 port stays live at up to 10 W | manual | MANUFACTURER |
| NB10000 Gen4, temperature | Ambient use -10 to 35 C; storage -20 to 60 C | manual | MANUFACTURER |
| NB10000 Gen3 | The product page says nothing about a low-current mode or auto-off | product page | NOT FOUND |
| Earlier NB10000 manuals | Describe a Low Current Mode entered by holding the mode button; one states it does not switch off automatically | search excerpts of manuals | MANUFACTURER *(excerpt, generation unclear)* |
| Carbo 10000 Gen2 | Nothing on the product page | product page | NOT FOUND |
| Carbo 10000 (first generation) | Retailers describe a one-touch low-current mode | retailer listings | THIRD-PARTY *(excerpt)* |
| Anker A1229 | Trickle-charging mode: press the power button twice, or hold 2 s, until the LED turns green. No duration or auto-off time is given. | product page | MANUFACTURER |
| INIU B41 | No trickle or low-current mode found | - | NOT FOUND |
| **Auto-shutoff threshold in mA, any model** | - | - | NOT FOUND |

Design note: no maker publishes the load current below which the output drops. A device that idles at tens of milliamps must be bench-tested against the actual bank.

---

## 12. Rotary encoder (EC11 class) and 6 x 6 tactile switch

### 12.1 Bourns PEC11R

Source: Bourns PEC11R datasheet, Rev. 04/26: https://www.bourns.com/docs/Product-Datasheets/PEC11R.pdf . MANUFACTURER.

Bourns calls this a 12 mm encoder. Terminal style 4 ("PC pin horizontal / rear facing") is the one whose shaft stands perpendicular to the PCB.

| Fact | Value |
|---|---|
| Body face | 12.5 wide x 13.4 high |
| Body depth, mounting surface to PCB seating plane (style 4) | 6.5 |
| Bushing thread | M7 x 0.75 |
| Bushing length LB | 5 for the 15 shaft; 7 for the 20, 25 and 30 shafts |
| Shaft diameter | 6.0 +/- 0.1 |
| D-flat | 4.5 +0 / -0.05 across the flat; flat length 7 / 10 / 12 / 12 for the 15 / 20 / 25 / 30 shafts |
| Shaft lengths L | 15, 20, 25, 30, measured from the mounting surface (the body face the bushing rises from) |
| PCB pattern, style 4 | Three signal pins on 2.5 pitch, 7.5 from the shaft axis; two switch pins 5.0 apart, 7.0 on the other side of the axis; two mounting lugs 13.2 apart in 2.6 x 1.8 slots; pin holes 1.0 diameter |
| Pin length below the body | The style 4 drawing carries a 3.7 callout and styles 1 and 2 carry 3.5; I could not tie these to the pin with certainty. Treat as about 3.5 and check the drawing. |
| Push travel | 0.5 +/- 0.3 |
| Push force | 610 +/- 306 gf |
| Life | 30,000 rotation cycles; 20,000 switch cycles |
| Supplied hardware | Nut M7 x 0.75, 10.0 +/- 0.5 across flats, 2.0 +/- 0.2 thick; washer 12.0 outer, 7.1 inner, 0.5 thick |
| Operating temperature | -30 to +70 C |
| Maximum mounting-nut torque | 10.2 kgf.cm |

Caution: the body-depth and PCB-pattern rows are my reading of which callout belongs to which feature on a dense drawing. The thread, shaft, travel, force, life and temperature rows are plain text in the datasheet. Check the drawing before laying out a PCB or a panel cut-out.

### 12.2 Alps Alpine EC11E

Sources: https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/ and https://tech.alpsalpine.com/e/products/category/encorders/sub/01/series/ec11e/ . MANUFACTURER.

| Fact | Value | Confidence |
|---|---|---|
| Class | 11 mm size, metal shaft, vertical | MANUFACTURER |
| Shaft | 6 diameter, flat (D) type | MANUFACTURER |
| Shaft length on the listed standard parts | 20 | MANUFACTURER |
| Other shaft lengths (15, 25) | Offered by distributors under other part numbers | THIRD-PARTY *(excerpt)* |
| Push travel | 0.5 on most parts; a 1.5 version exists (for example EC11E15244B2) | MANUFACTURER |
| Push force | 6 N (+2.5 / -2) | MANUFACTURER |
| Detents / pulses | 18 / 9, 30 / 15 or 36 / 18 | MANUFACTURER |
| Life | 15,000 rotation cycles; 20,000 push cycles | MANUFACTURER |
| Operating temperature | -40 to +85 C | MANUFACTURER |
| Body dimensions, bushing thread and length, pin length | Only in drawing images that could not be read | NOT FOUND |

Do not assume the Alps part has the same bushing thread as the Bourns part. An M9 x 0.75 bushing is sometimes quoted for EC11 clones; no source here supports it: TYPICAL-NOT-VERIFIED.

### 12.3 6 x 6 through-hole tactile switch

Source: C&K PTS645 (radial-taped through-hole version) datasheet: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/646/pts645tr_4feb.pdf . MANUFACTURER.

| Fact | Value | Confidence |
|---|---|---|
| Body | 6.0 square, 3.6 high | MANUFACTURER |
| Plunger diameter | 3.5 | MANUFACTURER |
| Overall heights from the PCB to the plunger top, through-hole | 4.3, 5.0, 7.0, 9.5 | MANUFACTURER |
| A 13.0 height | Exists in the family but SMT only | MANUFACTURER *(excerpt)* |
| Actuation force options | 130, 160 (standard), 200, 260 gf | MANUFACTURER |
| Life | 100,000 operations | MANUFACTURER |
| Operating temperature | -20 to 70 C | MANUFACTURER |
| Pin spacing | 5.0 on this two-pin radial version | MANUFACTURER |
| Pin spacing of the common four-pin version | 6.5 x 4.5 | TYPICAL-NOT-VERIFIED |
| Travel | Not stated in this datasheet. 0.25 appears on a distributor listing for a comparable 6 mm Alps switch. | NOT FOUND for this part; 0.25 is TYPICAL-NOT-VERIFIED |

---

## 13. Friction / torque hinges near 0.6 N.m each

### 13.1 Sugatsune HG-TS (stainless torque hinge)

Source: Sugatsune catalogue page: https://www.sugatsune.com/content/site-assets/501_PDF/HG-TS_HG-DTA.pdf . MANUFACTURER.

| Model | Torque per hinge | Weight | Approximate leaf outline (see caution) |
|---|---|---|---|
| HG-TS03 | 3.1 lb.in (3.6 kgf.cm), about 0.35 N.m | 15.0 g | 32 wide x 37 high, 1.2 thick |
| **HG-TS07** | 6.2 lb.in (7.1 kgf.cm), about 0.70 N.m | 27.5 g | 32 wide x 48 high, 1.2 thick |
| HG-TS15 | 13.3 lb.in (15.3 kgf.cm), about 1.50 N.m | 64.1 g | 50 wide x 48 high, 2 thick |

- Initial torque tolerance -20 % to +40 %. For HG-TS07 that is roughly 0.56 to 0.98 N.m *(derived)*.
- Free stop anywhere from 0 to 180 degrees. Passed a 20,000-cycle open / close test. 304 stainless leaves, polyacetal friction tubes, four 4.3 diameter screw holes. The catalogue says at least two hinges per door.
- Caution: the outline sizes were read from a low-resolution catalogue drawing. Take them as approximate and pull the CAD from Sugatsune before modelling.

### 13.2 Southco ST constant-torque embedded hinge

Sources: distributor catalogue https://catalog.monroeengineering.com/item/embedded-hinges/st-constant-torque-embedded-hinges/st-7a-50sb-33 ;
Southco's own page https://shop.southco.com/en_us/st-7a-50sb-33 refused fetching.

| Part | Torque | Notes | Confidence |
|---|---|---|---|
| **ST-7A-50SB-33** | 0.56 N.m (5 in.lbf) in both directions | Zinc alloy; rivet or screw through-hole mounting | THIRD-PARTY (distributor listing of Southco data) |
| ST-7A-40SB-33 | 0.45 N.m both directions | Same family | THIRD-PARTY *(excerpt)* |
| ST-8A-80SB-50 | 0.54 N.m one way, 0.90 N.m the other | Asymmetric, useful when the lid should close more easily than it opens | MANUFACTURER *(excerpt)* |
| E6-10-208-50 | 0.9 N.m both directions | Next size up | MANUFACTURER *(excerpt)* |
| Body dimensions and cycle life | In trade drawing J-ST-7A and data sheet TD-ST-7-J, neither retrieved | - | NOT FOUND |

### 13.3 Reell PHC position hinge

Source: https://reell.com/product-listings/phc . MANUFACTURER.

| Fact | Value |
|---|---|
| Torque options | 0.44, 0.78, 1.22, 1.57, 2.01, 2.35, 2.79 N.m, symmetric |
| Nearest to 0.6 N.m | 0.44 or 0.78 |
| Rotation | 270 degrees |
| Cycle life | 50,000 |
| Weight | 42 g |
| Material | Zinc, natural or black |
| Mounting | Straight or countersunk holes for M4 or #8 screws |
| Body dimensions | In the 2D drawing reell_phc_rev_n.pdf, not retrieved: NOT FOUND |

### 13.4 Generic "laptop position hinge"

No catalogue item with a published torque and drawing was located: **NOT FOUND**.

---

## Summary of things NOT FOUND

1. Waveshare display: operating temperature; a printed dimension for the DSI connector's position and height (only scaled values); pillar thread depth; schematic; default scan orientation.
2. Raspberry Pi 2B: a mechanical drawing specific to the 2B (the B+ drawing is used); the DSI connector's distance from the short edge as a printed dimension; contact-side type and pitch of Raspberry Pi's own display cable in official text; `max_usb_current` in the current documentation.
3. HiBy R4: any operating or charging temperature.
4. Echo Mini: control and connector positions from FiiO itself (third-party only); reset-hole position; temperature.
5. Epomaker TH40: front and rear case heights; lateral position of the USB-C port; keycap-top height; any power or Mac / Win switch.
6. FFC: an explicit minimum bend radius, static or dynamic, from Molex, Wurth, Amphenol, TE or Sumida; the test conditions behind Molex's flex-life figures.
7. Heat-set inserts: maker-published pull-out or torque-out values in PETG or PLA; hole-depth guidance; Ruthex M5 long dimensions; any M5 strength figure in PETG or PLA.
8. Disc springs: Schnorr and Mubea tables were not opened (Spirol used instead).
9. Bambu Lab: the wiki page itself could not be fetched (values come from the official slicer profiles plus forum quotations of the wiki); no official figure for AMS purge area on the plate; several CLI flags (`--min-save`, `--repetitions`, `--ensure-on-bed`, `--assemble`) are not on the wiki page.
10. Filaments: Bambu PETG HF Z-direction rows and HDT at 1.8 MPa not confirmed against the PDF; Prusament PETG flexural modulus not in the edition opened.
11. Power banks: the auto-shutoff current threshold for every model; a Xiaomi 10000 "ultra slim" model; footprint of the Xiaomi Ultra Slim 5000.
12. Encoders and switches: Alps EC11E body, bushing and pin dimensions; Bourns pin length with certainty; travel of the 6 x 6 tactile switch.
13. Hinges: dimension drawings for the Southco ST-7A and the Reell PHC; any generic laptop hinge with published torque.

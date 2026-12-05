# MW-02 reference-design register

This is the short list of outside designs, guides, datasheets and manufacturer drawings that informed the MW-02 case, with what each one contributed and what the design actually does. Each reference carries an evidence tag: **[opened]** means the page or file was fetched and read, **[search excerpt]** means only a search-result snippet was seen, and **[manufacturer CAD]** means the number was read from the maker's own drawing or 3D model. Printables, MakerWorld and Thingiverse refused automated access, so no geometry was copied from any third-party model: every reference was used as a dimensional or mechanical reference only, and those model pages are leads whose licences and make counts are unverified. The full registers are `research/MECHANISM_REFERENCES_RAW.md` and `research/HARDWARE_RESOLVED_RAW.md`; nothing here was measured on a physical part.

## 1. Main hinge

Terms: a *pawl* is a small sprung finger that drops into a notch; a *detent* is the click position it makes; a *nyloc* is a nut with a nylon locking ring; a *rosette* (Hirth) joint is two rings of face teeth clamped together; *preload* is the clamping force a tightened screw leaves in a joint.

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Kapy CAD friction hinge page [opened] | https://kapycad.com/en/academy/machines/friction-hinge | Friction holding, screw layout | not stated | T = n x mu x F x r_m; a rigid clamped stack can lose all preload in under 0.01 mm of settling; head and nut both on the fixed part | Layout rule adopted; clamped friction rejected on this evidence |
| terminal-deck issue 2 [opened] | https://github.com/eduard-sukharev/terminal-deck/issues/2 | Pivot screw arrangement | not stated | Plain 0.2 mm pin hinge "does not hold the screen angle in the field"; bolt with captive nyloc, head and nut on the stationary side | Captive nyloc on the fixed part, as already drawn |
| Thick Brick cyberdeck [opened] | https://github.com/jaybeeunix/thick-brick-cyberdeck | Torque target | CC BY-NC-SA 4.0 | 0.891 kg screen held by bought Framework hinges rated 0.785 N.m | Target only; bought hinges are not allowed |
| Elesa TCC-AP toothed joint clamps [opened] | https://www.elesa.com/en/elesab2bstoreus/without-teeth-tcc-ap-s | Rosette precedent | commercial catalogue | 24 teeth give 15 degree steps, one screw and a self-locking nut | Not adopted: must be slackened to move the lid |
| BOSL2 hirth() [opened] | https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad | Rosette geometry | BSD-2-Clause (unverified on the page) | 60 degree teeth, matching tooth counts | Not adopted |
| Adjustable Simple Locking Hinge with Thumbscrew [search excerpt] | https://makerworld.com/en/models/3173867-adjustable-simple-locking-hinge-with-thumbscrew | Positive engagement | unverified | Teeth carry the load, not friction alone | Principle only |

**Design.** The existing hinge is retained: M5 x 25 button screws as pivots with captive nyloc nuts, head and nut both on the fixed (base) part. Holding is by two printed cantilever pawls clicking into notches at shut, 70, 85, 100 and 115 degrees, plus a hard stop at 115 where gravity also holds the lid back. Clamped plastic friction was considered and rejected because a rigid clamped stack loses preload with tiny settling. A rosette joint was not adopted because it must be slackened to move the lid. The detent pawl is the "printed pawl for a click" variant of positive engagement, and a pawl is unloaded whenever it sits in a notch, so it does not creep (slowly deform under constant load). Not copied from any model. MW-02 is printed in PLA since 2026-12-01; the computed holding torque is then 0.85 N.m (it was 0.57 in PETG), and test T1 is expected to ask for thinner pawls.

## 2. Sliding stabilizer

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| UF makerspace tolerance guide [opened] | https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/ | Rail clearance | not stated | Sliding 0.20 to 0.25 mm, loose 0.30 to 0.40 mm | Clearance band |
| Sovol tolerance blog [search excerpt] | https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit | Rail clearance | vendor blog | Rail 0.20 to 0.30 mm per side; PETG varies more than PLA | Clearance band |
| BOSL2 dovetail() [opened] | https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad | Slide profile | BSD-2-Clause (unverified on the page) | 1:6 slope, chamfered corners, entry slot | Considered; T rail used |
| Drawer slide rear detent [search excerpt] | https://printables.com/model/350654-drawer-slide-rear-detent | Click bump | unverified | Printed bump holds a slide at its end position | Principle only |
| Stand with pull-out support feet [search excerpt] | https://makerworld.com/models/602536 | Print method | unverified | Print-in-place feet at 0.3 mm need force to free | Rail printed separately |

**Design.** A separately printed T rail runs in a printed U-shaped guide with 0.3 mm side clearance and 0.2 mm vertical clearance (inside the 0.2 to 0.3 sliding band). A bump on a cantilever finger gives the click at stowed and deployed, and a lug is the hard stop.

## 3. Door hinge and catch

Terms: a *knuckle* is one barrel segment of a hinge; a *flexure* is a thin arm that bends instead of pivoting; *strain* is stretch as a fraction of length.

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| BOSL2 knuckle_hinge() [opened] | https://github.com/BelfrySCAD/BOSL2/wiki/hinges.scad | Hinge proportions | BSD-2-Clause (unverified on the page) | Defaults: 4 mm knuckle, 1.75 mm filament pin, 0.2 mm segment gap | Proportions: 4.4 mm knuckle, 1.75 mm pin |
| Filament hinge (Alex Krush) via Hackaday [article opened, model page not] | https://hackaday.com/2026/06/12/glue-in-hinge-design-tries-something-different/ and http://printables.com/model/943795-filament-hinge-for-use-in-design | Pin durability | unverified | Commenters report filament pins going brittle over time | Risk accepted, see below |
| Fictiv snap-fit guide [opened] | https://www.fictiv.com/articles/how-to-design-snap-fit-components | Latch arms | article | Root strain = 1.5 x t x y / L^2; print arms flat | Strain check |
| Hackaday "Oh Snap" [opened] | https://hackaday.com/2022/11/11/oh-snap-3d-printing-snapping-parts-without-breakage | Latch arms | article | PETG single-use ceiling 2.4 to 3.6 % strain; fillet the root | Strain limit |
| Bayer "Snap-Fit Joints for Plastics" [opened] | https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf | Latch arms | manufacturer guide | Cycled catch: about 60 % of the single-use strain, hence the 2 % guideline | Strain limit |

**Design.** Door hinge: a 1.75 mm filament pin in a 2.1 mm bore, with 4.4 mm knuckles. The reported brittleness of filament pins is accepted because the pin is light duty and a one-minute replacement; use a length of PETG filament for it if available, because a PLA filament pin is the kind reported to go brittle. Door latch: a printed sliding bolt on two flexure arms at 0.73 % strain. The 2 % guideline above is for a cycled PETG catch. MW-02 is now printed in PLA, which is more brittle, and no PLA strain limit was looked up, so the arms are to be handled with care and tried on the machine.

## 4. Keyboard retention

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Pocket cyberdeck (cobanov) [opened] | https://cyberdeck.cobanov.dev/ | Pocket | "open source", licence not named | Keyboard simply sits in a pocket | Lift-out pocket |
| Thick Brick cyberdeck [opened] | https://github.com/jaybeeunix/thick-brick-cyberdeck | Alternative | CC BY-NC-SA 4.0 | Tray screws into the keyboard's own factory holes | Not adopted |
| Cyber Steam Deck for YMDK ID75 [search excerpt] | https://www.printables.com/model/1194556-cyber-steam-deck-for-ymdk-id75-keyboard | Friction fit | unverified | Friction alone reported only "mostly okay" | Positive keeper added |
| Apache 1800 press-fit keyboard holders [search excerpt] | https://makerworld.com/en/models/3066052 | Holders | unverified | Two press-fit holders for a slim keyboard | Lead only |

**Design.** A lift-out pocket with printed ribs (0.3 mm play), finger recesses, and two printed turn buttons, each on one M3 screw tightened onto a printed boss so the button turns freely. The stabilizer interlock was removed.

## 5. Power-bank tray

A *blind-mate dock* is a fixed plug the device slides onto without the user seeing or handling the connector.

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| TT20 modular frame, powerbank log [opened] | https://hackaday.io/project/187584/log/212861 | Cable room | not stated | Bank as deep as its bay left no room for the cable | Free length at the port end |
| Dock for Ugreen 20000 mAh bank [search excerpt] | https://www.printables.com/model/660829-dock-for-battery-bank-ugreen-20000mah-usb-c | Docking | unverified | Blind-mate plug had to be hot-glued in place | No dock |
| Cyberdeck Raspberry Pi 4/5 [search excerpt] | https://makerworld.com/en/models/1440390-cyberdeck-raspberry-pi-4-5 | Cable | unverified | Flat angled USB-C cable plugged by hand | Hand-plugged cable |
| ClipDeck batt mount [search excerpt] | https://makerworld.com/models/2164317 | Retention | unverified | Two hook-and-loop straps | Not adopted |

**Design.** An open slide-out tray with a hand-plugged short cable and 43 mm free at the bank's port end (25 to 30 recommended). There is no blind-mate dock, because the one documented dock needed hot glue.

## 6. Port shutters

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Bambu P2S USB cover with dual stop [search excerpt] | https://makerworld.com/models/2591490 | Stops | unverified | Captive cap with a stop at open and at closed | Stop at each end |
| P2S/X2D sliding USB port cover [search excerpt] | https://makerworld.com/models/2835219 | Captive slide | unverified | Cover slides aside and stays attached | Captive shutter |
| Midnight Sun USB-C port cover [search excerpt, page returned empty] | https://uwmidsun.atlassian.net/wiki/x/dYDqg | Clearance | unverified | Soft lock; rails needed about 0.5 mm extra per side | Caution on tight rails |
| Slide Lock Case, single dovetail [search excerpt] | https://thangs.com/m/908531 | Print method | unverified | Slides printed as separate parts | Printed separately |

**Design.** A flat captive slide behind a screwed track plate, 0.2 mm per side, with a 0.35 mm bump dropping into 0.5 mm dimples at each end and the thumb-slot ends acting as stops. There is no sprung strip.

## 7. Screws and nut pockets

Terms: a *self-tapping pilot* is a plain hole the machine screw cuts its own thread into; *across flats* is the width of a hex nut between opposite faces; a *captive nut* sits in a printed pocket so it cannot turn.

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Bambu forum: designing screw holes [opened] | https://forum.bambulab.com/t/how-to-design-screw-holes-for-3d-printing/217352 | M3 pilot | forum post | PETG Basic on X1: 2.72 upright, 2.90 lying | Pilot 2.7; T2 checks both |
| OpenFlexure merge request 371 [opened] | https://gitlab.com/openflexure/openflexure-microscope/-/merge_requests/371 | Nut pocket | not stated on the page | M3 nut 5.32 to 5.5 across flats, 6.01 minimum across corners; standard trap 5.7 | Basis of the 5.7 recommendation |
| Prusa forum: screw holes and nut pockets [opened] | https://forum.prusa3d.com/forum/english-forum-general-discussion-announcements-and-releases/designers-and-engineers-here-are-the-precise-dimensions-of-screw-holes-and-nut-pockets | Holes, pockets | forum post | Clearance 3.286, self-tap 2.791, hex pocket 5.456 (press fit) | Cross-check |
| Roland Smith: M3 screws and captive nuts [opened] | https://rsmith.home.xs4all.nl/3d-printing/m3-hexagon-socket-head-cap-screws-and-captive-nuts-in-3d-fdm-prints.html | Nut pocket | CC BY-NC-ND 4.0 | Slightly oversized pockets work in PETG; pull the nut home with the screw | Assembly method |
| Hackaday: self-tappers instead of inserts [opened] | https://hackaday.com/2025/09/02/no-need-for-inserts-if-youre-prepared-to-use-self-tappers | Joint choice | article | Direct threads strip if cycled often | Captive nuts for service joints |
| BOSL2 screws.scad [opened] | https://github.com/BelfrySCAD/BOSL2/wiki/screws.scad | Pilot rule | BSD-2-Clause (unverified on the page) | Self-tap = diameter minus 0.72 x pitch (M3: 2.64) | Cross-check |

**Design.** M3 clearance holes are 3.4 mm. The self-tapping pilot is drawn at 2.7 mm; test piece T2 checks both orientations, and lying holes may need easing with a 2.5 mm drill. The forum figures above are for PETG; MW-02 is now printed in PLA, so T2 decides the size. Hex nut pockets are 5.9 mm across flats as drawn (5.7 recommended; T2 offers 5.7 / 5.9 / 6.1). Captive nuts are used for joints opened in service (SD hatch, keel, stabilizer guides). The M5 pivot bore is 5.3 mm. The ISO 273 clearance figures (M3 3.4, M5 5.3 close) were quoted from memory, not from an opened page. Since 2026-12-01 the 18 joints that are opened in service use M3 heat-set inserts instead of self-cut threads: 4.0 mm printed hole for a 4.6 mm insert, at least 1.6 mm of wall, 5.7 mm long where the plastic allows and 3.0 mm where it does not. Those figures are the CNC Kitchen and Ruthex size tables as reproduced by a reseller (https://www.3djake.com/ruthex/threaded-insert-m3-100-pieces); the makers' own pages refused automated access, and neither publishes a hole depth, so the holes are drawn insert length plus 0.8 mm. T2 offers 3.9, 4.0 and 4.1 mm holes.

## 8. Display cable

Terms: an *FFC* is a flat flexible cable; *DSI* is the Pi's display connector; a *service loop* is a free length of slack cable.

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Talmir / Pro-Power FFC datasheet [opened] | https://www.talmir.co.il/gallery/1565020316.pdf | Bend radius | datasheet | 1.00 mm pitch FFC at 5 mm radius: minimum 30,000 cycles | Floor for the 7.2 mm radius |
| JLCPCB FPC vs FFC [opened] | https://jlcpcb.com/blog/fpc-vs-ffc | Bend radius | vendor blog | IPC-2223: dynamic bend 100 x thickness or more | Cross-check |
| Hackaday: Friendly Flexible Circuits, the cables [opened] | https://hackaday.com/2024/02/07/friendly-flexible-circuits-the-cables | Handling | article | Never refold; sharp bend-and-straighten breaks conductors | No fold in the moving span |
| Framework community cable threads [search excerpt] | https://community.frame.work/t/display-cable-situation/28004.md | Failure mode | forum | Real failures come from rubbing and pinching, not the bend | Reason the free loop was rejected |
| Thick Brick cyberdeck [opened] | https://github.com/jaybeeunix/thick-brick-cyberdeck | Cover | CC BY-NC-SA 4.0 | Removable cover comes off without unplugging the cable | Removable cover kept |

**Design.** The existing guide that ends on the hinge axis is retained; its computed smallest radius is 7.2 mm against the 5 mm at which the datasheet shows 30,000 cycles. A free service loop was evaluated and rejected for this hinge because the lid's spine closes to 1 mm above the base rail and an uncontrolled loop has pinch points there. The removable cover is kept and there is no fold in the moving span.

## 9. Raspberry Pi 2B geometry

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Official B+ mechanical drawing, DXF (PDF twin) [manufacturer CAD] | https://pip-assets.raspberrypi.com/categories/576-raspberry-pi-model-b/documents/RP-008352-DS-1-raspberry-pi-b-plus-mechanical-drawing.dxf | Board, ports, openings | not stated in the file | Board 85.0 x 56.0, holes 58 x 49; overhangs: jack 2.50, HDMI 1.50, microSD card 2.33, USB and Ethernet 2.00; card centre 28.0 from the long edge | All values taken |
| Raspberry Pi display documentation [maker page] | https://www.raspberrypi.com/documentation/accessories/display.html | DISPLAY socket | maker's page | Contacts face the USB / Ethernet end | Cable orientation |
| Raspberry Pi 2B, 3B, 3B+ Snap Case, by Scott [downloaded and measured 2026-12-01] | https://makerworld.com/en/models/1773397-raspberry-pi-2b-3b-3b-snap-case | Pi 2B, 3B, 3B+ | MakerWorld Exclusive License: used as a dimensional reference only, no geometry copied | Proven: about 2.6k prints, rated 4.9 from 72 ratings, PLA. Measured from its STL (0.5 mm grid): case 91.2 x 62.2, so 3.1 mm from board edge to outer face; Ethernet opening 17.0 wide; each USB opening 15.5 wide x 15.5 high; HDMI opening 18 wide; A/V opening 7 wide; microSD opening 13 wide. Opening centres from the board edge: Ethernet 10.4, USB 29.15 and 47.15, HDMI 31.9, A/V 53.4, microSD 27.9 | Confirms our connector positions, which come from the official drawing, to within 0.2 mm (10.25, 29.0, 47.0, 32.0, 53.5, 28.0). Our Ethernet opening is the same 17.0. Our USB openings were 15.0 wide and become 15.5 to match |
| Board dimensions guide (unofficial) [search excerpt] | https://salivity.github.io/sbc/article/raspberry-pi-model-b-board-dimensions-guide | Under-board height | third party | 2.5 to 3.0 mm below the board, under the 4.5 limit | Check at first fit |
| Pi case with VESA mounts [search excerpt] | https://www.thingiverse.com/thing:922740 | Fit lead | unverified | Long-standing case for B+ / 2B / 3B | Lead only |

**Design.** Dimensions come from the official B+ drawing (the 2B is form-factor identical). Resolved: jack overhang 2.50, microSD overhang 2.33, card position 28.0, DISPLAY contact side, and HDMI overhang, which is 1.5 and not the 1.2 assumed earlier. The DXF carries no heights; the PDF gives USB 16.0 as the tallest part above the board.

## 10. Waveshare 5inch DSI LCD geometry

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Official STEP, Rev2.2 [manufacturer CAD] | https://files.waveshare.com/upload/e/ed/5inch_DSI_LCD_3D_Drawing.zip | Whole module | no licence text in the zip | PCB 121.00 x 76.00 x 1.60; stack 9.00; 8 pillars M2.5, 4.00 tall, 5.5 diameter; outer four on 113 x 68; DSI socket 5.68 tall | All values taken |
| Official DXF [manufacturer CAD] | https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch-dsi-lcd_2D_Drawing.zip | Cross-check | not stated | 22 dimensions, same as the PDF | Cross-check |
| Official PDF drawing [opened] | https://files.waveshare.com/wiki/5inch%20DSI%20LCD/5inch%20DSI%20LCD.pdf | Cross-check | not stated | Stack 9.00, overall 13.00, back-view handedness | Cross-check |
| Wurth 15-way FFC datasheet [maker drawing] | https://www.we-online.com/components/products/datasheet/686715050001.pdf | Ribbon ends | datasheet | Generic cable: 0.29 to 0.34 thick at the contacts, stiffener 10 long | Not the supplied cable; check |
| Waveshare 5 DSI LCD frame [search excerpt] | https://www.printables.com/model/551303-waveshare-5-dsi-lcd-frame | Fit lead | unverified | Variant fitted not confirmed | Lead only |

**Design.** Dimensions come from the official STEP, DXF and PDF. Resolved: stack 9.00, pillars 4.00, and three values that differ from the earlier assumptions: the tallest rear part is the DSI socket at 5.68 (not 5), and the socket centre is 106.6 from the left and 38.0 from the top (not 107 / 37). The LCD is now trapped between four printed lid posts with locating pegs in its M2.5 pillars and the screwed bezel, so no M2.5 screws are used.

## 11. TH40, HiBy R4, Echo Mini and power banks

| Reference | URL | Applies to | Licence | Relevant dimensions or principle | Adopted in MW-02 |
|---|---|---|---|---|---|
| Epomaker TH40 product page [search excerpt] | https://epomaker.com/products/epomaker-th40 | Keyboard envelope | maker's page | 258 x 97 x 35; corner radius and draft not published | Pocket envelope |
| Notebookcheck TH40 review [third-party review; a second review agrees] | https://www.notebookcheck.net/Epomaker-TH40-mechanical-keyboard-hands-on-review-Tiny-keyboard-hides-big-keyboard-energy.916447.0.html | Strap loop | third party | Strap unscrews; the plastic loop is moulded and not removable (a second review agrees) | Fact recorded; mm not published |
| TechPowerUp TH40 review [search excerpt] | https://techpowerup.com/review/epomaker-th40-wireless-mechanical-keyboard/3.html | USB-C and switch | third party | Rear edge, left end, low on the wall; no mm | Consistent with the placeholder |
| Epomaker STL library [maker page] | https://epomaker.com/pages/maker-downloads | TH40 model | CC BY-NC 4.0 | TH60 and Galaxy65 parts only | No printable TH40 model found |
| FiiO Echo Mini quick start guide [maker document] | http://fiio-instruction.oss-us-west-1.aliyuncs.com/%E5%BF%AB%E9%80%9F%E5%85%A5%E9%97%A8/2025/ECHO%20MINI%20EN.pdf | Echo Mini edges | maker's page | Which control is on which edge; positions scaled to +/- 2 mm | Generous notches only |
| Echo Mini body model [search excerpt] | https://www.printables.com/model/1261151-fiio-snowsky-echo-mini | Echo Mini body | unverified | "Made with Fusion and calipers" | Lead only |
| HiBy R4 guide [maker page] | https://guide.hiby.com/en/docs/products/audio_player/hiby_r4/guide | HiBy R4 edges | maker's page | Edges only; no dimension drawing | Owner must measure |
| Nitecore NB10000 data sheet [maker document] | https://www.nitecore.com/storage/images/album/uploads/FLASHLIGHTS/download/nb10000.pdf | Placeholder bank | maker's page | 121.9 x 59 x 10.6 mm, 150 g; all ports on one end | Placeholder bank class |

**Design.** Published: the TH40 envelope, the edge layouts of both players, and the dimensions of the candidate banks. Not published: any TH40 height breakdown or port position, any HiBy R4 position, and any bank's auto-off current. The TH40 strap loop is moulded and not removable, and no printable TH40 model was found. The placeholder bank is the Nitecore NB10000 class, 121.9 x 59 x 10.6 mm, 150 g.

## Not found

- A measured long-term holding torque for any fully printed lid hinge.
- Any printed-cyberdeck build that reports an FFC failing at the hinge, or that documents its service loop dimensions.
- CNC Kitchen direct-thread test figures (the guessed URL returned 404), and any M5 self-tapping data for PETG.
- Raspberry Pi PCB thickness and under-board height from Raspberry Pi itself.
- Waveshare LCD net mass, and which side the DSI ribbon's contacts face on the LCD board.
- Any position in mm on the HiBy R4.
- TH40 front and rear heights, keycap-top height, corner radius, port offsets and strap-loop protrusion; its mass is quoted as both 445.3 g and "about 0.5 kg".
- A printable TH40 model on any site.
- Auto-off current for any power bank, and any report of these banks running a Raspberry Pi.
- Licence and make counts for every Printables, MakerWorld and Thingiverse model listed above.


## Player cases supplied by the owner, measured 2026-12-01

The owner downloaded these and handed them over as dimensional references. Only measurements were taken (cavity size, outline, where the openings are); no geometry was copied, and the files are not in this repository. The figures are in `generate.py` (`R4_OUTLINE`, `R4_PORTS`, `ECHO_BODY`).

| File | From | What it gave | How it was used |
|---|---|---|---|
| `R4 Case v2.stl`, a tight clip-on case | https://www.printables.com/model/1233608-hiby-r4-slim-case (the owner's link; the page itself was not opened) | Cavity 68.24 wide, 130.11 long over the handle and 127.0 right of it, 16.8 deep under the lip. Corner cut-offs of 5 mm top left and bottom right. Openings on all four edges and a window in the back | `insert_r4` pocket outline, thickness 16.8 instead of the published 18.5, every cut-out, the back window |
| `Echo Mini Case V5 TPU.3mf`, a cassette-style sleeve | MakerWorld, "Fiio SnowSky Echo Mini Case, TPU Edition" | Cavity 80.84 x 54.02 x 14.4; a 22.5 mm slot in each end; no button openings | Start of the plug channel in `insert_echo`. Size not adopted: the owner's printed insert already fitted at 80 x 54.5 |
| `snowsky_echomini_a.stl`, `_b.stl`, `_button.stl`, a two-part hard case | source not stated by the owner | Cavity 80.35 x 54.9 x 13.9; five buttons along one long edge at 8-16.5, 20.5-37, 40-48, 52-60 and 64-72 mm from one end | Width and reach of the button cut-out in `insert_echo` |

HiBy's own front-view product image (store.hiby.com) was scaled to the published length as a cross-check of the R4 outline; it agrees with the case within 0.5 mm.

## MakerWorld leads found 2026-12-01, not yet downloaded

Found by browsing MakerWorld signed in as the owner. Print and download counts are as the search page showed them. None of these has been opened or measured yet.

| Model | URL | Useful for |
|---|---|---|
| Fiio SnowSky Echo Mini Case, Hard Plastic Edition, by Aizat Mazlan | https://makerworld.com/en/models/1596691-fiio-snowsky-echo-mini-case-hard-plastic-edition | Echo Mini button and socket positions (replaces the scaled figures in the measurement sheet) |
| Snowsky Echo Mini Retro Case | https://makerworld.com/en/models/2283507-snowsky-echo-mini-retro-case | Second source for the same positions |
| Hiby R4 - charge and listen stand, by Pela and Nen; DAC Cooling Stand: Hiby R4, by Hrki | search "hiby r4" on MakerWorld | Positions of the R4's bottom sockets. No full R4 case was found, so its side button positions still need a photo with a ruler |
| Raspberry Pi + Waveshare 5-inch DSI connected touch display Case | search "waveshare 5inch dsi" on MakerWorld | Not needed: the display dimensions already come from Waveshare's own CAD |
| Epomaker TH40 | none found (the search only returns TH80 parts) | The keyboard has to be measured, as it has been |
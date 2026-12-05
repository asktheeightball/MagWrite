# MW-02 mechanism references (raw research register)

Compiled 2026-12-01 by web research only. No CAD was touched.

## How to read this

Status tags in the Evidence column:

- **opened**: the page was fetched and read; the facts in the row come from it.
- **search excerpt**: the page appeared in search results but could not be opened. Printables, MakerWorld, Thingiverse and STLFinder all refuse automated fetches (HTTP 403), so every model page on those sites is "search excerpt" and its licence and make counts are **(unverified)**. Open them by hand before copying geometry.
- **derived**: my own arithmetic or inference from the opened sources, not a published figure.
- **standard**: a figure quoted from an ISO/DIN standard from memory, not from an opened page.

Headline gap: no source found gives a measured long-term holding torque for a fully printed lid hinge. The nearest numbers are for bought hinges on a lid of the same mass (topic 1, Thick Brick).

Design load used below: lid 0.95 kg, centre of gravity 90 mm from the axis, so 0.84 N.m with the lid horizontal, 0.42 N.m at 120 degrees open (0.84 x sin 30), and zero at 90 degrees (derived).

---

## 1. Lid hinges that hold a heavy lid

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| Thick Brick cyberdeck (jaybeeunix) | https://github.com/jaybeeunix/thick-brick-cyberdeck | CC BY-NC-SA 4.0 | opened; 0 stars, but a PETG test build is reported printed and working | Closest match in mass: screen assembly 0.891 kg. Uses a bought Framework 13 hinge kit rated 0.785 N.m, quoted service margin x1.43. This is the torque target a printed hinge must meet. Hinge-fit coupon: 0.30 and 0.20 mm undersize rows were loose, 0.10 mm was chosen. |
| Friction hinge academy page (Kapy CAD) | https://kapycad.com/en/academy/machines/friction-hinge | not stated | opened; tutorial, no build evidence | Axial friction torque T = n x mu x F x r_m (n sliding faces, r_m mean face radius). PETG on steel washer mu 0.2 to 0.35; grease cuts holding 2 to 4 times. Safety factor about 1.5 on the low mu. A rigid clamped stack can lose all its preload in under 0.01 mm of settling; a printed spring creeps. Print knuckles with the axis vertical so the faces are flat layers. Sliding fit 0.15 mm per side on an enclosed CoreXY. Head and nut both on the fixed part. PETG service limit under load about 50 C. |
| terminal-deck issue 2 (eduard-sukharev) | https://github.com/eduard-sukharev/terminal-deck/issues/2 | not stated | opened; design decision record, field validation not reported | States that a 0.2 mm clearance pin hinge "does not hold the screen angle in the field". Replacement: lid knuckle clamped between a base knuckle and an end cheek by an M3 bolt with a captive nyloc nut, head and nut both on the stationary side, tightened from outside under a service cap to take up wear, cable tunnel in the base knuckle. Uses steel washers between rubbing faces (not allowed for MW-02 friction faces unless washers count as screw hardware). |
| Pocket cyberdeck (cobanov) | https://cyberdeck.cobanov.dev/ | "open source", licence not named | opened | Two M3 x 20 screws are the hinge pins and tightening them adds friction. Author calls the hinge the weakest part of the design. 0.1 mm print error moves the 112 degree stop by about 2 degrees. PLA, 3 walls, 20 % gyroid. Small 138 x 81 mm lid, so not proof for 0.9 kg. |
| Khadas LCD mount thread | https://forum.khadas.com/t/lcd-mount-for-khadas-captain-edge-edge-v/3336?page=4 | forum post | opened; acrylic not printed | Washer stack that stopped the nut backing off: screw, toothed washer, fixed leaf, moving leaf, nylon washer, nyloc nut. Needed about 100 open/close cycles to bed in and then held. Plain spring-and-washer stack settled looser. Months-long reliability not shown. |
| Elesa TCC-AP toothed hinged joint clamps | https://www.elesa.com/en/elesab2bstoreus/without-teeth-tcc-ap-s | commercial catalogue | opened | Industrial precedent for a toothed (rosette) joint in glass-filled polyamide clamped by one screw and a self-locking nut: 24 teeth giving 15 degree steps at 18 mm, 36 teeth giving 10 degree steps at 30 mm. |
| BOSL2 hirth() | https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad | BSD-2-Clause (unverified on the page) | opened; library documentation | Parametric Hirth (rosette) face teeth. Default tooth angle 60 degrees; mating parts need the same tooth count and opposite cone angles; chamfer or rounding is applied fully at tips and half in valleys; even tooth counts need a half-tooth rotation to mate. |
| Hirth joint for Manfrotto rosette | https://stlfinder.com/model/hirth-joint-nzyj7sJp/4738817 | (unverified) | search excerpt | 25 teeth, 60 degree profile, 25 mm outside diameter, 14 mm inside diameter. |
| OpenSCAD list thread on Hirth joints | https://lists.openscad.org/empathy/thread/VQANIGFJP6IKCUW7RHP35GHH6UGZM2B2?page=9 | mailing list | search excerpt | Low tooth counts distort the tooth angle (4 teeth measured 76.8 degrees instead of 60; 44 teeth measured 60.16). Load on the teeth runs parallel to the layers when the joint is printed flat. |
| Adjustable Simple Locking Hinge with Thumbscrew | https://makerworld.com/en/models/3173867-adjustable-simple-locking-hinge-with-thumbscrew | (unverified) | search excerpt | Serrated teeth between the two halves engaged by a thumbscrew; positive engagement, not friction alone. More walls and infill for higher load. |
| Friction hinge (MakerWorld 1621388) | https://makerworld.com/models/1621388 | (unverified) | search excerpt | M3 socket screw plus nylon lock nut clamps the hinge; frames printed upright with small supports under head and nut recesses. |
| Adjustable friction hinge (MakerWorld 821868) | https://makerworld.com/en/models/821868 | (unverified) | search excerpt | Recommends PETG or stronger. Uses an M3 heat-set insert, which MW-02 forbids; swap for a captive nut. |
| Friction Hinge Mechanism | https://www.printables.com/model/658393-friction-hinge-mechanism | (unverified) | search excerpt | Printed friction mechanism whose resistance is claimed independent of angle. |
| Multifunction Arm Hinge (laptop holder) | https://www.printables.com/model/1045601-multifunction-arm-hinge-eg-for-laptop-holder | (unverified) | search excerpt | Gear-style face teeth; designer notes tooth angle affects alignment. |
| Thingiverse hinges: lfenske 697522, SE21 3384449, WinterfoxJP 4546342 | https://www.thingiverse.com/thing:697522 , https://www.thingiverse.com/thing:3384449 , https://www.thingiverse.com/thing:4546342 | (unverified) | search excerpt | Excerpts mention an adjustable-angle hinge on an M5 bolt and nut for small displays and one with an M4 bolt threaded into the lower part; which thing is which was not confirmed. |
| Parametric articulating clamp | https://stlfinder.com/model/parametric-clamp-for-articulating-mount-BZ9XznZd/4970121 | (unverified) | search excerpt | 45 degree teeth chosen because they print without support; knurled bolt. |
| r/cyberDeck "Lid resistance" thread | https://lr.us.psf.lt/r/cyberDeck/comments/1ezbbec/lid_resistance_how_do_you_make_the_screen_stay_in | forum | search excerpt (connection refused) | Community answers lean on lid stays, gas struts or bought friction hinges, not printed friction alone. |
| Print in Place Geared Hinge (E. Soderberg) via Hackaday | https://hackaday.com/2022/01/24/one-piece-geared-hinge-can-take-the-weight | (unverified) | opened (article and comments) | Commenters warn that plastic flows under sustained load (creep); no long-term test was given. |

**Recommended simplest proven approach.** Do not rely on clamped plastic friction to hold 0.84 N.m for years: every opened source that discusses it reports settling or loss of preload, and the one build at this lid mass bought its hinges. Use a rosette (Hirth-style face tooth) joint at each end of the hinge, clamped by one M5 bolt with a captive nyloc nut: the teeth carry the torque positively and the bolt only has to stop the faces separating, so creep reduces clamp force without releasing the lid. Starting numbers: 24 teeth for 15 degree steps (gives 90, 105 and 120 degrees), 60 degree included tooth angle, tips and roots chamfered, tooth ring about 16 mm inside and 32 mm outside diameter (mean radius 12 mm), 4 perimeters, printed with the hinge axis vertical. Derived check: at 0.84 N.m shared across the ring at 12 mm radius the tangential load is 70 N and the separating force is about 40 N, far below what an M5 nyloc holds. To move the lid, slacken a printed thumb knob about three turns (derived: tooth height at these numbers is roughly 2 mm after chamfers and an M5 thread advances 0.8 mm per turn; a lower tooth or a 90 degree tooth angle cuts this), or add a printed cantilever pawl if a one-handed click is wanted. If stepless friction is preferred anyway, size it at safety factor 1.5 with mu 0.2: two hinges with two faces each at 12 mm mean radius need about 130 N preload per hinge (derived), expect to retighten, and keep the adjusting screw reachable.

---

## 2. Captive sliding supports and pull-out legs

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| UF makerspace tolerance guide (Prusa MK4/XL) | https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/ | not stated | opened | Separately printed parts: sliding 0.20 to 0.25 mm, loose 0.30 to 0.40 mm, snug or locating 0.15 to 0.20 mm. |
| BOSL2 dovetail() | https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad | BSD-2-Clause (unverified on the page) | opened | Default slope 1:6 (woodworking 1:4, 1:6, 1:8); a taper lets a long slide assemble freely then wedge; chamfer the corners; female joints mid-surface need an entry slot. |
| Kapy CAD friction hinge page | https://kapycad.com/en/academy/machines/friction-hinge | not stated | opened | Sliding fit 0.15 mm per side on an enclosed CoreXY, 0.20 mm on a bedslinger. |
| Sovol / Snapmaker tolerance blogs | https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit | vendor blog | search excerpt | Sliding dovetail or rail 0.20 to 0.30 mm per side; friction rises sharply below 0.20. PETG varies more than PLA. |
| Thick Brick cyberdeck | https://github.com/jaybeeunix/thick-brick-cyberdeck | CC BY-NC-SA 4.0 | opened | Kickstand feet exist but are held shut by magnets (excluded for MW-02); coupon result above is the useful part. |
| Travel phone stand with deployed-arm detent | https://www.makerworld.com/en/models/1176506 | (unverified) | search excerpt | A detent holds the support arm when deployed. |
| Drawer slide rear detent | https://printables.com/model/350654-drawer-slide-rear-detent | (unverified) | search excerpt | Printed bump detent that holds a drawer closed; reference for bump shape. |
| Stand with pull-out support feet (MakerWorld) | https://makerworld.com/models/602536 | (unverified; which listing carried the quote not confirmed) | search excerpt | 0.3 mm tolerance print-in-place feet that need force to free after printing. |

**Recommended simplest proven approach.** A T-slot or 1:6 dovetail leg printed separately from its channel, 0.20 mm clearance per side as the first coupon and 0.25 mm as the fallback, never printed in place. Give the deployed position a positive click with a bump on a cantilever arm that is part of the leg (see topic 3 for the arm), dropping into a pocket in the channel, plus a hard end stop so the leg cannot leave the body. Print a 30 mm coupon of the slide before committing the body.

---

## 3. Small door hinges and printed catches

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| BOSL2 knuckle_hinge() | https://github.com/BelfrySCAD/BOSL2/wiki/hinges.scad | BSD-2-Clause (unverified on the page) | opened | Default pin is 1.75 mm filament; knuckle diameter 4 mm; gap between segments 0.2 mm; pin hole enlarged by twice the slop value; pin clearance of one or two layer heights so the leaf closes flat. A screw can be the pin: clearance holes in all knuckles and a self-tap hole in the last one. Print-in-place variant uses 45 degree cones. |
| Filament hinge for use in design (Alex Krush) via Hackaday | https://hackaday.com/2026/06/12/glue-in-hinge-design-tries-something-different/ and http://printables.com/model/943795-filament-hinge-for-use-in-design | (unverified) | article opened; model page not | 1.75 mm filament pin captured by the assembly. Commenters report filament pins going brittle and breaking over time and suggest a sturdier pin. |
| Hackaday "Oh Snap" (Al Williams) | https://hackaday.com/2022/11/11/oh-snap-3d-printing-snapping-parts-without-breakage | article | opened | PETG elongation at break about 24 %; design at 10 to 15 % of that, so 2.4 to 3.6 % strain. Longer arm, smaller undercut, never grow the hook up off the bed. Comment citing Shigley: root fillet at least one third of arm thickness (Kt about 1.4). |
| Fictiv snap-fit guide | https://www.fictiv.com/articles/how-to-design-snap-fit-components | article | opened | Strain at root = 1.5 x t x y / L^2 (t thickness, y deflection, L length). Print arms parallel to the bed; halve the allowable strain for an arm built along Z. Add 0.1 to 0.3 mm clearance. |
| Bayer "Snap-Fit Joints for Plastics" | https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf | manufacturer guide | opened (PDF text extracted) | Amorphous plastics up to about 70 % of yield strain for a single assembly; for frequent separation use about 60 % of the single-assembly value. Tapering the arm to half thickness at the tip raises permissible deflection by more than 60 %. No PETG row in its table. |
| BOSL2 snap_pin() and rabbit_clip() | https://github.com/BelfrySCAD/BOSL2/wiki/joiners.scad | snap pin geometry CC BY-SA | opened | Snap pin presets: clearance 0.2, preload 0.2, e.g. "medium" 4.6 mm diameter, 0.45 snap, 1.4 thick. Rabbit clip tested in PLA at 0.1 clearance, socket about 0.4 mm deeper than the clip. |
| Snapmaker hinge article | https://www.snapmaker.com/blog/3d-printed-hinges/ | vendor blog | search excerpt | Print-in-place pin to barrel gap 0.2 to 0.3 mm; orient so strands run along the pin. |
| Small hinge for DIY projects | https://www.printables.com/model/263096-small-hinge | (unverified) | search excerpt | Quick-print hinge using a length of 1.75 mm filament as the pin. |

**Recommended simplest proven approach.** Door hinge: knuckles of 5 to 6 mm diameter with an M3 screw as the pin (clearance through all knuckles, self-tap into the last), because the filament pin is the documented failure point; a 1.75 mm filament pin in a 2.0 mm hole is acceptable for a light door that is easy to re-pin. Catch: a cantilever printed flat in XY, designed to no more than 2 % root strain for a catch that is cycled (about 60 % of the 3.6 % single-use ceiling), 1 % if it must stand in Z. Worked size (derived): 1.6 mm thick, 20 mm long, 1.5 mm undercut gives 0.9 % strain; root fillet 0.6 mm or more; taper to half thickness at the tip if more travel is needed; 45 degree lead-in on the hook.

---

## 4. Removable keyboard retention

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| Thick Brick cyberdeck | https://github.com/jaybeeunix/thick-brick-cyberdeck | CC BY-NC-SA 4.0 | opened | Tray screws to the keyboard through its own 10 factory mounting holes into stepped printed posts; it does not grip the keyboard. |
| Pocket cyberdeck (cobanov) | https://cyberdeck.cobanov.dev/ | not named | opened | Keyboard simply sits in a pocket in the base; the phone bay uses a printed latch tab that clicks in behind the device. |
| Cyber Steam Deck for YMDK ID75 | https://www.printables.com/model/1194556-cyber-steam-deck-for-ymdk-id75-keyboard | (unverified) | search excerpt | Parts left unpinned and reported "mostly okay" on friction fit alone. |
| Hackaday.io keyboard build log | https://hackaday.io/project/195590-keyboard-thingo/log/239661-update | (unverified) | search excerpt | Keyboard drops in and rests on printed supports. |
| Apache 1800 press-fit keyboard holders | https://makerworld.com/en/models/3066052 | (unverified) | search excerpt | Two press-fit holders for a slim keyboard. |

**Recommended simplest proven approach.** A lift-out pocket with 0.3 to 0.4 mm clearance all round (the "loose" band from topic 2), a finger scallop on one edge, and one or two printed turn buttons on M3 screws into captive nuts to stop it falling out when the deck is carried. No source showed a better-proven fully printed retention than pocket plus a simple positive keeper; friction fit alone is reported only as "mostly okay".

---

## 5. Power-bank trays with an accessible short cable

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| TT20 modular frame, powerbank module log | https://hackaday.io/project/187584/log/212861 | not stated | opened | Bank sits in a screwed box with a bottom cutout for cooling. Lesson: the bank was as deep as the bay, leaving no room for the cable; plan a cable channel or put the bank at the end of the bay. |
| Cyberdeck Raspberry Pi 4/5 (MakerWorld) | https://makerworld.com/en/models/1440390-cyberdeck-raspberry-pi-4-5 | (unverified) | search excerpt | Flat angled USB-C cable plugged into the bank from outside through a hole in the case. |
| ClipDeck batt mount for Steam Deck | https://makerworld.com/models/2164317 | (unverified) | search excerpt | Bank held by two hook-and-loop straps, non-permanent. |
| Dock for Ugreen 20000 mAh bank | https://www.printables.com/model/660829-dock-for-battery-bank-ugreen-20000mah-usb-c | (unverified) | search excerpt | Blind-mate dock: the cable had to be hot-glued because a zip tie did not hold the plug in position. Evidence against blind mating. |

**Recommended simplest proven approach.** Open tray with a printed strap or turn-button keeper, and a short right-angle USB-C cable that the user plugs by hand. Leave at least the plug-plus-bend length free at the port end (about 25 to 30 mm for a right-angle plug, derived) and a finger opening. The one documented blind-mate dock needed glue to hold the plug, so avoid docking.

---

## 6. Sliding port covers and dust shutters

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| Bambu P2S USB cover with dual stop | https://makerworld.com/models/2591490 | (unverified) | search excerpt | Captive sliding cap with a mechanical stop at both open and closed positions. |
| P2S/X2D sliding USB port cover | https://makerworld.com/models/2835219 | (unverified) | search excerpt | Cap slides aside and stays attached, so nothing to lose. |
| Midnight Sun catamaran USB-C port cover | https://uwmidsun.atlassian.net/wiki/x/dYDqg | (unverified) | search excerpt (page returned empty) | Soft lock holds the cover shut; rails needed about 0.5 mm extra clearance per side; a glued-in piece acts as the end stop. |
| Slide Lock Case, single dovetail | https://thangs.com/m/908531 | (unverified) | search excerpt | Dovetail slides must be printed as separate parts, not in place. |

**Recommended simplest proven approach.** A flat shutter in a T-slot at 0.25 mm clearance per side (0.2 may bind on a thin strip; one team ended at 0.5), with a 0.3 to 0.4 mm bump on a short cantilever dropping into a dimple at each end of travel, and an end stop added after assembly (a screw is the obvious MW-02 choice). Tune the bump height on a coupon.

---

## 7. Nut pockets and screw joints

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| Prusa forum: screw holes and nut pockets | https://forum.prusa3d.com/forum/english-forum-general-discussion-announcements-and-releases/designers-and-engineers-here-are-the-precise-dimensions-of-screw-holes-and-nut-pockets | forum post | opened | Measured from Prusa parts: M3 clearance 3.286 mm; M3 self-tapping hole 2.791 mm; square nut pocket 5.600 x 2.150 mm; hex nut pocket 5.456 mm across flats (a press fit) and 2.4 mm deep. |
| OpenFlexure merge request 371 | https://gitlab.com/openflexure/openflexure-microscope/-/merge_requests/371 | not stated on the page | opened | ISO 4032 M3 nut 5.32 to 5.5 mm across flats, 6.01 mm minimum across corners. Standard trap 5.7 mm (0.2 clearance, still 0.31 interference against rotation); tight trap 5.6 mm. |
| Bambu forum: designing screw holes | https://forum.bambulab.com/t/how-to-design-screw-holes-for-3d-printing/217352 | forum post | opened | For X1/P1/A1: machine screw cutting its own thread in PETG Basic, M3 2.72 mm vertical and 2.90 horizontal, M4 3.55 and 3.75; PETG HF M3 2.60 and 2.90, M4 3.40 and 3.75. Chamfer the top of vertical holes 20 to 30 degrees. No M5 data. |
| Roland Smith: M3 screws and captive nuts in FDM | https://rsmith.home.xs4all.nl/3d-printing/m3-hexagon-socket-head-cap-screws-and-captive-nuts-in-3d-fdm-prints.html | CC BY-NC-ND 4.0 | opened | PETG on a Prusa MK4: slightly oversized pockets work, and the nut is best pulled into its pocket by the screw, where it then stays. |
| BOSL2 screws.scad | https://github.com/BelfrySCAD/BOSL2/wiki/screws.scad | BSD-2-Clause (unverified on the page) | opened | Self-tap hole = nominal diameter minus 0.72 x pitch for pitches under 1 mm (M3: 2.64 mm; M5 at 0.8 pitch: 4.42 mm, derived), tested in PLA. Teardrop or octagonal holes for horizontal bores. Side-entry nut trap module. |
| Hackaday: self-tappers instead of inserts | https://hackaday.com/2025/09/02/no-need-for-inserts-if-youre-prepared-to-use-self-tappers | article | opened | Experience report, no measurements: works, but strips if overtightened or cycled often; commenters prefer inserts or nuts for joints opened repeatedly. |
| Hackaday: comparing ways to add threads (Sanladerer video) | https://hackaday.com/2025/01/11/comparing-ways-to-add-threads-to-your-3d-prints | article | opened | Options listed include slotted nuts and embedded nuts; no numbers in the article. |
| Hackaday insert test summaries | https://hackaday.com/tag/threaded-inserts | article index | search excerpt | One test: M3 screwed directly into undersized printed holes beat the cheapest inserts on pull-out. Another: tapped holes 163 kg versus inserts 205 kg in PLA. |
| ISO 273 clearance holes; ISO 4032 and DIN 985 nut sizes | none opened | standard | standard | Clearance medium/close: M3 3.4/3.2, M4 4.5/4.3, M5 5.5/5.3 mm. Nuts across flats and thickness: M3 5.5 x 2.4, M4 7 x 3.2, M5 8 x 4.7; nyloc M3 about 4.0 thick, M5 about 5.0. Measure the actual nuts. |
| CNC Kitchen direct-thread tests | not found | - | not found | The guessed article URL returned 404 and no search surfaced the test, so no CNC Kitchen figures are quoted here. |

**Recommended simplest proven approach.** Use captive nuts for anything opened more than a few times and direct threading only for close-once joints. M3: clearance hole 3.4 mm (3.2 to 3.3 where location matters), hex pocket 5.7 mm across flats and 2.6 to 2.8 mm deep for a plain nut (4.2 mm for a nyloc), side-entry slot the same 5.7 mm wide, at least 1.2 mm of plastic around the pocket, and pull the nut home with the screw. M3 threading directly into PETG: 2.7 mm vertical, 2.9 mm horizontal, at least 6 mm engagement (derived from the 2x diameter habit, not sourced). M5: clearance 5.5 mm, hex pocket 8.2 mm across flats, 5.0 mm deep plain or 5.5 mm nyloc (derived by the same 0.2 mm rule; coupon first). Countersink 90 degrees to 6.3 mm for M3 and 10.4 mm for M5 heads (standard, from memory).

---

## 8. Display FFC through the hinge

| Reference | URL | Licence | Evidence | What is useful |
|---|---|---|---|---|
| Talmir / Pro-Power FFC datasheet | https://www.talmir.co.il/gallery/1565020316.pdf | datasheet | opened (PDF text extracted) | 1.00 mm pitch FFC, 0.05 mm conductor, flexed at a 5 mm bend radius: minimum 30,000 cycles before a conductor breaks. |
| JLCPCB FPC vs FFC | https://jlcpcb.com/blog/fpc-vs-ffc | vendor blog | opened | Citing IPC-2223: static bend 6 x thickness, dynamic bend 100 x thickness or more. Finished FFC 0.2 to 0.3 mm thick at the stiffened ends. |
| Hackaday: Friendly Flexible Circuits, the cables | https://hackaday.com/2024/02/07/friendly-flexible-circuits-the-cables | article | opened | Unstiffened FFC about 0.1 mm thick, stiffened about 0.3 mm. A constantly moving FFC breaks eventually but lasts a long time (scanners). Sharp bend-and-straighten in one spot breaks conductors; fold once and never refold. Strain-relieve at the connector with silicone or hot glue. FFC connectors suit infrequent mating. |
| Teledyne FLIR bend radius note | https://flir.com/support-center/iis/machine-vision/knowledge-base/what-is-the-bend-radius-of-my-flex-cable | vendor note | search excerpt (404 on open) | Bend radius 10 x cable thickness. |
| TI DLP evaluation module guide | https://www.ti.com.cn/document-viewer/cn/lit/html/DLPU077A/dlplcrdc4422evm-dlpdlcr470tevm-and-dlpdlcr660tevm-evm-flex-cable-dlpu0281035 | vendor guide | search excerpt | Warns against repeated bending below 25.4 mm radius and any single bend below 6.35 mm, for a different flex cable. |
| Framework community cable threads | https://community.frame.work/t/display-cable-situation/28004.md | forum | search excerpt | Real laptop failures come from the cable rubbing on the hinge and from being pinched by wrong routing, not from the bend itself. |
| terminal-deck issue 2 | https://github.com/eduard-sukharev/terminal-deck/issues/2 | not stated | opened | Printed cyberdeck that routes the cable through a tunnel in the stationary base knuckle. |
| Thick Brick cyberdeck | https://github.com/jaybeeunix/thick-brick-cyberdeck | CC BY-NC-SA 4.0 | opened | Routes a round USB-C cable through a slot below the hinge barrel and a U-notch in a removable cover, so the cover comes off without unplugging. Not an FFC. |

No printed-cyberdeck build was found that reports an FFC failing at the hinge, and none that documents its service loop dimensions either: absence of evidence, not proof.

**Recommended simplest proven approach.** A free service loop behind the hinge, not a cable threaded through the barrel. Keep the moving bend at 10 mm radius where space allows (100 x a 0.1 mm cable) and never below 5 mm, the radius at which the datasheet shows 30,000 cycles, which is about 8 years at 10 openings a day (derived). No crease or fold in the moving section, a smooth radiused channel with no edge for the cable to rub on, the stiffened ends anchored so the connectors see no motion, and a removable cover so the cable can be replaced. Buy the cable 20 to 30 mm longer than the straight path.

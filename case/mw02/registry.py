#!/usr/bin/env python3
"""MagWrite MW-02: the single dimension registry.

Every geometry-driving number is one row: (name, value, class, source / note).
The geometry modules read nothing else. Rows live here and in reg_eng.py (added by the engineering
completion work package); both are merged into REG.

class (the seven of work package WP-MW02-001, section 6.1)
  MFR   Manufacturer verified: printed by the maker (the note says where). Not re-measured.
  MEAS  Owner measured on the actual hardware.
  DRV   CAD derived: computed by the geometry code from other rows. Listed in DERIVED, not here.
  ASM   Engineering assumption: a design decision, a stock size, or a third-party statement.
        The note says which.
  EST   Preliminary estimate: nobody has measured it. See EST_INFO for range and consequence.
  TOL   Manufacturing tolerance or clearance chosen for FDM parts.
  TST   Test-derived value from a coupon or bench test.            <- none yet
"""

REG = [
    # ---------------------------------------------------------------- keyboard
    ("kb_w", 260.0, "MEAS", "Epomaker TH40 width: owner, approximate (not caliper-exact), 2026-12-01. The maker's published 258 was too small"),
    ("kb_d", 101.0, "MEAS", "TH40 depth: owner, approximate, 2026-12-01: 100 to 101, the loose side taken (published: 97). The extra depth is added at the FRONT of the case (generate.YF)"),
    ("kb_h", 41.0, "MEAS", "TH40, desk to the top of the tallest keycap: owner, approximate, 2026-12-01 (published: 35)"),
    ("kb_case_h", 31.0, "MEAS", "TH40, desk to the top of the case edge, the same on both sides: owner, approximate, 2026-12-01 (was an estimate of 20). Sets the turn buttons' height; the front edge was not measured separately"),
    ("kb_mass", 500.0, "MFR", "'Approx. 0.5 kg' (g)"),
    ("kb_clr", 1.0, "TOL", "keyboard to pocket wall, per side (brief: provisional pocket 260 x 99)"),
    ("close_gap", 2.0, "TOL", "keycap tops to the lid's inner face when closed"),
    # ---------------------------------------------------------------- Pi 2B
    ("pi_l", 85.0, "MFR", "Raspberry Pi B+ drawing RPI-BPLUS-V1_2. Pi 2B sharing this layout is a 3P claim (raspberry-projects.com); no official 2B drawing exists"),
    ("pi_w", 56.0, "MFR", "same"),
    ("pi_hole_dx", 58.0, "MFR", "same"),
    ("pi_hole_dy", 49.0, "MFR", "same"),
    ("pi_hole_inset", 3.5, "MFR", "same"),
    ("pi_usb_h", 16.0, "MFR", "same, USB Z-height"),
    ("pi_eth_h", 13.5, "MFR", "same"),
    ("pi_hdmi_h", 6.5, "MFR", "same"),
    ("pi_jack_h", 6.0, "MFR", "same"),
    ("pi_gpio_h", 8.5, "MFR", "same"),
    ("pi_musb_x", 10.6, "MFR", "micro-USB centre from the SD-end edge"),
    ("pi_hdmi_x", 32.0, "MFR", "HDMI centre from the SD-end edge"),
    ("pi_jack_x", 53.5, "MFR", "A/V jack centre from the SD-end edge"),
    ("pi_eth_y", 10.25, "MFR", "Ethernet centre from the power-edge"),
    ("pi_usb1_y", 29.0, "MFR", "USB stack centre from the power-edge"),
    ("pi_usb2_y", 47.0, "MFR", "USB stack centre from the power-edge"),
    ("pi_dsi_y", 28.0, "MFR", "DSI connector centre from the power-edge, on the SD-end edge"),
    ("pi_pcb_t", 1.4, "EST", "Pi PCB thickness"),
    ("pi_usb_over", 2.0, "ASM", "third-party source: USB/Ethernet overhang: 'The B+ has a USB port overhang of 2mm (and ethernet is the same)', a Raspberry Pi engineer on forums.raspberrypi.com t=81736"),
    ("pi_jack_over", 2.5, "MFR", "A/V jack overhang past the board edge. Raspberry Pi B+ mechanical DXF (official), read 2026-12-01; docs/research/HARDWARE_RESOLVED_RAW.md"),
    ("pi_hdmi_over", 1.5, "MFR", "HDMI overhang. Raspberry Pi B+ mechanical DXF (official), read 2026-12-01; docs/research/HARDWARE_RESOLVED_RAW.md"),
    ("pi_sd_over", 2.33, "MFR", "seated microSD end past the board edge (drawn card outline). Raspberry Pi B+ mechanical DXF (official), read 2026-12-01; docs/research/HARDWARE_RESOLVED_RAW.md"),
    ("pi_sd_y", 28.0, "MFR", "microSD centreline from the power-edge. Raspberry Pi B+ mechanical DXF (official), read 2026-12-01; docs/research/HARDWARE_RESOLVED_RAW.md"),
    ("pi_mass", 45.0, "ASM", "third-party source: 45 g / 42 g both quoted by resellers (g)"),
    ("pi_standoff", 5.0, "ASM", "design decision: floor to PCB underside; microSD is on the underside"),
    # ---------------------------------------------------------------- LCD
    ("lens_w", 120.7, "MFR", "Waveshare 5inch DSI LCD 2D drawing '120.70 LENS OD'. Owner and PartPicker HW-266 confirm the panel is Rev2.2; the drawing itself names no revision"),
    ("lens_h", 77.2, "MFR", "same '77.20 LENS OD'"),
    ("va_w", 109.0, "MFR", "same '109.00 VA'"),
    ("va_h", 65.8, "MFR", "same '65.80 VA'"),
    ("va_off_top", 3.1, "MFR", "same, glass top edge to VA. Which edge is 'top' on the real panel: VERIFY"),
    ("lcd_pcb_w", 121.0, "MFR", "same '121.00 PCB OD'"),
    ("lcd_pcb_h", 76.0, "MFR", "same '76.00 PCB OD'"),
    ("lcd_stack", 9.0, "MFR", "same side view '9.00', READ AS glass front to PCB rear. VERIFY"),
    ("lcd_tp", 5.4, "MFR", "same 'TP+LCD:5.40'"),
    ("lcd_rear_clr", 5.68, "MFR", "tallest part behind the LCD PCB: the DSI connector, 1.68 proud of the 4.00 pillars (Waveshare STEP model)"),
    ("lcd_mass", 150.0, "EST", "panel alone (g); Waveshare print only the 208 g package weight"),
    # ---------------------------------------------------------------- audio players
    ("r4_l", 129.6, "MFR", "HiBy R4 '129.6*68.3*18.5 mm' (store.hiby.com)"),
    ("r4_w", 68.3, "MFR", "same"),
    ("r4_t", 18.5, "MFR", "same"),
    ("r4_mass", 231.0, "MFR", "'231g'"),
    ("echo_l", 80.0, "MFR", "Snowsky Echo Mini '80*54.5*14.5mm' (fiio.com)"),
    ("echo_w", 54.5, "MFR", "same"),
    ("echo_t", 14.5, "MFR", "same"),
    ("echo_mass", 55.0, "MFR", "'55g'"),
    ("player_clr", 1.0, "TOL", "player to insert pocket, per side (soft pads take it up)"),
    ("bay_w", 86.0, "ASM", "design decision: common audio bay width: the Echo Mini is 80 long and must lie landscape"),
    ("bay_h", 135.0, "ASM", "design decision: common audio bay height (brief: 133 provisional for the R4)"),
    ("bay_d", 21.0, "ASM", "design decision: common audio bay depth (brief: 22)"),
    # ---------------------------------------------------------------- power bank
    ("bank_l", 122.0, "EST", "NO BANK SELECTED (owner: to be decided). Placeholder: Nitecore NB10000 class, 121.9 x 59 x 10.6, 150 g"),
    ("bank_w", 59.0, "EST", "same"),
    ("bank_t", 10.6, "EST", "same"),
    ("bank_mass", 150.0, "EST", "same (g)"),
    # ---------------------------------------------------------------- hinge
    ("hinge_pin_d", 5.0, "ASM", "design decision: M5 screw: the axle and clamp of the printed friction hinge (owner: hinge to be 3D printed if possible)"),
    ("hinge_mu", 0.25, "EST", "PETG on PETG friction coefficient, dry; needs a coupon test"),
    ("hinge_r", 8.0, "ASM", "design decision: printed barrel radius round the hinge axis"),
    ("open_angle", 115.0, "ASM", "design decision: brief: 110 to 120 deg"),
    # ---------------------------------------------------------------- envelope / structure
    ("W", 296.0, "ASM", "design decision: overall width (brief target 285-300)"),
    ("wall", 3.0, "ASM", "design decision: nominal wall (brief 2.5-3)"),
    ("floor", 3.0, "ASM", "design decision: base floor"),
    ("lip_h", 16.0, "ASM", "design decision: front lip height in front of the keyboard"),
    ("ramp_y", 43.0, "ASM", "design decision: where the sloped parting line reaches full height"),
    ("deck_z", 36.0, "ASM", "design decision: top of the rear deck over the Pi and bank (10 below the parting plane, so the knob and plugs clear)"),
    ("deck_t", 2.5, "ASM", "design decision: rear deck thickness"),
    ("lid_t_lcd", 29.0, "ASM", "design decision: lid thickness behind the LCD: set equal to the audio side so the lid is one slab (the LCD itself needs only 20)"),
    ("lid_t_audio", 29.0, "ASM", "design decision: lid thickness at the audio bay: 3.5 door zone + 22 bay + 3.5 back"),
    ("garage_side", 7.6, "ASM", "design decision: recess between the DATA/NETWORK panel and its shutter: a nano receiver stays in with the shutter shut"),
    ("garage_rear", 13.1, "ASM", "design decision: recess between the POWER/AUX panel and its shutter: a right-angle micro-USB plug stays in with the shutter shut"),
    ("shutter_t", 2.0, "ASM", "design decision: sliding shutter thickness"),
    ("track_lip", 2.0, "ASM", "design decision: outer lip that keeps the shutter captive"),
    ("knob_d", 23.0, "EST", "jog dial diameter (no encoder selected)"),
    ("knob_h", 6.0, "EST", "jog dial thickness; it sits flush in the strip, 0.6 proud like the buttons"),
    ("chamf", 5.0, "ASM", "design decision: corner chamfer"),
    ("foot_h", 7.4, "ASM", "design decision: four fixed feet under the base (the floor vents need the air gap). 7.4 makes the keel under the seam 7.0 thick, so an M3 x 10 from the floor threads straight into it"),
    ("rail_travel", 55.0, "ASM", "design decision: slide-out rear bar: how far it pulls back from stowed"),
    ("door_open", 95.0, "ASM", "design decision: audio door stop angle"),
    ("eps", 1.0, "ASM", "design decision: overcut"),
    # ---------------------------------------------------------------- masses for the stability estimate
    ("rho_print", 0.70, "EST", "effective density of printed parts, g/cm3 (PETG 1.27 x ~55% solid fraction)"),
]

from reg_eng import REG_ENG, EST_INFO  # noqa: E402

REG = REG + REG_ENG
_names = [r[0] for r in REG]
assert len(_names) == len(set(_names)), "duplicate registry name: %s" % sorted(n for n in set(_names) if _names.count(n) > 1)
V = {n: v for n, v, s, c in REG}
STATUS = {n: s for n, v, s, c in REG}
CLASS_NAME = {"MFR": "Manufacturer verified", "MEAS": "Owner measured", "DRV": "CAD derived",
              "ASM": "Engineering assumption", "EST": "Preliminary estimate", "TOL": "Manufacturing tolerance",
              "TST": "Test-derived value"}
assert all(s in CLASS_NAME for s in STATUS.values())
assert sorted(EST_INFO) == sorted(n for n, s in STATUS.items() if s == "EST"), "EST_INFO must cover exactly the EST rows"


def markdown():
    out = ["| Parameter | Value | Class | Source / note |", "|---|---|---|---|"]
    for n, v, s, c in REG:
        out.append(f"| `{n}` | {v:g} | {CLASS_NAME[s]} | {c} |")
    return "\n".join(out)


def estimates_markdown():
    cols = ["Parameter", "Now", "Source", "Plausible variation", "Geometry affected", "Failure if wrong",
            "Permitted range", "Measurement or test", "Blocks manufacturing"]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    note = {n: c for n, v, s, c in REG}
    for n in sorted(EST_INFO):
        e = EST_INFO[n]
        out.append(f"| `{n}` | {V[n]:g} | {note[n]} | {e['var']} | {e['affects']} | {e['fail']} | {e['range']} | "
                   f"{e['test']} | {e['blocks']} |")
    return "\n".join(out)


def counts():
    return {CLASS_NAME[k]: sum(1 for s in STATUS.values() if s == k) for k in CLASS_NAME}


if __name__ == "__main__":
    print(markdown())

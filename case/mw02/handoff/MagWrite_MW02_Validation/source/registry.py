#!/usr/bin/env python3
"""MagWrite MW-02: the single dimension registry.

Every number the MW-02 model uses is one row here: (name, value, status, source/note).
generate.py reads nothing else. Change a value here and run build.py.

status
  MFR   printed by the manufacturer (source says where)
  3P    third-party statement (reviewer, community drawing); not manufacturer
  MEAS  measured on the owner's hardware          <- none yet
  EST   PLACEHOLDER estimate, nobody has measured it; blocks print release
  CLR   clearance chosen by design
  DES   design choice
Derived values are computed in generate.py from these and are not listed.
"""

REG = [
    # ---------------------------------------------------------------- keyboard
    ("kb_w", 258.0, "MFR", "Epomaker TH40 '258 x 97 x 35 mm' (epomaker.com); owner confirmed these three figures 2026-11-30"),
    ("kb_d", 97.0, "MFR", "same"),
    ("kb_h", 35.0, "MFR", "same; owner confirmed. Taken as desk to keycap tops with the flip-out feet folded"),
    ("kb_case_h", 20.0, "EST", "TH40 case height without keycaps (decides lip height and finger recesses)"),
    ("kb_mass", 500.0, "MFR", "'Approx. 0.5 kg' (g)"),
    ("kb_clr", 1.0, "CLR", "keyboard to pocket wall, per side (brief: provisional pocket 260 x 99)"),
    ("close_gap", 2.0, "CLR", "keycap tops to the lid's inner face when closed"),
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
    ("pi_usb_over", 2.0, "3P", "USB/Ethernet overhang: 'The B+ has a USB port overhang of 2mm (and ethernet is the same)', a Raspberry Pi engineer on forums.raspberrypi.com t=81736"),
    ("pi_jack_over", 2.5, "EST", "A/V jack overhang past the board edge"),
    ("pi_hdmi_over", 1.2, "EST", "HDMI overhang"),
    ("pi_sd_over", 2.3, "EST", "seated microSD end past the board edge"),
    ("pi_sd_y", 28.0, "EST", "microSD centreline from the power-edge"),
    ("pi_mass", 45.0, "3P", "45 g / 42 g both quoted by resellers (g)"),
    ("pi_standoff", 5.0, "DES", "floor to PCB underside; microSD is on the underside"),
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
    ("lcd_rear_clr", 5.0, "EST", "behind the LCD PCB for components and the FFC connector (no Pi behind it in MW-02)"),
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
    ("player_clr", 1.0, "CLR", "player to insert pocket, per side (soft pads take it up)"),
    ("bay_w", 86.0, "DES", "common audio bay width: the Echo Mini is 80 long and must lie landscape"),
    ("bay_h", 135.0, "DES", "common audio bay height (brief: 133 provisional for the R4)"),
    ("bay_d", 22.0, "DES", "common audio bay depth (brief: 22)"),
    # ---------------------------------------------------------------- power bank
    ("bank_l", 140.0, "EST", "NO BANK SELECTED (owner: to be decided). Placeholder slim 10 Ah bank"),
    ("bank_w", 65.0, "EST", "same"),
    ("bank_t", 16.0, "EST", "same"),
    ("bank_mass", 220.0, "EST", "same (g)"),
    # ---------------------------------------------------------------- hinge
    ("hinge_pin_d", 5.0, "DES", "M5 screw: the axle and clamp of the printed friction hinge (owner: hinge to be 3D printed if possible)"),
    ("hinge_mu", 0.25, "EST", "PETG on PETG friction coefficient, dry; needs a coupon test"),
    ("hinge_r", 8.0, "DES", "printed barrel radius round the hinge axis"),
    ("open_angle", 115.0, "DES", "brief: 110 to 120 deg"),
    # ---------------------------------------------------------------- envelope / structure
    ("W", 296.0, "DES", "overall width (brief target 285-300)"),
    ("wall", 3.0, "DES", "nominal wall (brief 2.5-3)"),
    ("floor", 3.0, "DES", "base floor"),
    ("lip_h", 16.0, "DES", "front lip height in front of the keyboard"),
    ("ramp_y", 43.0, "DES", "where the sloped parting line reaches full height"),
    ("deck_z", 30.0, "DES", "top of the rear deck over the Pi and bank (10 below the parting plane, so the knob and plugs clear)"),
    ("deck_t", 2.5, "DES", "rear deck thickness"),
    ("lid_t_lcd", 29.0, "DES", "lid thickness behind the LCD: set equal to the audio side so the lid is one slab (the LCD itself needs only 20)"),
    ("lid_t_audio", 29.0, "DES", "lid thickness at the audio bay: 3.5 door zone + 22 bay + 3.5 back"),
    ("garage_side", 8.4, "DES", "recess between the DATA/NETWORK panel and its shutter: a nano receiver stays in with the shutter shut"),
    ("garage_rear", 13.9, "DES", "recess between the POWER/AUX panel and its shutter: a right-angle micro-USB plug stays in with the shutter shut"),
    ("shutter_t", 2.0, "DES", "sliding shutter thickness"),
    ("track_lip", 1.2, "DES", "outer lip that keeps the shutter captive"),
    ("knob_d", 23.0, "EST", "jog dial diameter (no encoder selected)"),
    ("knob_h", 6.0, "EST", "jog dial thickness; it sits flush in the strip, 0.6 proud like the buttons"),
    ("chamf", 5.0, "DES", "corner chamfer"),
    ("foot_h", 4.0, "DES", "feet under the base (the floor vents need the air gap); the rear rail's slides live in this gap"),
    ("rail_travel", 55.0, "DES", "slide-out rear bar: how far it pulls back from stowed"),
    ("door_open", 95.0, "DES", "audio door stop angle"),
    ("eps", 1.0, "DES", "overcut"),
    # ---------------------------------------------------------------- masses for the stability estimate
    ("rho_print", 0.70, "EST", "effective density of printed parts, g/cm3 (PETG 1.27 x ~55% solid fraction)"),
]

V = {n: v for n, v, s, c in REG}
STATUS = {n: s for n, v, s, c in REG}


def markdown():
    names = {"MFR": "manufacturer", "3P": "third party", "MEAS": "measured", "EST": "ESTIMATE (placeholder)",
             "CLR": "clearance", "DES": "design choice"}
    out = ["| Parameter | Value | Status | Source / note |", "|---|---|---|---|"]
    for n, v, s, c in REG:
        out.append(f"| `{n}` | {v:g} | {names[s]} | {c} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(markdown())

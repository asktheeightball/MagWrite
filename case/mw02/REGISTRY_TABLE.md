| Parameter | Value | Status | Source / note |
|---|---|---|---|
| `kb_w` | 258 | manufacturer | Epomaker TH40 '258 x 97 x 35 mm' (epomaker.com); owner confirmed these three figures 2026-11-30 |
| `kb_d` | 97 | manufacturer | same |
| `kb_h` | 35 | manufacturer | same; owner confirmed. Taken as desk to keycap tops with the flip-out feet folded |
| `kb_case_h` | 20 | ESTIMATE (placeholder) | TH40 case height without keycaps (decides lip height and finger recesses) |
| `kb_mass` | 500 | manufacturer | 'Approx. 0.5 kg' (g) |
| `kb_clr` | 1 | clearance | keyboard to pocket wall, per side (brief: provisional pocket 260 x 99) |
| `close_gap` | 2 | clearance | keycap tops to the lid's inner face when closed |
| `pi_l` | 85 | manufacturer | Raspberry Pi B+ drawing RPI-BPLUS-V1_2. Pi 2B sharing this layout is a 3P claim (raspberry-projects.com); no official 2B drawing exists |
| `pi_w` | 56 | manufacturer | same |
| `pi_hole_dx` | 58 | manufacturer | same |
| `pi_hole_dy` | 49 | manufacturer | same |
| `pi_hole_inset` | 3.5 | manufacturer | same |
| `pi_usb_h` | 16 | manufacturer | same, USB Z-height |
| `pi_eth_h` | 13.5 | manufacturer | same |
| `pi_hdmi_h` | 6.5 | manufacturer | same |
| `pi_jack_h` | 6 | manufacturer | same |
| `pi_gpio_h` | 8.5 | manufacturer | same |
| `pi_musb_x` | 10.6 | manufacturer | micro-USB centre from the SD-end edge |
| `pi_hdmi_x` | 32 | manufacturer | HDMI centre from the SD-end edge |
| `pi_jack_x` | 53.5 | manufacturer | A/V jack centre from the SD-end edge |
| `pi_eth_y` | 10.25 | manufacturer | Ethernet centre from the power-edge |
| `pi_usb1_y` | 29 | manufacturer | USB stack centre from the power-edge |
| `pi_usb2_y` | 47 | manufacturer | USB stack centre from the power-edge |
| `pi_dsi_y` | 28 | manufacturer | DSI connector centre from the power-edge, on the SD-end edge |
| `pi_pcb_t` | 1.4 | ESTIMATE (placeholder) | Pi PCB thickness |
| `pi_usb_over` | 2 | third party | USB/Ethernet overhang: 'The B+ has a USB port overhang of 2mm (and ethernet is the same)', a Raspberry Pi engineer on forums.raspberrypi.com t=81736 |
| `pi_jack_over` | 2.5 | ESTIMATE (placeholder) | A/V jack overhang past the board edge |
| `pi_hdmi_over` | 1.2 | ESTIMATE (placeholder) | HDMI overhang |
| `pi_sd_over` | 2.3 | ESTIMATE (placeholder) | seated microSD end past the board edge |
| `pi_sd_y` | 28 | ESTIMATE (placeholder) | microSD centreline from the power-edge |
| `pi_mass` | 45 | third party | 45 g / 42 g both quoted by resellers (g) |
| `pi_standoff` | 5 | design choice | floor to PCB underside; microSD is on the underside |
| `lens_w` | 120.7 | manufacturer | Waveshare 5inch DSI LCD 2D drawing '120.70 LENS OD'. Owner and PartPicker HW-266 confirm the panel is Rev2.2; the drawing itself names no revision |
| `lens_h` | 77.2 | manufacturer | same '77.20 LENS OD' |
| `va_w` | 109 | manufacturer | same '109.00 VA' |
| `va_h` | 65.8 | manufacturer | same '65.80 VA' |
| `va_off_top` | 3.1 | manufacturer | same, glass top edge to VA. Which edge is 'top' on the real panel: VERIFY |
| `lcd_pcb_w` | 121 | manufacturer | same '121.00 PCB OD' |
| `lcd_pcb_h` | 76 | manufacturer | same '76.00 PCB OD' |
| `lcd_stack` | 9 | manufacturer | same side view '9.00', READ AS glass front to PCB rear. VERIFY |
| `lcd_tp` | 5.4 | manufacturer | same 'TP+LCD:5.40' |
| `lcd_rear_clr` | 5 | ESTIMATE (placeholder) | behind the LCD PCB for components and the FFC connector (no Pi behind it in MW-02) |
| `lcd_mass` | 150 | ESTIMATE (placeholder) | panel alone (g); Waveshare print only the 208 g package weight |
| `r4_l` | 129.6 | manufacturer | HiBy R4 '129.6*68.3*18.5 mm' (store.hiby.com) |
| `r4_w` | 68.3 | manufacturer | same |
| `r4_t` | 18.5 | manufacturer | same |
| `r4_mass` | 231 | manufacturer | '231g' |
| `echo_l` | 80 | manufacturer | Snowsky Echo Mini '80*54.5*14.5mm' (fiio.com) |
| `echo_w` | 54.5 | manufacturer | same |
| `echo_t` | 14.5 | manufacturer | same |
| `echo_mass` | 55 | manufacturer | '55g' |
| `player_clr` | 1 | clearance | player to insert pocket, per side (soft pads take it up) |
| `bay_w` | 86 | design choice | common audio bay width: the Echo Mini is 80 long and must lie landscape |
| `bay_h` | 135 | design choice | common audio bay height (brief: 133 provisional for the R4) |
| `bay_d` | 22 | design choice | common audio bay depth (brief: 22) |
| `bank_l` | 140 | ESTIMATE (placeholder) | NO BANK SELECTED (owner: to be decided). Placeholder slim 10 Ah bank |
| `bank_w` | 65 | ESTIMATE (placeholder) | same |
| `bank_t` | 16 | ESTIMATE (placeholder) | same |
| `bank_mass` | 220 | ESTIMATE (placeholder) | same (g) |
| `hinge_pin_d` | 5 | design choice | M5 screw: the axle and clamp of the printed friction hinge (owner: hinge to be 3D printed if possible) |
| `hinge_mu` | 0.25 | ESTIMATE (placeholder) | PETG on PETG friction coefficient, dry; needs a coupon test |
| `hinge_r` | 8 | design choice | printed barrel radius round the hinge axis |
| `open_angle` | 115 | design choice | brief: 110 to 120 deg |
| `W` | 296 | design choice | overall width (brief target 285-300) |
| `wall` | 3 | design choice | nominal wall (brief 2.5-3) |
| `floor` | 3 | design choice | base floor |
| `lip_h` | 16 | design choice | front lip height in front of the keyboard |
| `ramp_y` | 43 | design choice | where the sloped parting line reaches full height |
| `deck_z` | 30 | design choice | top of the rear deck over the Pi and bank (10 below the parting plane, so the knob and plugs clear) |
| `deck_t` | 2.5 | design choice | rear deck thickness |
| `lid_t_lcd` | 29 | design choice | lid thickness behind the LCD: set equal to the audio side so the lid is one slab (the LCD itself needs only 20) |
| `lid_t_audio` | 29 | design choice | lid thickness at the audio bay: 3.5 door zone + 22 bay + 3.5 back |
| `garage_side` | 8.4 | design choice | recess between the DATA/NETWORK panel and its shutter: a nano receiver stays in with the shutter shut |
| `garage_rear` | 13.9 | design choice | recess between the POWER/AUX panel and its shutter: a right-angle micro-USB plug stays in with the shutter shut |
| `shutter_t` | 2 | design choice | sliding shutter thickness |
| `track_lip` | 1.2 | design choice | outer lip that keeps the shutter captive |
| `knob_d` | 23 | ESTIMATE (placeholder) | jog dial diameter (no encoder selected) |
| `knob_h` | 6 | ESTIMATE (placeholder) | jog dial thickness; it sits flush in the strip, 0.6 proud like the buttons |
| `chamf` | 5 | design choice | corner chamfer |
| `foot_h` | 4 | design choice | feet under the base (the floor vents need the air gap); the rear rail's slides live in this gap |
| `rail_travel` | 55 | design choice | slide-out rear bar: how far it pulls back from stowed |
| `door_open` | 95 | design choice | audio door stop angle |
| `eps` | 1 | design choice | overcut |
| `rho_print` | 0.7 | ESTIMATE (placeholder) | effective density of printed parts, g/cm3 (PETG 1.27 x ~55% solid fraction) |

# Cables through the hinge

Generated from `eng_cable.py` and `eng_cable_geom.py`. All lengths in mm, along the designed route.

| | Display cable | Auxiliary cable |
|---|---|---|
| Cable to buy (15-way, 1.0 mm pitch FFC) | 300 | 320 |
| Route, socket to socket | 287 | 269 |
| Base side, socket or header to base_rail's front face | 64.1 | 124.1 |
| Lid side, clamp to socket or switch tray | 161.1 | 82.6 |
| MARK: from the stiffener edge at the base end | 126 | 186 |

The mark goes level with the mouth of the clamp seat, where the seat opens into the display cavity (assembly step 20).
It sets the free length across the hinge: 27.75 mm between the hinge axis and the lid clamp.

| Quantity | Value |
|---|---|
| Guide exit direction (from rear toward up) | 116.5 deg |
| Lid clamp direction, lid shut | 174 deg |
| Axis to lid clamp | 26 |
| Static bend radius inside the guide | 6 |
| Guide slot width, for two cables of 0.3 | 2.4 |
| Smallest radius of the flexing span over the whole travel (elastica model) | 7.16 |
| Design limit for that radius | 5 |
| Room the flexing span needs in the lid's frame (height) | -3.25 to 5.74 about the axis |

The radius is a computed value. It is confirmed only by coupon B and by cycling the real hinge.

# MagWrite identity assets for Claude

Download and unzip [MagWrite-Final-Identity.zip](MagWrite-Final-Identity.zip). Start with `02-transparent` for animation and use the matching `03-boot-800x480` PNG as the final framing and contrast reference. Preserve the original silhouette, stripe spacing, lettering and proportions. Keep “Personal Writing Computer” and “MW-02” wherever they appear in the supplied artwork. For the three framed product badges, animate the complete badge or use masks over its artwork instead of rebuilding its lettering or frame.

| IDs | Artwork |
| --- | --- |
| 01–03 | Corporate, magnetic stripe, hybrid stripe/backslash |
| 04–06 | Primary product badge, heritage badge, startup badge |
| 07–09 | Solid, striped and outline monograms |
| 10–13 | Triple slash, horizontal stripes, rounded corner lines and segmented indicator |

- `01-original` contains native-resolution crops from the approved 1448 × 1086 raster board. They retain paper texture, registration marks and occasional slivers of the monogram panel dividers for source comparison.
- `02-transparent` contains cleaned 4× RGBA PNGs. Paper outside the artwork and monogram divider fragments were masked out. The six registration symbols were removed. For the framed product badges, the symbol area was patched with nearby charcoal pixels.
- `03-boot-800x480` contains centered RGB PNGs on pure black. Freestanding dark ink was switched to ivory for contrast. Filled badge artwork retains the source colors, so some dark perimeter strokes blend into black.
- `04-animation-layers` contains aligned monogram, wordmark and tagline layers for lockups 01–03. Stack each set at the same origin and scale. The corporate monogram layer includes its frame and slashes. Use the complete composites for badges 04–06, whose lettering sits inside the shared frame.
- `palette.csv` transcribes the board’s printed color values. The PNGs retain the board’s tonal variation, including mild raster texture inside the badges.
- `source-board.png` is the exact input. The preview sheets show the individual exports on light and black backgrounds.

The 4× files are resampled from the board. The smallest marks and fine badge edges retain the original raster softness and irregularities. The heritage badge’s thin outer edge is especially sensitive to the black background. No vector traces are included because tracing would change fine lettering and stripe edges.

# Boot art

The clips here are generated, not drawn by hand, and are not kept in the
repository. They are built from the layered badges in `brand-package/`:

    python tools/make_brand_boot.py --mark 05-heritage     # or 06-startup
    python tools/make_bootart.py boot-art --exact

The first writes `intro.mkv`, `loop.mkv`, `outro.mkv` and `poster.png` into
this folder. The second turns the clips into `pi-card/magwrite/bootart.pack`,
which the Pi plays. `poster.png` is the still shown from about three seconds
after power-on; it is built into the Pi's early boot image (see
`pi-card/initramfs`), which has to be rebuilt when it changes.

The Pi currently boots with the heritage badge (`05-heritage`).

Earlier art, kept for reference:

- `boot-art-v1`, `boot-art-v2`, `boot-art-v3`: the amber wireframe clips, as
  supplied (first version, active loop, matched lettering).

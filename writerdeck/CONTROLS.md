# The control strip: what the shell expects

The lid carries a jog dial, three keys, a power key and an LED. This is the
contract between that hardware and the writing shell. The shell side is
written and tested; **nothing here has run with real hardware.**

## What each control does

| Control | On the page | In a menu or list |
| --- | --- | --- |
| Dial, turned | Rolls the text like a typewriter's platen. The cursor stays where it was. | Moves the selection. |
| Dial, pushed | Returns to the cursor. | Chooses. |
| Key 1 | Opens the page menu (the tools for what is open). | From that menu, back to the page; from HOME or a list, to that menu. |
| Key 2 | The outline in a book, the document list otherwise. | Pressed again, closes it. |
| Key 3 | The next ink colour, kept across restarts. | The same. |
| Key 4, orange | Held for two seconds: clean shutdown. Pressed when off: power on. | The same. |
| LED | Lit: every word is on the card. Dark: typing not yet written (a second or two). Flashing: a save failed. | |

Any key on the keyboard returns the page to the cursor, so typing never
happens out of sight. A yes-or-no question is answered on the keyboard; the
strip does nothing while one is showing.

## What the Pi must present

| Control | Pin | Arrives as |
| --- | --- | --- |
| Dial A / B | GPIO17 / GPIO27 | An input device with "rotary" in its name, reporting +1 or -1 a click |
| Dial push | GPIO22 | **F4** (key code 62) |
| Key 1 | GPIO5 | F1 (59) |
| Key 2 | GPIO6 | F2 (60) |
| Key 3 | GPIO13 | F3 (61) |
| Key 4 | GPIO3 | KEY_POWER, through `gpio-shutdown` |
| LED | a spare pin (GPIO26 suggested) | `/sys/class/leds/magwrite-save` |

Two changes from the strip as first drawn:

- **The dial's push is F4, not Enter.** On the page Enter starts a new
  paragraph, and the push has to mean "back to the cursor" there. The shell
  decides what F4 means from where it is.
- **The LED moves from the 3.3 V rail to a pin the Pi drives**, so that it
  can show the save state. One wire.

## The lines for `config.txt`

```
dtoverlay=rotary-encoder,pin_a=17,pin_b=27,relative_axis=1
dtoverlay=gpio-key,gpio=22,keycode=62,label="dial-push"
dtoverlay=gpio-key,gpio=5,keycode=59,label="key-1"
dtoverlay=gpio-key,gpio=6,keycode=60,label="key-2"
dtoverlay=gpio-key,gpio=13,keycode=61,label="key-3"
dtoverlay=gpio-shutdown,gpio_pin=3,debounce=2000
dtoverlay=gpio-led,gpio=26,label=magwrite-save
```

The parameter names were checked against the overlay README on the Pi
(`/boot/firmware/overlays/README`). **Do not add these lines until the parts
are wired:** an encoder overlay on unconnected pins can report clicks that
never happened, and the page would scroll by itself.

Notes for whoever wires it:

- `steps-per-period` may need setting for the EC11 (1, 2 or 4) so that one
  detent is one step. The shell moves two rows of text a step.
- If the dial runs backwards, swap `pin_a` and `pin_b`.
- `debounce=2000` on the power key is what makes it a two-second hold. Waking
  a halted Pi from GPIO3 is done by the firmware and is immediate.
- The shell runs as `writer`, who is in the `input` and `gpio` groups. It
  reads the dial directly; no helper program is needed. `apply.sh` makes the
  LED writable by that group at each boot.

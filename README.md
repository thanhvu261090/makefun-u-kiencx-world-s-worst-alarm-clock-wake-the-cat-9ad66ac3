[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/thanhvu261090/makefun-u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/thanhvu261090/makefun-u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

# World's Worst Alarm Clock: Wake the Cat

Entry for the make.fun bounty
[u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3).

One caption-free picture, drawn entirely in code: the world's most
useless alarm clock — drooping cracked bell, its other bell already
fallen off onto the rug, bent buckling legs, sweat flying — crashing
a pair of cymbals and wailing on the nightstand, while a huge orange
cat sleeps blissfully belly-up in bed beside it, hind paws in the
air, one front paw clamped firmly over its ear. Morning sun in the
window, and the cat could not care less.

## How it works

`main.py` is pure Python standard library (`os`, `zlib`, `struct`,
`math`) — no Pillow, nothing to install. It renders the scene
procedurally at 2048x2048 with scanline polygon/ellipse/capsule/arc
fills, box-downsamples to 1024x1024 for smooth edges, and hand-encodes
the PNG. There is no text anywhere in the picture.

## Run

```bash
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024x1024)
```

Without `MAKEFUN_OUTPUT_DIR`, output goes to `/output`. The generated
`entry.png` is well under 1 MiB (about 55 KB).

## Details worth spotting

- The clock's remaining bell is cracked and drooping; the other bell
  and a sprung spring lie defeated on the rug.
- Tick dots instead of numerals, heavy half-mast eyelids, and pupils
  pleading sideways at the cat.
- The cat's paw-over-ear, kicked-up hind paws with pink pads, tail
  draped off the bed, and a small heart of pure contentment.

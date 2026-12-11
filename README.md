# The Fridge at 3 a.m.

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/laithzz21/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/laithzz21/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

One image, one joke, readable in two seconds at thumbnail size: inside
the lit fridge at 3 a.m. (the wall clock says so), a big pink cake has
a triangular wedge missing — and that slice, cherry still on top, is
tiptoeing away on tiny legs with a crumb trail behind it, glancing
back guiltily. A milk carton stands guard pointing at the escapee,
while jars, an egg and a cheese wedge watch with sideways eyes.
No text, no collage panels.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR` if set,
otherwise the current directory. Pure Python standard library — the
scene is drawn into a pixel buffer and encoded as PNG by hand
(`zlib` + `struct`), so output is byte-for-byte deterministic.
The program verifies the PNG (signature, dimensions, chunk CRCs,
inflated scanlines) and reads it back from disk before exiting 0.

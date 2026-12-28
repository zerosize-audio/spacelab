#!/usr/bin/env python3
"""Put the path-traced pictures tools/render_panel.py writes into the assets the editor shows as
they are. Development tooling; needs Pillow.

    assemble_lit.py RENDERS_DIR ASSETS_DIR

The renders may be at the editor's size (percent 100) or a whole multiple of it (300), which is
brought down. RENDERS_DIR holds plate.png (PLATE=1 NOKNOBS=1: the plate without knobs, cables or lit lamps) and
for each knob size and cap 64 frames with coverage (PLATE=1 ALPHA=1 STRIP=size:cap, named
size_cap_1_NN.png) and 64 over the plate (PLATE=1 STRIP=size:cap, named size_cap_0_NN.png).
The big caps are one part whatever the knob is for, and a metal cap looks like the place on the
panel it was rendered at, so render the three big strips from one knob (STRIPAT=helix:SHAPE).
Writes plate.png, knob_*_a.png (the knobs alone, RGBA) and knob_*.png (over the plate, RGB), each
strip 8 frames a row and 64 a cap, caps one under another."""
import os, sys
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
def fit(im, size):
    """A render made at a whole multiple of the size the editor draws, brought down to that size:
    each pixel is then the average of many, which is cleaner than rendering small."""
    if im.size == size: return im
    assert im.size[0] % size[0] == 0 and im.size[1] * size[0] == im.size[0] * size[1], (im.size, size)
    return im.resize(size, Image.LANCZOS)      # (Pillow weighs colour by coverage when it resizes RGBA)

plate = fit(Image.open(os.path.join(src, 'plate.png')).convert('RGB'), (2232, 1512))
plate.save(os.path.join(out, 'plate.png'))
for size, cell, caps in (('big', 92, ('plain', 'rate', 'timbre')), ('small', 68, ('plain', 'rate', 'timbre', 'amount'))):
    for alone, mode, name in ((1, 'RGBA', 'knob_%s_a.png'), (0, 'RGB', 'knob_%s.png')):
        strip = Image.new(mode, (cell * 8, cell * 8 * len(caps)))
        for c, cap in enumerate(caps):
            for f in range(64):
                frame = fit(Image.open(os.path.join(src, '%s_%s_%d_%02d.png' % (size, cap, alone, f))).convert(mode), (cell, cell))
                strip.paste(frame, ((f % 8) * cell, (c * 8 + f // 8) * cell))
        strip.save(os.path.join(out, name % size))
        print(name % size, strip.size)

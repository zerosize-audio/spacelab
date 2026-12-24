#!/usr/bin/env python3
"""Convert assets/*.png to the raw RGB files the editor loads. Development tooling.
Needs Pillow. Run after cloning and whenever the PNGs change."""
import os
from PIL import Image
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
for n in ('plate', 'knob_big', 'knob_small'):
    im = Image.open(os.path.join(d, n + '.png')).convert('RGB')
    open(os.path.join(d, n + '.rgb'), 'wb').write(im.tobytes())
    print(n, im.size)
for n in ('knob_big_a', 'knob_small_a'):      # the knobs alone, with their coverage
    if os.path.exists(os.path.join(d, n + '.png')):
        im = Image.open(os.path.join(d, n + '.png')).convert('RGBA')
        open(os.path.join(d, n + '.rgba'), 'wb').write(im.tobytes())
        print(n, im.size)
im = Image.open(os.path.join(d, 'font.png')).convert('L')
open(os.path.join(d, 'font.a8'), 'wb').write(im.tobytes())
print('font', im.size)

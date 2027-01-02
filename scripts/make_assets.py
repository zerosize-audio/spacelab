#!/usr/bin/env python3
"""Unpack the pictures in assets/ to the raw pixels the editor loads. Development tooling.
Needs Pillow. Run after cloning and whenever the pictures change."""
import os
from PIL import Image
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
for name, mode, ext in (('panel_key.webp', 'RGB', 'rgb'), ('panel_side.webp', 'RGB', 'rgb'), ('parts_key.png', 'RGBA', 'rgba'), ('parts_side.png', 'RGB', 'rgb'),
                        ('plate.png', 'RGB', 'rgb'), ('parts.png', 'RGBA', 'rgba'), ('font.png', 'L', 'a8'), ('font_fine.png', 'L', 'a8')):
    im = Image.open(os.path.join(d, name)).convert(mode)
    open(os.path.join(d, name.rsplit('.', 1)[0] + '.' + ext), 'wb').write(im.tobytes())
    print(name, im.size)

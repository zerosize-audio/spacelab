#!/usr/bin/env python3
"""Assemble the unlit passes tools/render_panel.py writes (GPASS=albedo|normal|props) into the
assets a renderer that shades the panel takes. Development tooling; needs Pillow, numpy and OpenCV.

    assemble_unlit.py PASSES_DIR ASSETS_DIR

Writes plate_albedo.png (RGB, the plate without knobs), plate_shape.png (RGBA: which way the
surface faces in x and y, roughness, metallic), and for each knob size knob_*_g.png (colour with
coverage) and knob_*_s.png (shape), laid out as the lit strips are: 8 frames a row, 64 a cap."""
import os, sys
import cv2
import numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
W, H, TW, TH = 2232, 1512, 558, 756

def shape_of(normal, props):
    n = np.asarray(normal.convert('RGB'), dtype=np.uint8)
    p = np.asarray(props.convert('RGB'), dtype=np.uint8)
    return np.dstack([n[..., 0], n[..., 1], p[..., 1], p[..., 0]])     # x, y, roughness, metallic

plate = {}
for g in ('albedo', 'normal', 'props'):
    whole = Image.new('RGB', (W, H))
    for y in range(0, H, TH):
        for x in range(0, W, TW):
            whole.paste(Image.open(os.path.join(src, 'plate_%s_%d_%d.png' % (g, x, y))).convert('RGB'), (x, y))
    plate[g] = whole
# The passes are rendered with few samples, so the plate's grain comes out far coarser than it is.
# Keep edges (legends, sockets) and put back a part of the grain, drawn out along the brushing.
def calm(im, keep, sharp=False):
    a = np.asarray(im.convert('RGB'))
    smooth = cv2.bilateralFilter(cv2.bilateralFilter(a, 9, 34, 4), 9, 26, 4)
    grain = cv2.GaussianBlur(a.astype(np.int16) - smooth, (0, 0), sigmaX=2.2, sigmaY=0.6)
    grain[np.abs(a.astype(np.int16) - smooth).max(2) > 40] = 0
    out = np.clip(smooth + keep * grain, 0, 255).astype(np.uint8)
    if sharp:       # legends and other dark print stay as rendered, with the pixel around them
        ink = cv2.dilate((a.min(2) < 150).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        out[ink] = a[ink]
    return out
Image.fromarray(calm(plate['albedo'], 0.55, True)).save(os.path.join(out, 'plate_albedo.png'))
shape = shape_of(Image.fromarray(calm(plate['normal'], 0.5)), plate['props'])
Image.fromarray(shape, 'RGBA').save(os.path.join(out, 'plate_shape.png'))

for size, caps in (('big', ('plain', 'rate', 'timbre')), ('small', ('plain', 'rate', 'timbre', 'amount'))):
    cell = Image.open(os.path.join(src, '%s_plain_albedo_00.png' % size)).size[0]
    colour = np.zeros((cell * 8 * len(caps), cell * 8, 4), dtype=np.uint8)
    facing = np.zeros_like(colour)
    for c, cap in enumerate(caps):
        for f in range(64):
            at = lambda g: Image.open(os.path.join(src, '%s_%s_%s_%02d.png' % (size, cap, g, f)))
            y, x = (c * 8 + f // 8) * cell, (f % 8) * cell
            colour[y:y + cell, x:x + cell] = np.asarray(at('albedo').convert('RGBA'))
            smooth = Image.fromarray(cv2.bilateralFilter(np.asarray(at('normal').convert('RGB')), 5, 40, 2))
            facing[y:y + cell, x:x + cell] = shape_of(smooth, at('props'))
    Image.fromarray(colour, 'RGBA').save(os.path.join(out, 'knob_%s_g.png' % size))
    Image.fromarray(facing, 'RGBA').save(os.path.join(out, 'knob_%s_s.png' % size))
    print(size, colour.shape)

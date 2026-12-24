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
# The passes are rendered with few samples, so the plate's grain comes out as coarse noise. Take
# it out, keeping edges (legends, sockets), and give the bare aluminium a fine brushed grain of
# its own: hairlines a pixel tall along the brushing, in its colour and in the way it faces.
def calm(im, sharp=False):
    a = np.asarray(im.convert('RGB'))
    out = cv2.bilateralFilter(cv2.bilateralFilter(a, 9, 40, 5), 11, 30, 6)
    if sharp:       # legends and other dark print stay as rendered, with the pixel around them
        ink = cv2.dilate((a.min(2) < 150).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        out[ink] = a[ink]
    return out

def hairlines(seed, along, across):
    n = np.random.default_rng(seed).standard_normal((H, W)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=along, sigmaY=across)
    return n / n.std()

albedo = calm(plate['albedo'], True)
props = np.asarray(plate['props'].convert('RGB'))
normal = calm(plate['normal'])
# bare aluminium: about half metallic, light, and facing up
bare = (np.abs(props[..., 0].astype(int) - 115) < 30) & (albedo.min(2) > 150) & (np.abs(normal[..., :2].astype(int) - 128).max(2) < 24)
bare = cv2.erode(bare.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
fine = 0.75 * hairlines(7, 7.0, 0.42) + 0.25 * hairlines(8, 1.2, 0.42)
albedo = albedo.astype(np.float32)
albedo[bare] += (2.6 * fine)[bare][:, None]
normal = normal.astype(np.float32)
normal[..., 0][bare] = 128 + (1.0 * hairlines(9, 3.0, 0.45))[bare]
normal[..., 1][bare] = 128 + (3.4 * fine)[bare]
Image.fromarray(np.clip(albedo, 0, 255).astype(np.uint8)).save(os.path.join(out, 'plate_albedo.png'))
shape = shape_of(Image.fromarray(np.clip(normal, 0, 255).astype(np.uint8)), plate['props'])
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

"""Assemble the layers tools/bake.sh rendered into the pictures in assets/. Development tooling.
Usage: assemble.py RENDERS_DIR ASSETS_DIR     (needs Pillow, numpy and OpenCV)

What comes out, and what it is for:
  panel_key.webp    the panel under the key light, twice the editor's size
  panel_side.webp   the three soft boxes' reflections in it: left, top, right in R, G, B
  parts_key.png     knobs, a lever in nine positions and button caps under the key light
  parts_side.png    the same under the soft boxes
  font_fine.png     the legends' letters, four times the size of font.png
Those are for shaders/panel.metal. They hold linear light at half its value, sRGB encoded.
  plate.png, parts.png   panel and parts with all lights put together, for the software compositor
"""
import json, os, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1:3]
NAMES = ('left', 'top', 'right')

def load(name):
    """Linear light at half its value, colour multiplied by coverage."""
    im = cv2.imread(os.path.join(src, name + '.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    rgb = im[..., 2::-1]
    if im.shape[2] == 4 and not name.startswith('plate'):
        a = im[..., 3:]
        return np.dstack([rgb * a, a])
    return rgb

def luma(c): return c[..., 0] * 0.30 + c[..., 1] * 0.59 + c[..., 2] * 0.11

def encode(x, dither=True):
    """sRGB, eight bits, with a little noise so that soft gradients do not step."""
    x = np.clip(x, 0, 1)
    v = np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - 0.055) * 255
    if dither: v = v + np.random.default_rng(1).random(v.shape, dtype=np.float32) - 0.5
    return np.clip(v + 0.5, 0, 255).astype(np.uint8)

def shown(key, side):
    """The bright room's picture, as the end of fmain in shaders/panel.metal makes it."""
    from_boxes = side.sum(2, keepdims=True) * 2 * BOX
    lin = (key * 2 * KEY + from_boxes) * 1.08
    lin = np.where(lin < 0.55, lin, 0.55 + 0.45 * (1 - np.exp((0.55 - lin) / 0.45)))
    return np.clip(np.power(np.maximum(lin, 0), 1 / 2.2) * 255 + 0.5, 0, 255).astype(np.uint8)

scene = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'scene.blood')).read()
value = lambda name: float(scene.split('const %s: f64 = ' % name)[1].split()[0])
KEY, BOX = value('KEY_LIGHT'), value('BOX_LIGHT')
save = lambda a, name, **kw: (Image.fromarray(a).save(os.path.join(dst, name), **kw), print(name, a.shape))

def brushed(w, h, seed):
    """The fine lines a brushed sheet has, mean 0: long across, a texel or two high. The renderer's
    denoiser takes them out of the picture, so they are laid over the bare metal here."""
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for length, rows, much in ((90, 1, 0.55), (420, 1, 0.35), (1400, 3, 0.25)):
        n = rng.standard_normal((h // rows + 1, w // (length // 6) + 8), dtype=np.float32)
        n = cv2.GaussianBlur(n, (0, 0), 2.0, sigmaY=0.01); n /= n.std()
        out += much * cv2.resize(n, (w, n.shape[0] * rows), interpolation=cv2.INTER_LINEAR)[:h]
    return out

def metal(key):
    """Where the picture shows bare panel, 0 to 1: its level, or its level in a shadow, without colour."""
    level = luma(key); middle = np.median(level); flat = np.abs(level - cv2.GaussianBlur(level, (0, 0), 2.5)) / middle
    return np.clip((level / middle - 0.30) / 0.2, 0, 1) * np.clip((1.45 - level / middle) / 0.2, 0, 1) * np.clip(1.6 - flat * 14, 0, 1)

key = load('plate_key')
bare = cv2.GaussianBlur(metal(key), (0, 0), 0.8)
lines = brushed(key.shape[1], key.shape[0], 7)
key = key * (1 + 0.030 * lines * bare)[..., None]
side = np.dstack([luma(load('plate_' + n)) for n in NAMES])
half = lambda a: cv2.resize(a, (side.shape[1], side.shape[0]), interpolation=cv2.INTER_AREA)
side = side * (1 + 0.11 * half(lines) * half(bare))[..., None]      # a soft box's reflection shows them most
save(encode(key), 'panel_key.webp', quality=93, method=6)
save(encode(side), 'panel_side.webp', quality=92, method=6)
small = cv2.resize(key, (side.shape[1], side.shape[0]), interpolation=cv2.INTER_AREA)
save(shown(small, side), 'plate.png', optimize=True)

# The parts' sheet, four texels a panel unit: where each is, as `sheet` in the shader has it.
SHEET = np.zeros((656, 1024, 4), np.float32), np.zeros((656, 1024, 3), np.float32)
def put(name, x, y, w, h):
    k = load(name % 'key'); s = np.dstack([luma(load(name % n)) for n in NAMES])
    for im, to in ((k, SHEET[0]), (s, SHEET[1])):
        assert abs(im.shape[1] - 4 * w) <= 2 and abs(im.shape[0] - 4 * h) <= 2, (name, im.shape)
        im = im[:4 * h, :4 * w]
        to[4 * y:4 * y + im.shape[0], 4 * x:4 * x + im.shape[1]] = im
put('big_%s', 0, 0, 92, 92); put('silver_%s', 92, 0, 68, 68); put('black_%s', 160, 0, 68, 68)
for f in range(9): put('lever_%%s_%d' % f, (f % 3) * 64, 92 + 24 * (f // 3), 64, 24)
put('button_%s', 192, 92, 32, 20); put('hbutton_%s', 192, 112, 32, 20)
alpha = np.clip(SHEET[0][..., 3:] * 255 + 0.5, 0, 255).astype(np.uint8)
save(np.dstack([encode(SHEET[0][..., :3], False), alpha]), 'parts_key.png', optimize=True)
save(encode(SHEET[1], False), 'parts_side.png', optimize=True)
k, s = [cv2.resize(t, (256, 164), interpolation=cv2.INTER_AREA) for t in SHEET]
a = np.maximum(k[..., 3:], 1e-4)
save(np.dstack([shown(k[..., :3] / a, s / a), (k[..., 3:] * 255 + 0.5).astype(np.uint8)]), 'parts.png', optimize=True)

# The legends' letters at four texels a unit, in the cells font.png has them in.
face = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 52)
fine = Image.new('L', (95 * 56, 72)); d = ImageDraw.Draw(fine)
cap = face.getbbox('H', anchor='ls')
for i in range(95): d.text((i * 56 + 6, 36 - cap[1] / 2), chr(32 + i), fill=255, font=face, anchor='ls')
fine.save(os.path.join(dst, 'font_fine.png'), optimize=True)
meta = json.load(open(os.path.join(dst, 'font.json')))
meta['fine'] = [round(face.getlength(chr(32 + i)) / 4, 3) for i in range(95)]
json.dump(meta, open(os.path.join(dst, 'font.json'), 'w'))

#!/bin/sh
# Runs the cable shader's own source on a CPU over the frame the unit tests wrote, and checks
# what it drew: cables over the panel, shadows on it, nothing else touched. Test tooling.
# Needs build/editor_bare.ppm, build/editor_cables.f32 and build/editor_posts.f32 (written by `blood test`).
set -e
cd "$(dirname "$0")/.."
python3 scripts/gen_shader.py > /dev/null
if command -v git > /dev/null && git rev-parse --git-dir > /dev/null 2>&1; then
  git diff --quiet -- src/shader_gen.blood || { echo "FAIL src/shader_gen.blood is out of date: run scripts/gen_shader.py"; exit 1; }
fi
sed -E 's/\.(xy|zw|yzw|rgb)\b/.\1()/g' shaders/cables.metal | grep -v '#include <metal_stdlib>' | grep -v 'using namespace metal' > build/cables_cpu.h
${CXX:-c++} -O2 -Ibuild tools/trace_preview.cpp -o build/trace_preview
build/trace_preview build/editor_bare.ppm build/editor_cables.f32 build/editor_posts.f32 build/editor_lamps.f32 build/editor_traced.ppm
python3 - <<'PY'
import numpy as np
from PIL import Image
a = np.asarray(Image.open('build/editor_bare.ppm')).astype(int)
b = np.asarray(Image.open('build/editor_traced.ppm')).astype(int)
d = (b - a).sum(2); n = d.size
f = np.frombuffer(open('build/editor_cables.f32', 'rb').read(), dtype='<f4')
count = int(f[0]); touched = (d != 0).mean(); shadow = ((d < -60) & (d > -400)).sum()
# Far from every cable the panel must come through untouched: take the corner strip no cable crosses.
ends = f[4:4 + 8 * count].reshape(count, 8)
clear = all(min(e[1], e[3]) > 60 for e in ends)
# (leaving out the columns a lit lamp near the top can reach)
lamps = np.frombuffer(open('build/editor_lamps.f32', 'rb').read(), dtype='<f4')
keep = np.ones(d.shape[1], bool)
for q in range(int(lamps[0])):
    lx, ly = lamps[4 + 8 * q], lamps[5 + 8 * q]
    if ly < 120: keep[max(0, int(lx) - 75):int(lx) + 76] = False
strip = np.abs(d[:40][:, keep]).max() if clear and keep.any() else 0
teal = ((b[..., 1] > b[..., 0] + 60) & (b[..., 2] > b[..., 0] + 60) & ~((a[..., 1] > a[..., 0] + 60) & (a[..., 2] > a[..., 0] + 60))).sum()
ok = count >= 1 and int(lamps[0]) >= 1 and 0.005 < touched < 0.30 and shadow > 5000 and strip == 0 and teal > 2000
print('%s traced scene on a CPU: %d lamps lit, %d cables, %.1f%% of the frame changed, %d shadowed pixels, %d new control-cable pixels, top strip untouched: %s'
      % ('PASS' if ok else 'FAIL', int(lamps[0]), count, 100 * touched, shadow, teal, 'yes' if strip == 0 else 'NO'))
Image.open('build/editor_traced.ppm').save('build/editor_traced.png')
raise SystemExit(0 if ok else 1)
PY

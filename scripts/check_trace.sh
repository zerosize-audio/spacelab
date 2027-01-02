#!/bin/sh
# Runs the window's shader on a CPU over the lists the unit tests wrote, and checks what it drew:
# a panel that is neither burnt out nor murky, cables with shadows, lit displays, a dim room that
# is dark but for its lights. Test tooling.
# Needs build/editor_*.bin (written by `blood test`) and the raw pictures (scripts/make_assets.py).
set -e
cd "$(dirname "$0")/.."
python3 scripts/gen_shader.py > /dev/null
if command -v git > /dev/null && git rev-parse --git-dir > /dev/null 2>&1; then
  git diff --quiet -- src/shader_gen.blood || { echo "FAIL src/shader_gen.blood is out of date: run scripts/gen_shader.py"; exit 1; }
fi
sed -E 's/\.(xy|zw|yzw|rgb|xyz)\b/.\1()/g' shaders/panel.metal | grep -v '#include <metal_stdlib>' > build/panel_cpu.h
${CXX:-g++} -std=c++17 -O2 -fopenmp -fsingle-precision-constant -Ibuild tools/trace_preview.cpp -o build/trace_preview
for n in scene bare dim list settings; do build/trace_preview build/editor_$n.bin assets build/editor_$n.ppm; done
python3 - <<'PY'
import numpy as np
from PIL import Image
im = {n: np.asarray(Image.open('build/editor_%s.ppm' % n)).astype(int) for n in ('scene', 'bare', 'dim', 'list', 'settings')}
bad = 0
def check(what, ok, said):
    global bad
    bad += not ok; print('%s %s: %s' % ('PASS' if ok else 'FAIL', what, said))
bare, full, dim = im['bare'], im['scene'], im['dim']
plate = np.median(bare[500:1480, 30:2200].mean(2)); burnt = (bare.min(2) >= 250).mean()
check('the panel in a bright room', 165 < plate < 225 and burnt < 0.02, 'metal at level %.0f, %.2f%% of pixels at full white' % (plate, 100 * burnt))
d = full.sum(2) - bare.sum(2)
check('cables', 0.01 < (d != 0).mean() < 0.30 and (d < -60).sum() > 20000, '%.1f%% of the panel changed by six cables and their shadows, %d pixels darker' % (100 * (d != 0).mean(), (d < -60).sum()))
# what no cable comes near must come out the same to the last bit
check('away from the cables', np.abs(d[:40]).max() == 0, 'the case strip is %s' % ('untouched' if np.abs(d[:40]).max() == 0 else 'CHANGED'))
strip = bare[8:38, 1904:2200]; lit = strip.max(2) > 150                # the slot's number in teal, the preset's name in cream
teal = (lit & (strip[..., 1] > strip[..., 0] + 60)).sum(); cream = (lit & (strip[..., 0] > strip[..., 2] + 20)).sum()
check('displays', teal > 80 and cream > 400 and np.median(strip.sum(2)) < 165, '%d teal and %d cream pixels lit on dark glass' % (teal, cream))
night = np.median(dim[500:1480, 30:2200].mean(2)); lights = (dim.max(2) > 180).sum()
check('the panel in a dim room', 20 < night < 90 and lights > 3000, 'metal at level %.0f, %d pixels of light' % (night, lights))
check('pages', im['list'][60:480, 730:2190].mean() < 60 and im['settings'][60:280, 1470:2190].mean() < 60, 'the list and the settings page cover the panel')
for n in im: Image.open('build/editor_%s.ppm' % n).save('build/editor_%s.png' % n)
raise SystemExit(1 if bad else 0)
PY

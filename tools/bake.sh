#!/bin/sh
# Render the layers the window's renderer puts together, then assemble them into assets/.
# Development tooling: needs a Python with Blender's `bpy` module, Pillow and numpy, and the
# Inter fonts where tools/render_panel.py looks for them.
#   tools/bake.sh RENDERS_DIR [samples]      PYTHON=python3 by default
set -eu
cd "$(dirname "$0")/.."
OUT=$1; N=${2:-64}; PY=${PYTHON:-python3}
mkdir -p "$OUT"
for l in key left top right; do
  # the side lights only make reflections in metal and glass: the editor's own size is enough
  pct=200; [ $l = key ] || pct=100
  BAKE=plate LIGHTS=$l "$PY" tools/render_panel.py "$OUT/plate_$l.png" $pct "$N" > /dev/null
  for part in big silver black lever button hbutton; do
    BAKE=$part LIGHTS=$l "$PY" tools/render_panel.py "$OUT/${part}_$l.png" 400 "$N" > /dev/null
  done
done
"$PY" tools/assemble.py "$OUT" assets

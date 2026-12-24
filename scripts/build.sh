#!/bin/sh
# Build SpaceLab.clap. Blood compiles everything to a static library; the system linker then
# makes the plugin binary, because the host must find the data symbol `clap_entry` and Blood's
# own shared-library link exports functions only.
set -eu
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
CC=${CC:-clang}
mkdir -p build
# The editor loads raw pixel files; make them from the PNGs if they are missing.
[ -f assets/plate.rgb ] && [ -f assets/font.a8 ] && [ -f assets/knob_big_a.rgba ] && [ -f assets/plate_shape.rgba ] || python3 scripts/make_assets.py
"$BLOOD" build spacelab --emit staticlib --emit-header build/spacelab.h -o build/libspacelab.a
# The C tables are compiled here, not by Blood: test programs must not link them, because the
# tables point at exported functions that only the plugin build contains.
"$CC" -O2 -fPIC -c shim/clap_tables.c -o build/clap_tables.o
case "$(uname -s)" in
  Darwin)
    mkdir -p build/SpaceLab.clap/Contents/MacOS
    "$CC" -bundle -o build/SpaceLab.clap/Contents/MacOS/SpaceLab build/clap_tables.o \
      -Wl,-force_load,build/libspacelab.a -Wl,-exported_symbol,_clap_entry \
      -framework Cocoa -framework QuartzCore -framework CoreGraphics -framework Metal
    cp scripts/Info.plist build/SpaceLab.clap/Contents/Info.plist
    mkdir -p build/SpaceLab.clap/Contents/Resources
    cp assets/plate.rgb assets/knob_big.rgb assets/knob_small.rgb assets/font.a8 build/SpaceLab.clap/Contents/Resources/
    cp assets/knob_big_a.rgba assets/knob_small_a.rgba assets/plate_albedo.rgb assets/plate_shape.rgba assets/knob_big_g.rgba assets/knob_big_s.rgba assets/knob_small_g.rgba assets/knob_small_s.rgba build/SpaceLab.clap/Contents/Resources/ 2>/dev/null || true
    # Apple Silicon only loads signed code; an ad hoc signature is enough for a local build.
    codesign --force --sign - build/SpaceLab.clap
    ;;
  *)
    "$CC" -shared -o build/SpaceLab.clap build/clap_tables.o -Wl,--whole-archive build/libspacelab.a -Wl,--no-whole-archive \
      -Wl,--version-script=scripts/exports.map -lm -lpthread -ldl
    mkdir -p build/SpaceLab.clap.assets
    cp assets/plate.rgb assets/knob_big.rgb assets/knob_small.rgb assets/font.a8 build/SpaceLab.clap.assets/
    cp assets/knob_big_a.rgba assets/knob_small_a.rgba assets/plate_albedo.rgb assets/plate_shape.rgba assets/knob_big_g.rgba assets/knob_big_s.rgba assets/knob_small_g.rgba assets/knob_small_s.rgba build/SpaceLab.clap.assets/ 2>/dev/null || true
    ;;
esac
echo "built build/SpaceLab.clap"

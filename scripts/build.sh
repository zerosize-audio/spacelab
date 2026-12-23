#!/bin/sh
# Build SpaceLab.clap. Blood compiles everything to a static library; the system linker then
# makes the plugin binary, because the host must find the data symbol `clap_entry` and Blood's
# own shared-library link exports functions only.
set -eu
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
CC=${CC:-clang}
mkdir -p build
"$BLOOD" build spacelab --emit staticlib --emit-header build/spacelab.h -o build/libspacelab.a
case "$(uname -s)" in
  Darwin)
    mkdir -p build/SpaceLab.clap/Contents/MacOS
    "$CC" -bundle -o build/SpaceLab.clap/Contents/MacOS/SpaceLab \
      -Wl,-force_load,build/libspacelab.a -Wl,-exported_symbol,_clap_entry
    cp scripts/Info.plist build/SpaceLab.clap/Contents/Info.plist
    ;;
  *)
    "$CC" -shared -o build/SpaceLab.clap -Wl,--whole-archive build/libspacelab.a -Wl,--no-whole-archive \
      -Wl,--version-script=scripts/exports.map -lm -lpthread -ldl
    ;;
esac
echo "built build/SpaceLab.clap"

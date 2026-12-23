#!/bin/sh
# Collects what was built into build/dist/SpaceLab-<name>.zip (macOS) or .tar.gz (Linux).
set -eu
cd "$(dirname "$0")/.."
NAME=${1:-local}
STAGE=build/stage/SpaceLab-$NAME
rm -rf build/stage build/dist
mkdir -p "$STAGE" build/dist
cp -R build/SpaceLab.clap "$STAGE/"
[ -d build/SpaceLab.clap.assets ] && cp -R build/SpaceLab.clap.assets "$STAGE/"
VST3=$(find build/vst3 -name SpaceLab.vst3 -maxdepth 3 2>/dev/null | head -1 || true)
[ -n "$VST3" ] && cp -R "$VST3" "$STAGE/"
cp README.md LICENSE-MIT LICENSE-APACHE THIRD_PARTY.md "$STAGE/"
case "$(uname -s)" in
  Darwin) ditto -c -k --keepParent "$STAGE" "build/dist/SpaceLab-$NAME.zip" ;;
  *) tar -C build/stage -czf "build/dist/SpaceLab-$NAME.tar.gz" "SpaceLab-$NAME" ;;
esac
ls -l build/dist

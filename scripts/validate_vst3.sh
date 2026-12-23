#!/bin/sh
# Runs Steinberg's VST3 validator over SpaceLab.vst3. Needs scripts/build.sh and
# scripts/build_vst3.sh to have run. The validator is built from a copy of the SDK whose list
# of hosting samples is cut down to the validator, so the SDK the wrapper is built from stays
# unchanged. Installs SpaceLab.clap where the wrapper looks for it. Test tooling.
set -e
cd "$(dirname "$0")/.."
DEPS=build/deps
VST3=$(find build/vst3 -name SpaceLab.vst3 -maxdepth 3 | head -1)
[ -n "$VST3" ] || { echo "FAIL no SpaceLab.vst3: run scripts/build_vst3.sh"; exit 1; }
if [ ! -d "$DEPS/vst3sdk-validator" ]; then
    cp -R "$DEPS/vst3sdk" "$DEPS/vst3sdk-validator"
    echo 'add_subdirectory(validator)' > "$DEPS/vst3sdk-validator/public.sdk/samples/vst-hosting/CMakeLists.txt"
fi
cmake -S "$DEPS/vst3sdk-validator" -B build/validator -DCMAKE_BUILD_TYPE=Release \
    -DSMTG_ENABLE_VST3_PLUGIN_EXAMPLES=OFF -DSMTG_ENABLE_VST3_HOSTING_EXAMPLES=ON \
    -DSMTG_ENABLE_VSTGUI_SUPPORT=OFF -DSMTG_RUN_VST_VALIDATOR=OFF > build/validator-configure.log 2>&1 \
    || { tail -30 build/validator-configure.log; exit 1; }
cmake --build build/validator --config Release --target validator > build/validator-build.log 2>&1 \
    || { tail -30 build/validator-build.log; exit 1; }
BIN=$(find build/validator -type f -name validator -perm -u+x | head -1)
[ -n "$BIN" ] || { echo "FAIL the validator was not built"; exit 1; }
if [ "$(uname -s)" = Darwin ]; then HOME_CLAP="$HOME/Library/Audio/Plug-Ins/CLAP"; else HOME_CLAP="$HOME/.clap"; fi
mkdir -p "$HOME_CLAP"
rm -rf "$HOME_CLAP/SpaceLab.clap" "$HOME_CLAP/SpaceLab.clap.assets"
cp -R build/SpaceLab.clap "$HOME_CLAP/"
[ -d build/SpaceLab.clap.assets ] && cp -R build/SpaceLab.clap.assets "$HOME_CLAP/"
"$BIN" "$VST3" > build/validator.log 2>&1 || true
grep -E "^Result:|tests passed|tests failed" build/validator.log | tail -3
grep -q " 0 tests failed" build/validator.log || { grep -B2 -A6 -i "\[failed\]" build/validator.log | head -60; echo "FAIL VST3 validation"; exit 1; }
echo "PASS VST3 validation"

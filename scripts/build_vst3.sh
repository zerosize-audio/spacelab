#!/bin/sh
# Builds SpaceLab.vst3: a thin VST3 that loads SpaceLab.clap through the open-source
# clap-wrapper (free-audio/clap-wrapper, MIT) and Steinberg's VST3 SDK (3.8.0, MIT).
# This is the one part of SpaceLab that is not Blood: the VST3 binary is third-party C++,
# built unchanged. The instrument itself stays in SpaceLab.clap, which must be installed
# where CLAP plugins live (~/.clap on Linux, ~/Library/Audio/Plug-Ins/CLAP on macOS).
#
# scripts/validate_vst3.sh runs Steinberg's validator over the result; CI does so on every platform.
set -e
cd "$(dirname "$0")/.."
DEPS=build/deps
mkdir -p "$DEPS"
[ -d "$DEPS/clap-wrapper" ] || {
    git clone -q https://github.com/free-audio/clap-wrapper.git "$DEPS/clap-wrapper"
    git -C "$DEPS/clap-wrapper" checkout -q c3a2531a5e66572b4246fc64271e2103d0de37bb
}
[ -d "$DEPS/vst3sdk" ] || git clone -q --depth 1 --branch v3.8.0_build_66 \
    --recurse-submodules --shallow-submodules https://github.com/steinbergmedia/vst3sdk.git "$DEPS/vst3sdk"
[ -d "$DEPS/clap" ] || git clone -q --depth 1 --branch 1.2.11 https://github.com/free-audio/clap.git "$DEPS/clap"
cmake -S "$DEPS/clap-wrapper" -B build/vst3 -DCMAKE_BUILD_TYPE=Release \
    -DCLAP_SDK_ROOT="$PWD/$DEPS/clap" -DVST3_SDK_ROOT="$PWD/$DEPS/vst3sdk" \
    -DCLAP_WRAPPER_OUTPUT_NAME=SpaceLab -DCLAP_WRAPPER_BUILD_TESTS=OFF
cmake --build build/vst3 --config Release
echo "built: $(find build/vst3 -name SpaceLab.vst3 | head -1)"

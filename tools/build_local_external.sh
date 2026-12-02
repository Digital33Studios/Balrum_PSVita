#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export VITASDK="${VITASDK:-/usr/local/vitasdk}"
export PATH="$VITASDK/bin:$PATH"
base="$PWD"
dir="$base/build/game-bootstrap-c"
out="$base/build/standalone-data-build"
export D33_RUNTIME_OPT=hot-extra-o1
python3 tools/compile_runtime_groups.py "$dir" "$base"
cd "$dir"
python3 "$base/tools/window_linker.py"
arm-vita-eabi-gcc -O0 -Wl,--emit-relocs -Wl,-T,window-link.ld -I"$base/native" -I"$base/tools/openal-vita/include" @objects.rsp "$out/cache_seed_external.c" "$base/native/channel_bridge.c" "$base/native/fixed_gl.c" "$base/native/vita_window_controls_v2.c" "$base/native/png_bridge.c" "$base/native/vorbis_bridge.c" "$base/native/openal_bridge.c" "$base/native/vita_timing.c" "$base/native/native_files.c" -o "$out/balrum.elf" -L"$base/tools/openal-vita/lib" -lopenal -lpthread -lvorbisfile -lvorbis -logg -lpng -lz -lvitaGL -lvitashark -lSceShaccCgExt -lSceShaccCg_stub -lSceGxm_stub -lSceDisplay_stub -lSceSysmodule_stub -lSceAppMgr_stub -lSceCommonDialog_stub -lSceCtrl_stub -lSceTouch_stub -lScePgf_stub -lSceAudio_stub -lSceAudioIn_stub -lSceIofilemgr_stub -lSceKernelThreadMgr_stub -lSceProcessmgr_stub -lSceRtc_stub -lmathneon -lSceKernelDmacMgr_stub -ltaihen_stub -lstdc++ -lm
vita-elf-create "$out/balrum.elf" "$out/balrum.velf"
vita-make-fself -s "$out/balrum.velf" "$out/eboot.bin"

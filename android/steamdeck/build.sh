#!/bin/bash
# Builds the Steam Deck app, one AppImage, on x86-64 Linux:  steamdeck/build.sh [output folder]
# Needs cmake, ninja, gcc, squashfs-tools, patchelf, python3, and the headers of X11, Wayland, PulseAudio, ALSA, udev, GL and freetype.
# The gbarecomp and recomp-ui checkouts lie beside this repository, as for the Android app. No ROM is needed or packed.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ANDROID="$(dirname "$HERE")"; SIDE="$(cd "$ANDROID/../.." && pwd)"
OUT="$(mkdir -p "${1:-$ANDROID/../dist}" && cd "${1:-$ANDROID/../dist}" && pwd)"; WORK="${WORK:-$SIDE/build-steamdeck}"; JOBS="${JOBS:-$(nproc)}"
VERSION="$(sed -n 's/.*versionName *: "\(.*\)".*/\1/p' "$ANDROID/app/build.gradle")"
RUNTIME=617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46      # AppImage type2-runtime
mkdir -p "$WORK"

# SDL as in the Android app. It opens the system's video, sound and controller libraries only when it runs.
[ -e "$WORK/sdl/lib/libSDL2-2.0.so.0" ] || {
    cmake -G Ninja -S "$SIDE/gbarecomp/platform/android/third_party/SDL" -B "$WORK/sdl-build" -DCMAKE_BUILD_TYPE=Release \
          -DSDL_STATIC=OFF -DSDL_TEST=OFF -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_INSTALL_PREFIX="$WORK/sdl" > "$WORK/sdl.log"
    cmake --build "$WORK/sdl-build" -j"$JOBS" --target install >> "$WORK/sdl.log"
}
# The game is interpreted instruction by instruction, across several of the engine's files: optimising them as one makes it 60 % faster.
FAST="-flto=auto -march=x86-64-v3 -mtune=znver2"                             # the Deck's processor; PCs need AVX2 (2013 and later)
cmake -G Ninja -S "$ANDROID/native" -B "$WORK/game" -DCMAKE_BUILD_TYPE=Release -DGBARECOMP_BUILD_PROFILE=release -DCMAKE_PREFIX_PATH="$WORK/sdl" \
      -DSDL2_INCLUDE_DIR="$WORK/sdl/include/SDL2" -DSDL2_LIBRARY="$WORK/sdl/lib/libSDL2-2.0.so" \
      -DCMAKE_AR="$(command -v gcc-ar)" -DCMAKE_RANLIB="$(command -v gcc-ranlib)" -DCMAKE_C_FLAGS="$FAST" -DCMAKE_CXX_FLAGS="$FAST" \
      -DCMAKE_EXE_LINKER_FLAGS="-static-libstdc++ -static-libgcc $FAST -O3" > "$WORK/game.log"
cmake --build "$WORK/game" -j"$JOBS" --target wct2004 >> "$WORK/game.log"

APP="$WORK/AppDir"; rm -rf "$APP"; mkdir -p "$APP"/{bin,payload}
install -m755 "$HERE/AppRun" "$APP/AppRun"
cp "$HERE/wct2004.desktop" "$APP/"; cp "$HERE/icon.png" "$APP/wct2004.png"; cp "$HERE/icon.png" "$APP/.DirIcon"
install -s -m755 "$WORK/game/wct2004" "$APP/bin/wct2004"
cp -r "$WORK/game/assets" "$APP/bin/assets"
cp -r "$ANDROID/payload/mods" "$APP/payload/mods"; cp "$ANDROID/game_android.toml" "$APP/payload/game.toml"
install -m644 "$HERE/steam.py" "$APP/"; cp -r "$HERE/art" "$APP/payload/art"; echo "$VERSION" > "$APP/payload/version"
# Only SDL comes along, and is preferred to Steam's (RPATH). freetype, GL and the rest are the system's own: older copies of them could get in the way of its graphics driver.
install -s -m755 "$WORK/sdl/lib/libSDL2-2.0.so.0" "$APP/bin/"
patchelf --force-rpath --set-rpath '$ORIGIN' "$APP/bin/wct2004"
if find "$APP" -iname '*.gba' -o -iname '*bios*.bin' -o -iname '*.sav' | grep .; then echo "a ROM, BIOS or save got in" >&2; exit 1; fi

[ -e "$WORK/runtime" ] || curl -fsSL -o "$WORK/runtime" https://github.com/AppImage/type2-runtime/releases/download/continuous/runtime-x86_64
echo "$RUNTIME  $WORK/runtime" | sha256sum -c --quiet       # a newer one was published: look at it, then change RUNTIME
mksquashfs "$APP" "$WORK/app.squashfs" -root-owned -noappend -comp zstd -quiet -no-progress
FILE="$OUT/WCT2004-$VERSION-SteamDeck.AppImage"
cat "$WORK/runtime" "$WORK/app.squashfs" > "$FILE"; chmod +x "$FILE"
ls -l "$FILE"
echo "newest glibc needed: $(find "$APP/bin" -type f \( -name '*.so*' -o -name wct2004 \) -exec objdump -T {} + | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -1)"

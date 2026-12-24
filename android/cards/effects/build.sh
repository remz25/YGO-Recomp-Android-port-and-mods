#!/bin/sh
# Assembles the effects and systems. Only needed after editing a .s file; the .bin files are committed.
cd "$(dirname "$0")" || exit 1
for source in *.s ../systems/*.s; do
    clang --target=thumbv4t-none-eabi -c "$source" -o effect.o &&
    llvm-objcopy -O binary -j .text effect.o "${source%.s}.bin" || exit 1
done
rm -f effect.o

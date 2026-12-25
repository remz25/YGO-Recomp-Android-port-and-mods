#!/bin/sh
# Builds bosses.bin, which lies at a fixed place of the ROM (make_patch.py: BOSSES_AT). Only needed after a
# change here; bosses.bin is committed.
cd "$(dirname "$0")" || exit 1
flags="--target=thumbv4t-none-eabi -mthumb -Os -ffreestanding -fno-builtin -fomit-frame-pointer -Wall -Wextra"
clang $flags -std=c11 -c bosses.c -o bosses.o && clang $flags -c game.s -o game.o &&
ld.lld -T bosses.ld game.o bosses.o -o bosses.elf && llvm-objcopy -O binary bosses.elf bosses.bin && chmod 644 bosses.bin && ls -l bosses.bin
result=$?
rm -f bosses.o game.o bosses.elf
exit $result

#!/bin/sh
# Builds shadow.bin, which lies at a fixed place of the ROM (make_patch.py: SHADOW_AT). Only needed after a
# change here; shadow.bin is committed.
cd "$(dirname "$0")" || exit 1
flags="--target=thumbv4t-none-eabi -mthumb -Os -ffreestanding -fno-builtin -fomit-frame-pointer -Wall -Wextra"
clang $flags -std=c11 -c shadow.c -o shadow.o && clang $flags -c game.s -o game.o &&
ld.lld -T shadow.ld game.o shadow.o -o shadow.elf && llvm-objcopy -O binary shadow.elf shadow.bin && ls -l shadow.bin
result=$?
rm -f shadow.o game.o shadow.elf
exit $result

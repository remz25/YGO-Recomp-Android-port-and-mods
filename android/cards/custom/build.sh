#!/bin/sh
# Builds custom.bin, which lies at a fixed place of the ROM (make_patch.py: CUSTOM_AT). Only needed after a
# change here; custom.bin is committed.
cd "$(dirname "$0")" || exit 1
flags="--target=thumbv4t-none-eabi -mthumb -Os -ffreestanding -fno-builtin -fomit-frame-pointer -Wall -Wextra"
python3 fields.py &&
clang $flags -std=c11 -c custom.c -o custom.o && clang $flags -c game.s -o game.o &&
ld.lld -T custom.ld game.o custom.o -o custom.elf && llvm-objcopy -O binary custom.elf custom.bin && ls -l custom.bin
result=$?
rm -f custom.o game.o custom.elf
exit $result

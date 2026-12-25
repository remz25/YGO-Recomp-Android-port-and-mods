#!/bin/sh
# Builds hack.bin, which make_gba.py lays down at 0x08DC0000. Only needed after a change here; hack.bin is committed.
cd "$(dirname "$0")" || exit 1
flags="--target=thumbv4t-none-eabi -mthumb -ffreestanding -fno-builtin -fomit-frame-pointer -Wall -Wextra"
clang $flags -O3 -std=c11 -c hack.c -o hack_c.o && clang --target=thumbv4t-none-eabi -mthumb -c hack.s -o hack_s.o &&
ld.lld -T hack.ld hack_s.o hack_c.o -o hack.elf && llvm-objcopy -O binary hack.elf hack.bin && ls -l hack.bin
result=$?
rm -f hack_c.o hack_s.o hack.elf
exit $result

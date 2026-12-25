#!/bin/sh
# Builds wwe.bin, which make_wwe.py lays down at 0x08D60000. Only needed after a change here; wwe.bin is committed.
cd "$(dirname "$0")" || exit 1
flags="--target=thumbv4t-none-eabi -mthumb -ffreestanding -fno-builtin -fomit-frame-pointer -Wall -Wextra"
clang $flags -Os -std=c11 -c wwe.c -o wwe.o && clang $flags -O3 -std=c11 -c pictures.c -o pictures.o && clang --target=thumbv4t-none-eabi -mthumb -c stubs.s -o stubs.o &&
ld.lld -T wwe.ld stubs.o wwe.o pictures.o -o wwe.elf && llvm-objcopy -O binary wwe.elf wwe.bin && rm -f *.o wwe.elf && ls -l wwe.bin

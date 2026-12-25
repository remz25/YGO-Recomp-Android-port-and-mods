#!/usr/bin/env python3
"""Draws the two duel fields that only this game has (fields/*.png); the others are those of cards/shadow/fields. 32x32 pixels, repeating."""
import math, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def fossils():
    im = Image.new("RGB", (32, 32), (176, 128, 72))
    p = im.load()
    for y in range(32):
        for x in range(32):
            v = (x * 7 + y * 13 + (x * y) % 11 * 5) % 17
            if v in (3, 9): p[x, y] = (160, 112, 64)
            if v == 5: p[x, y] = (192, 144, 88)
    track = ["..#..#..#..", "..#..#..#..", "..##.#.##..", "...#####...", "...#####...", "....###....", "....###....", ".....#....."]
    for (ox, oy) in ((2, 3), (18, 19)):
        for j, l in enumerate(track):
            for i, c in enumerate(l):
                if c == "#": p[(ox + i) % 32, oy + j] = (104, 64, 40); p[(ox + i + 1) % 32, (oy + j + 1) % 32] = (128, 88, 48) if l[min(i + 1, 10)] != "#" else p[(ox + i + 1) % 32, (oy + j + 1) % 32]
    bone = [".##......##.", "####....####", "############", "############", "####....####", ".##......##."]
    for (ox, oy) in ((18, 5), (2, 21)):
        for j, l in enumerate(bone):
            for i, c in enumerate(l):
                if c == "#": p[(ox + i) % 32, oy + j] = (240, 224, 184) if j < 4 else (208, 184, 136)
    return im


def machines():
    im = Image.new("RGB", (32, 32), (88, 96, 112))
    p = im.load()
    for y in range(32):
        for x in range(32):
            if (x + y) % 8 == 0: p[x, y] = (96, 104, 120)
            if x % 16 == 0 or y % 16 == 0: p[x, y] = (128, 136, 152)
            if x % 16 == 15 or y % 16 == 15: p[x, y] = (48, 56, 72)
            if (x % 16, y % 16) in ((2, 2), (13, 2), (2, 13), (13, 13)): p[x, y] = (176, 184, 200)
    for cx, cy in ((7.5, 7.5), (23.5, 23.5)):
        for y in range(32):
            for x in range(32):
                dx, dy = x - cx, y - cy
                r, a = math.hypot(dx, dy), math.atan2(dy, dx)
                edge = 5.8 if math.cos(8 * a) > 0 else 4.4
                if 2 < r < edge: p[x, y] = (200, 88, 56) if dx + dy < 0 else (152, 56, 40)
    return im


for f in (fossils, machines): f().save(os.path.join(HERE, "fields", f.__name__ + ".png"))

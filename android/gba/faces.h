#ifndef FACE_CARD
#define FACE_CARD(card, column, line) (card)                       // Worldwide Edition: Spell Counters
#endif
// Each card's own picture on the small cards of a duel, for the ROMs: hack.c (2004) and ../worldwide/hack/pictures.c include this. Both
// games have the same engine and the same video memory layout, with other addresses. Before it: Thumb, State S and the constants.

static void copy(volatile u32 *to, const volatile u32 *from, u32 words) { while (words--) *to++ = *from++; }
static int same(const volatile u32 *a, const volatile u32 *b, u32 words) {
    while (words--) if (*a++ != *b++) return 0;
    return 1;
}

// ---- video memory the duel screen leaves unused, given back on other screens

static void put(volatile u32 *at, u8 *held, u32 *before, u32 *ours, const u32 *data, u32 words) {
    if (!*held || !same(at, ours, words)) copy(before, at, words);
    *held = 1;
    copy(ours, data, words);
    copy(at, data, words);
}
static void release(volatile u32 *at, u8 *held, u32 *before, u32 *ours, u32 words) {
    if (*held && same(at, ours, words)) copy(at, before, words);
    *held = 0;
}
static u32 *block_at(int b) { return (u32 *)(FIELD_TILES + 32 * TILE_OF(b)); }
static u32 *row_at(u16 *colours, int row) { return (u32 *)(colours + 16 * row); }

static int on_duel_screen(void) { return (R16(0x04000000) & 0x0407) == 0x0400 && R16(0x0400000C) == 0x8305; }

// ---- a face

typedef struct { u32 tiles[128]; int x0, y0, x1, y1; } Drawing; // the game's blank face, four bits a pixel, and the picture's place

static u32 pixel(const u32 *tiles, int x, int y) { return tiles[(y >> 3 << 5) + ((x >> 3) << 3) + (y & 7)] >> ((x & 7) * 4) & 15; }

// The game leaves a window of colour 1 of 14x15 pixels, or 15x14 sideways (Worldwide Edition: one more each way). The picture covers nearly the whole card instead.
static int load(Drawing *d, u32 from) {
    copy(d->tiles, (u32 *)from, 128);
    if (pixel(d->tiles, 15, 15) != 1) return 0;
    int x0 = 15, x1 = 15, y0 = 15, y1 = 15;
    while (x0 > 8 && pixel(d->tiles, x0 - 1, 15) == 1) --x0;
    while (x1 < 9 + WINDOW && pixel(d->tiles, x1 + 1, 15) == 1) ++x1;
    while (y0 > 22 - WINDOW && pixel(d->tiles, 15, y0 - 1) == 1) --y0;
    while (y1 < 23 && pixel(d->tiles, 15, y1 + 1) == 1) ++y1;
    const int w = x1 - x0 + 1, h = y1 - y0 + 1;
    if (w == WINDOW && h == WINDOW + 1) { d->x0 = 8; d->x1 = 23; d->y0 = 3; d->y1 = 27; return 1; }
    if (w == WINDOW + 1 && h == WINDOW) { d->x0 = 4; d->x1 = 28; d->y0 = 8; d->y1 = 23; return 1; }
    return 0;
}

// Which of the eight pixels of a line of a tile the picture covers, four bits each.
static u32 covered(const Drawing *d, int c, int y) {
    if (y < d->y0 || y > d->y1) return 0;
    if (d->x0 == 8) return c == 1 || c == 2 ? ~0u : 0;
    return c == 0 ? 0xFFFF0000 : c == 3 ? 0x000FFFFF : ~0u;
}

// The colours the frame around the picture uses, one bit each; of all sixteen tiles.
static u32 frame_colours(const Drawing *d) {
    u32 taken = 1, before = 0;
    for (int y = 0; y < 32; ++y)
        for (int c = 0; c < 4; ++c) {
            u32 line = d->tiles[(y >> 3 << 5) + (c << 3) + (y & 7)] & ~covered(d, c, y);
            if (line == before) continue;                       // most lines are like the one before
            before = line;
            for (; line; line >>= 4) taken |= 1u << (line & 15);
        }
    return taken;
}

// Lays the picture down: `as` gives the colour number for each of its colours. The frame's own numbers change by `frame`.
static void fill(Drawing *d, const Thumb *t, const u8 *as, const u8 *frame) {
    const int up = d->x0 == 8, step = up ? 1 : W;               // upright, or a quarter turned to the left
    for (int y = 0; y < 32; ++y)
        for (int c = 0; c < 4; ++c) {
            const u32 ours = covered(d, c, y);
            if (!ours && !frame) continue;
            u32 *at = &d->tiles[(y >> 3 << 5) + (c << 3) + (y & 7)], line = *at, out = 0;
            int p = up ? (y - d->y0) * W + 8 * c - d->x0 : (8 * c - d->x0) * W + d->y1 - y;
            for (int i = 0; i < 32; i += 4, p += step) {
                u32 v = line >> i & 15;
                if (ours >> i & 1) v = as[t->pixel[p >> 1] >> ((p & 1) << 2) & 15];
                else if (frame) v = frame[v];
                out |= v << i;
            }
            *at = out;
        }
}

static u32 distance(u32 a, u32 b) {
    const int r = (int)(a & 31) - (int)(b & 31), g = (int)(a >> 5 & 31) - (int)(b >> 5 & 31), l = (int)(a >> 10 & 31) - (int)(b >> 10 & 31);
    return 3 * r * r + 4 * g * g + 2 * l * l;
}
static int nearest(u32 colour, const u16 *row, u32 *off) {
    int best = 1;
    u32 least = ~0u;
    for (int i = 1; i < 16; ++i) {
        const u32 d = distance(colour, row[i]);
        if (d < least) { least = d; best = i; }
    }
    *off = least;
    return best;
}

// A palette row of the frame's colours and, in the places left, the picture's.
static void own_row(const Drawing *d, const Thumb *t, const u16 *frame, u16 *row, u8 *as) {
    const u32 taken = frame_colours(d);
    int n = 0;
    for (int i = 0; i < 16; ++i) {
        row[i] = frame[i];
        if (!(taken >> i & 1) && n < COLOURS) { row[i] = t->colour[n]; as[n++] = i; }
    }
    for (int i = n; i < COLOURS; ++i) as[i] = as[0];            // does not happen: a frame has at most five
}

// ---- the field layer

static void forget(Face *f) { f->key = 0; f->palette = f->more = NONE; }

static int block_ok(int b) { return S.block_held[b] && same(block_at(b), S.blocks[b].ours, 32); }
static int row_ok(int r) { return S.field_row_held[r] && same(row_at(FIELD_COLOURS, r), S.field_rows[r].ours, 8); }

static int free_block(const u8 *busy, int except) {             // the one not needed for the longest time
    int best = NONE;
    u32 oldest = 0;
    for (int i = 0; i < FIELD_BLOCKS; ++i) {
        if (busy[i] || i == except) continue;
        u32 used = S.field[i].key ? S.field[i].used : 0;
        for (int k = 0; k < FIELD_BLOCKS; ++k)
            if (S.field[k].key && S.field[k].more == i && S.field[k].used > used) used = S.field[k].used;
        if (best == NONE || used < oldest) { best = i; oldest = used; }
    }
    return best;
}

static const u8 middle[2][8] = {{5, 6, 9, 10, 1, 2, 13, 14}, {5, 6, 9, 10, 4, 7, 8, 11}};     // the tiles the picture touches

static u32 upright(u32 tile) { return LIES(tile, FIELD_FACES) ? tile - SIDEWAYS : tile; }

static Face *field_face(u32 card, u32 original, u32 palette) {
    const int sideways = LIES(original, FIELD_FACES);
    const u32 key = card * 2 + sideways;
    for (int i = 0; i < FIELD_BLOCKS; ++i) {
        Face *f = &S.field[i];
        if (f->key == key && f->original == original && f->palette != NONE && block_ok(i) && block_ok(f->more) && row_ok(f->palette)) return f;
    }
    Drawing d;
    if (!load(&d, FIELD_TILES + 32 * original)) return 0;
    u8 busy[FIELD_BLOCKS], as[COLOURS], frame_as[16];
    u32 rows = 0;
    for (int i = 0; i < FIELD_BLOCKS; ++i) busy[i] = 0;
    for (int i = 0; i < FIELD_MAP_ENTRIES; ++i) {
        const u32 entry = FIELD_MAP[i], block = BLOCK_OF(entry & 1023);
        if (block < FIELD_BLOCKS) { busy[block] = 1; rows |= 1u << (entry >> 12); }
    }
    const int slot = free_block(busy, NONE), more = free_block(busy, slot);
    if (slot == NONE || more == NONE) return 0;

    const Thumb *t = &THUMBS[card - 1];
    u32 frame[8], colours[8];
    copy(frame, row_at(FIELD_COLOURS, palette), 8);
    TINT(card, (u16 *)frame);
    int row = NONE, shared = 0;
    for (int i = 0; i < FIELD_BLOCKS; ++i) {                    // the same card the other way up has the right colours
        const Face *o = &S.field[i];
        if (o->key && o->key >> 1 == card && o->palette != NONE && upright(o->original) == upright(original) && row_ok(o->palette)) { row = o->palette; shared = 1; break; }
    }
    for (int i = FIRST_ROW; row == NONE && i < 16; ++i) if (!(rows >> i & 1)) row = i;
    if (row == NONE) {                                          // more cards than rows: take the closest colours there are
        const u32 taken = frame_colours(&d);
        u32 least = ~0u;
        shared = 1;
        for (int i = FIRST_ROW; i < 16; ++i) {
            const u16 *have = FIELD_COLOURS + 16 * i;
            u32 error = 0, off;
            for (int k = 1; k < 16; ++k)                        // the frame's must be there, or nearly
                if (taken >> k & 1) { nearest(((u16 *)frame)[k], have, &off); error += off * 200; }
            for (int k = 0; k < COLOURS; ++k) { nearest(t->colour[k], have, &off); error += off * t->count[k]; }
            if (error < least) { least = error; row = i; }
        }
    }
    if (shared) {
        u32 off;
        if (!row_ok(row)) { copy(colours, row_at(FIELD_COLOURS, row), 8); put(row_at(FIELD_COLOURS, row), &S.field_row_held[row], S.field_rows[row].before, S.field_rows[row].ours, colours, 8); }
        const u16 *have = FIELD_COLOURS + 16 * row;
        frame_as[0] = 0;
        for (int k = 1; k < 16; ++k) frame_as[k] = nearest(((u16 *)frame)[k], have, &off);
        for (int k = 0; k < COLOURS; ++k) as[k] = nearest(t->colour[k], have, &off);
        fill(&d, t, as, frame_as);
    } else {
        for (int i = 0; i < FIELD_BLOCKS; ++i) if (S.field[i].key && S.field[i].palette == row) forget(&S.field[i]);
        own_row(&d, t, (u16 *)frame, (u16 *)colours, as);
        fill(&d, t, as, 0);
        put(row_at(FIELD_COLOURS, row), &S.field_row_held[row], S.field_rows[row].before, S.field_rows[row].ours, colours, 8);
    }
    for (int i = 0; i < FIELD_BLOCKS; ++i)                      // whoever had these blocks
        if (S.field[i].key && (S.field[i].more == slot || S.field[i].more == more)) forget(&S.field[i]);
    forget(&S.field[more]);
    Face *f = &S.field[slot];
    f->key = key; f->original = original; f->tile = TILE_OF(slot); f->more = more; f->palette = row;
    u32 data[32];
    for (int part = 0; part < 2; ++part) {
        const int b = part ? more : slot;
        for (int i = 0; i < 4; ++i) copy(data + 8 * i, d.tiles + 8 * middle[sideways][4 * part + i], 8);
        put(block_at(b), &S.block_held[b], S.blocks[b].before, S.blocks[b].ours, data, 32);
    }
    return f;
}

// Does the work of the game's routine for 4x4 tiles, with ours in the middle. 0: let the game do it.
u32 draw_field_card(u32 column, u32 line, u32 first) {
    const u32 original = first & 1023, card = S.magic == MAGIC ? FACE_CARD(FIELD_CARD, column, line) : 0;
    FIELD_CARD = 0;
    if (card < 1 || card > CARDS || original < FIELD_FACES || original >= FIELD_FACES + ALL_FACES) return 0;
    Face *f = field_face(card, original, first >> 12 & 15);
    if (!f) return 0;
    f->used = S.frame;
    u16 entry[16];
    for (int t = 0; t < 16; ++t) entry[t] = AROUND(card, f, first) + t;
    for (int i = 0; i < 8; ++i)
        entry[middle[f->key & 1][i]] = f->palette << 12 | (i < 4 ? f->tile + i : TILE_OF(f->more) + i - 4);
    u16 *at = FIELD_MAP + (column & 0xFFFF) + 32 * (line & 0xFFFF);
    for (int t = 0; t < 16; ++t) at[32 * (t >> 2) + (t & 3)] = entry[t];
    return 1;
}

// ---- sprites

static const u16 sprite_blocks[SPRITE_FACES] = SPRITE_BLOCKS;

static Face *sprite_face(u32 card, u32 original, u32 palette) {
    const u32 key = card * 2 + (LIES(original, SPRITE_FACES_AT));
    int oldest = NONE;
    for (int i = 0; i < SPRITE_FACES; ++i) {
        Face *f = &S.sprites[i];
        if (CLAIMED(i)) continue;
        if (f->key == key && f->original == original) return f;
        if ((!f->key || f->used + 4 < S.frame) && (oldest == NONE || f->used < S.sprites[oldest].used)) oldest = i;     // one just shown may still be on screen
    }
    Drawing d;
    if (oldest == NONE || !load(&d, SPRITE_TILES + 32 * original)) return 0;
    const Thumb *t = &THUMBS[card - 1];
    u8 as[COLOURS];
    SPRITE_ROW(&d, t, SPRITE_COLOURS + 16 * palette, S.sprite_colours[oldest], as);
    fill(&d, t, as, 0);
    Face *f = &S.sprites[oldest];
    f->key = key; f->original = original; f->tile = sprite_blocks[oldest];
    put((u32 *)(SPRITE_TILES + 32 * f->tile), &S.big_held[oldest], S.bigs[oldest].before, S.bigs[oldest].ours, d.tiles, 128);
    return f;
}

u32 sprite_tile(u32 look) {
    const u32 original = look & 1023, card = SPRITE_CARD;
    if ((original & 15) || original < SPRITE_FACES_AT || original >= SPRITE_FACES_AT + ALL_FACES) return look;
    if (S.magic != MAGIC || card < 1 || card > CARDS || !on_duel_screen()) return look;
    Face *f = sprite_face(card, original, look >> 12 & 15);
    if (!f) return look;
    f->used = S.frame;
    return (look & ~1023u) | f->tile;
}

static void return_row(int r) {
    release(row_at(SPRITE_COLOURS, r), &S.sprite_row_held[r], S.sprite_rows[r].before, S.sprite_rows[r].ours, 8);
}

// All sprite palettes are spoken for, so ours take rows that no sprite uses in this frame.
// Colour rows for sprites, best first: the game never loads 6 to 13 in a duel, but 15 for every word it shows, long before the next upload.
static const u8 row_order[16] = {13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 14, 15};

static void colour_sprites(void) {
    u8 face_of[64], shown[128], row_of[SPRITE_FACES];
    u32 busy = 0, any = 0;
    int n = 0;
    BUSY_ROWS
    for (int i = 0; i < SPRITE_FACES; ++i) any |= S.sprites[i].key;
    for (int r = 0; r < 16; ++r) any |= S.sprite_row_held[r];
    if (!any) return;
    for (int i = 0; i < 64; ++i) face_of[i] = NONE;
    for (int i = 0; i < SPRITE_FACES; ++i) { row_of[i] = NONE; if (S.sprites[i].key) face_of[sprite_blocks[i] >> 4] = i; }
    for (int i = 0; i < 128; ++i) {
        const u32 shape = SPRITES[4 * i], look = SPRITES[4 * i + 2];
        if ((shape & 0x300) == 0x200) continue;
        if (!(look & 15) && face_of[look >> 4 & 63] != NONE) shown[n++] = i;
        else if (shape & 0x2000) busy = 0xFFFF;
        else busy |= 1u << (look >> 12);
    }
    for (int r = 0; r < 16; ++r) if (busy >> r & 1 && S.sprite_row_held[r]) return_row(r);
    for (int i = 0; i < n; ++i) {                               // a face keeps the row it has
        const int k = face_of[SPRITES[4 * shown[i] + 2] >> 4 & 63];
        for (int r = 0; r < 16 && row_of[k] == NONE; ++r)
            if (!(busy >> r & 1) && S.sprite_row_held[r] && same(S.sprite_rows[r].ours, (u32 *)S.sprite_colours[k], 8)) { row_of[k] = r; busy |= 1u << r; }
    }
    for (int i = 0; i < n; ++i) {
        u16 *look = &SPRITES[4 * shown[i] + 2];
        const int k = face_of[*look >> 4 & 63];
        for (int j = 0; j < 16 && row_of[k] == NONE; ++j) if (!(busy >> row_order[j] & 1)) { row_of[k] = row_order[j]; busy |= 1u << row_order[j]; }
        const int r = row_of[k];
        const u32 *tiles = (u32 *)(SPRITE_TILES + 32 * S.sprites[k].tile);
        for (int w = 3; w < 128; w += w & 1 ? 3 : 5)            // the game may have loaded its own over ours: two lines of each tile tell
            if (tiles[w] != S.bigs[k].ours[w]) {
                copy(S.bigs[k].before, tiles, 128);
                copy((u32 *)tiles, S.bigs[k].ours, 128);
                break;
            }
        if (r == NONE) { *look = (*look & ~1023) | S.sprites[k].original; continue; }       // no colours left: the blank face
        u32 *at = row_at(SPRITE_COLOURS, r), *want = (u32 *)S.sprite_colours[k];
        if (!S.sprite_row_held[r] || !same(at, want, 8)) {
            return_row(r);
            put(at, &S.sprite_row_held[r], S.sprite_rows[r].before, S.sprite_rows[r].ours, want, 8);
        }
        *look = (*look & 0x0FFF) | r << 12;
    }
    for (int r = 0; r < 16; ++r) if (!(busy >> r & 1) && S.sprite_row_held[r]) return_row(r);
}

static void give_back(void) {
    for (int r = 0; r < 16; ++r) {
        return_row(r);
        release(row_at(FIELD_COLOURS, r), &S.field_row_held[r], S.field_rows[r].before, S.field_rows[r].ours, 8);
    }
    for (int i = 0; i < SPRITE_FACES; ++i) {
        release((u32 *)(SPRITE_TILES + 32 * sprite_blocks[i]), &S.big_held[i], S.bigs[i].before, S.bigs[i].ours, 128);
        forget(&S.sprites[i]);
    }
    for (int b = 0; b < FIELD_BLOCKS; ++b) {
        release(block_at(b), &S.block_held[b], S.blocks[b].before, S.blocks[b].ours, 32);
        forget(&S.field[b]);
    }
}


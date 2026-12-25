// What the app adds from outside, for the game as a plain ROM: each card's own picture on the small cards of a duel (as
// ../native/card_art.cpp does it) and the boss music (../native/boss_music.cpp). hack.s enters it, make_gba.py makes the data.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef signed char s8;

// ---- what make_gba.py lays down

enum { CARDS = 1138, W = 16, H = 25, COLOURS = 11 };
typedef struct {
    u16 colour[COLOURS];
    u8 count[COLOURS + 3];                                      // how much of the picture each has, 0-255
    u8 pixel[W * H / 2];                                        // 4 bits each, low half first: which of the colours
} Thumb;
#define THUMBS ((const Thumb *)0x08E00000)
typedef struct { const s8 *start, *end; } Track;
#define TRACKS ((const Track *)0x08DD0000)                      // Yugi, Kaiba, Bakura; zeros without the music

// ---- the game (European ROM)

#define R16(a) (*(volatile u16 *)(a))
#define R8(a) (*(volatile u8 *)(a))
#define FIELD_MAP ((u16 *)0x03001E9E)                           // work copy of the field layer, 32 columns wide
#define FIELD_MAP_ENTRIES (0x1040 / 2)
#define FIELD_TILES 0x06004000
#define SPRITE_TILES 0x06010000
#define SPRITES ((u16 *)0x0300029C)                             // work copy of the sprite list
#define FIELD_COLOURS ((u16 *)0x05000000)
#define SPRITE_COLOURS ((u16 *)0x05000200)
enum { SIDEWAYS = 0x60 };                                       // tiles from an upright face to its sideways one

// ---- our memory: the end of the large work memory, which the game never touches

enum { FIELD_BLOCKS = 40, SPRITE_FACES = 10, FIRST_FIELD_TILE = 848, FIRST_ROW = 9, NONE = 0xFF, MAGIC = 0x4153 };   // MAGIC: another one whenever State changes, for older save states
typedef struct { u16 key, original; u32 used; u8 more, palette; u16 tile; } Face;     // key: card * 2 + sideways, 0 = none
typedef struct { u32 before[32], ours[32]; } Block;                                      // four tiles
typedef struct { u32 before[128], ours[128]; } Big;                                    // sixteen
typedef struct { u32 before[8], ours[8]; } Row;
typedef struct { const s8 *volatile at; const s8 *start, *end; volatile u32 volume, fade; const s8 *volatile sound; const s8 *sound_end; } Music;
enum { FX_TILES = 3 * 32 + 16 + 4 };                            // the lightning, the ring, sparks
typedef struct {
    u8 on, row, targets, listed; u16 claimed;                   // claimed: which picture blocks our tiles lie in
    u16 blend, alpha, our_blend, our_alpha;                     // what the game has there, and we
    u32 started, last_call;
    u16 bolt[3], ring, spark, x[5], line[5];                    // first tiles; the monsters, from left to right
    u32 colours[8], tiles[FX_TILES * 8];                        // what was there before
} Effect;
typedef struct {
    u16 magic, unused, sprite_card, field_card;
    Music music;                                                // hack.s: MUSIC
    u32 frame;
    u8 on_duel, theme, last;
    u8 block_held[FIELD_BLOCKS], big_held[SPRITE_FACES], field_row_held[16], sprite_row_held[16];
    Face field[FIELD_BLOCKS], sprites[SPRITE_FACES];
    u16 sprite_colours[SPRITE_FACES][16];
    Row field_rows[16], sprite_rows[16];
    Block blocks[FIELD_BLOCKS];
    Big bigs[SPRITE_FACES];
    Effect fx;
} State;
#define S (*(State *)0x02032000)
_Static_assert(sizeof(State) <= 0x8000, "memory");

static void copy(volatile u32 *to, const volatile u32 *from, u32 words) { while (words--) *to++ = *from++; }
static int same(const volatile u32 *a, const volatile u32 *b, u32 words) {
    while (words--) if (*a++ != *b++) return 0;
    return 1;
}
static void clear(void) {
    u32 *p = (u32 *)&S;
    for (u32 i = 0; i < sizeof(State) / 4; ++i) p[i] = 0;
    S.magic = MAGIC;
    S.theme = S.last = NONE;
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
static u32 *block_at(int b) { return (u32 *)(FIELD_TILES + 32 * (FIRST_FIELD_TILE + 4 * b)); }
static u32 *row_at(u16 *colours, int row) { return (u32 *)(colours + 16 * row); }

static int on_duel_screen(void) { return (R16(0x04000000) & 0x0407) == 0x0400 && R16(0x0400000C) == 0x8305; }

// ---- a face

typedef struct { u32 tiles[128]; int x0, y0, x1, y1; } Drawing; // the game's blank face, four bits a pixel, and the picture's place

static u32 pixel(const u32 *tiles, int x, int y) { return tiles[(y >> 3 << 5) + ((x >> 3) << 3) + (y & 7)] >> ((x & 7) * 4) & 15; }

// The game leaves a window of colour 1 of 14x15 pixels, or 15x14 sideways. The picture covers nearly the whole card instead.
static int load(Drawing *d, u32 from) {
    copy(d->tiles, (u32 *)from, 128);
    if (pixel(d->tiles, 15, 15) != 1) return 0;
    int x0 = 15, x1 = 15, y0 = 15, y1 = 15;
    while (x0 > 8 && pixel(d->tiles, x0 - 1, 15) == 1) --x0;
    while (x1 < 23 && pixel(d->tiles, x1 + 1, 15) == 1) ++x1;
    while (y0 > 8 && pixel(d->tiles, 15, y0 - 1) == 1) --y0;
    while (y1 < 23 && pixel(d->tiles, 15, y1 + 1) == 1) ++y1;
    const int w = x1 - x0 + 1, h = y1 - y0 + 1;
    if (w == 14 && h == 15) { d->x0 = 8; d->x1 = 23; d->y0 = 3; d->y1 = 27; return 1; }
    if (w == 15 && h == 14) { d->x0 = 4; d->x1 = 28; d->y0 = 8; d->y1 = 23; return 1; }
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

static u32 upright(u32 tile) { return tile >= 0x86 + SIDEWAYS ? tile - SIDEWAYS : tile; }

static Face *field_face(u32 card, u32 original, u32 palette) {
    const int sideways = original >= 0x86 + SIDEWAYS;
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
        const u32 entry = FIELD_MAP[i], block = ((entry & 1023) - FIRST_FIELD_TILE) >> 2;
        if (block < FIELD_BLOCKS) { busy[block] = 1; rows |= 1u << (entry >> 12); }
    }
    const int slot = free_block(busy, NONE), more = free_block(busy, slot);
    if (slot == NONE || more == NONE) return 0;

    const Thumb *t = &THUMBS[card - 1];
    u32 frame[8], colours[8];
    copy(frame, row_at(FIELD_COLOURS, palette), 8);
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
    f->key = key; f->original = original; f->tile = FIRST_FIELD_TILE + 4 * slot; f->more = more; f->palette = row;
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
    const u32 original = first & 1023, card = S.magic == MAGIC ? S.field_card : 0;
    S.field_card = 0;
    if (card < 1 || card > CARDS || original < 0x86 || original >= 0x86 + 2 * SIDEWAYS) return 0;
    Face *f = field_face(card, original, first >> 12 & 15);
    if (!f) return 0;
    f->used = S.frame;
    u16 entry[16];
    for (int t = 0; t < 16; ++t) entry[t] = first + t;
    for (int i = 0; i < 8; ++i)
        entry[middle[f->key & 1][i]] = f->palette << 12 | (i < 4 ? f->tile + i : FIRST_FIELD_TILE + 4 * f->more + i - 4);
    u16 *at = FIELD_MAP + (column & 0xFFFF) + 32 * (line & 0xFFFF);
    for (int t = 0; t < 16; ++t) at[32 * (t >> 2) + (t & 3)] = entry[t];
    return 1;
}

// ---- sprites

static const u16 sprite_blocks[SPRITE_FACES] = {768, 784, 800, 816, 832, 848, 864, 912, 944, 992};

static Face *sprite_face(u32 card, u32 original, u32 palette) {
    const u32 key = card * 2 + (original >= 0x60 + SIDEWAYS);
    int oldest = NONE;
    for (int i = 0; i < SPRITE_FACES; ++i) {
        Face *f = &S.sprites[i];
        if (S.fx.on && S.fx.claimed >> i & 1) continue;
        if (f->key == key && f->original == original) return f;
        if ((!f->key || f->used + 4 < S.frame) && (oldest == NONE || f->used < S.sprites[oldest].used)) oldest = i;     // one just shown may still be on screen
    }
    Drawing d;
    if (oldest == NONE || !load(&d, SPRITE_TILES + 32 * original)) return 0;
    const Thumb *t = &THUMBS[card - 1];
    u8 as[COLOURS];
    own_row(&d, t, SPRITE_COLOURS + 16 * palette, S.sprite_colours[oldest], as);
    fill(&d, t, as, 0);
    Face *f = &S.sprites[oldest];
    f->key = key; f->original = original; f->tile = sprite_blocks[oldest];
    put((u32 *)(SPRITE_TILES + 32 * f->tile), &S.big_held[oldest], S.bigs[oldest].before, S.bigs[oldest].ours, d.tiles, 128);
    return f;
}

u32 sprite_tile(u32 look) {
    const u32 original = look & 1023, card = S.sprite_card;
    if ((original & 15) || original < 0x60 || original >= 0x60 + 2 * SIDEWAYS) return look;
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
    if (S.fx.on) busy = 1u << S.fx.row;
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

// ---- card animations, as ../native/card_effects.cpp draws them; effects.py makes the pictures and sounds

typedef struct { const u32 *pictures; const s8 *sound, *sound_end; } Animation;
#define RAIGEKI ((const Animation *)0x08DD0020)
enum { STRIKE = 8, STAGGER = 4, LENGTH = 50, DRAWINGS = 10, SAME_CARD = 120, CALL_AGAIN = 0x80, SEEN_THROUGH = 0x400 };
#define SPRITE_COUNT R8(0x0300069C)
#define BLEND R16(0x04000050)
#define ALPHA R16(0x04000052)
#define BRIGHTNESS R16(0x04000054)
#define KEYS_NEW R16(0x03000046)
#define ZONE(p, z) ((const u16 *)(0x0201BFD0 + 0x13C4 * (p) + 0x98 * (z)))

static void send(volatile void *to, const void *from, u32 words) {      // DMA 3
    volatile u32 *dma = (volatile u32 *)0x040000D4;
    dma[0] = (u32)from; dma[1] = (u32)to; dma[2] = 0x84000000 | words;
    while (dma[2] >> 31) {}
}

// Finds `count` tiles beside each other that no sprite shows; 0 = none. `used`: one bit for each tile.
static u32 find_tiles(u32 *used, u32 count, u32 step) {
    for (u32 first = 688; first + count <= 1024; first += step) {
        u32 t = first;
        while (t < first + count && !(used[t >> 5] >> (t & 31) & 1)) ++t;
        if (t < first + count) continue;
        for (t = first; t < first + count; ++t) used[t >> 5] |= 1u << (t & 31);
        return first;
    }
    return 0;
}

static u32 *sprite_tiles(u32 first) { return (u32 *)(SPRITE_TILES + 32 * first); }

static void each_part(void (*f)(u32 *at, u32 *kept, u32 words)) {
    u32 *kept = S.fx.tiles;
    for (int i = 0; i < 3; ++i, kept += 256) f(sprite_tiles(S.fx.bolt[i]), kept, 256);
    f(sprite_tiles(S.fx.ring), kept, 128);
    f(sprite_tiles(S.fx.spark), kept + 128, 32);
}
static void keep(u32 *at, u32 *kept, u32 words) { copy(kept, at, words); }
static void restore(u32 *at, u32 *kept, u32 words) { copy(at, kept, words); }

static int fx_start(u32 caster) {
    static const u8 width[4][4] = {{1, 2, 4, 8}, {2, 4, 4, 8}, {1, 1, 2, 4}, {0}}, height[4][4] = {{1, 2, 4, 8}, {1, 1, 2, 4}, {2, 4, 4, 8}, {0}};
    Effect *x = &S.fx;
    u32 used[32], rows = 0;
    int n = 0;
    if (!RAIGEKI->pictures || S.magic != MAGIC || !S.on_duel || !on_duel_screen()) return 0;
    for (int z = 0; z < 5; ++z) {                               // the opponent's zones run from right to left
        const int zone = caster ? z : 4 - z;
        if (!(*ZONE(!caster, zone) & 0x7FFF)) continue;
        x->x[n] = 56 + 32 * z;
        x->line[n++] = caster ? 191 : 127;
    }
    if (!n) return 0;
    x->targets = n;
    for (int i = 0; i < 32; ++i) used[i] = 0;
    const u16 *oam = (const u16 *)0x07000000;                   // what is on the screen now, and what comes next
    for (int list = 0; list < 2; ++list, oam = SPRITES)
        for (int i = 0; i < 128; ++i) {
            const u32 a = oam[4 * i], b = oam[4 * i + 1], c = oam[4 * i + 2];
            if ((a & 0x300) == 0x200) continue;
            const u32 tiles = width[a >> 14][b >> 14] * height[a >> 14][b >> 14] << (a >> 13 & 1);
            for (u32 t = c & 1023; t < (c & 1023) + tiles && t < 1024; ++t) used[t >> 5] |= 1u << (t & 31);
            rows |= a >> 13 & 1 ? 0xFFFF : 1u << (c >> 12);
        }
    for (int i = 0; i < SPRITE_FACES; ++i)                      // small cards that were just shown keep their place
        if (S.sprites[i].key && S.sprites[i].used + 4 >= S.frame) used[sprite_blocks[i] >> 5] |= 0xFFFFu << (sprite_blocks[i] & 16);
    for (int i = 0; i < 3; ++i) if (!(x->bolt[i] = find_tiles(used, 32, 8))) return 0;
    if (!(x->ring = find_tiles(used, 16, 8)) || !(x->spark = find_tiles(used, 4, 4))) return 0;
    x->row = NONE;
    for (int j = 15; j >= 0; --j) if (!(rows >> row_order[j] & 1) && !S.sprite_row_held[row_order[j]]) x->row = row_order[j];
    if (x->row == NONE) return 0;
    x->claimed = x->listed = 0;
    for (int i = 0; i < SPRITE_FACES; ++i) {                    // the others give theirs up
        const u32 first = sprite_blocks[i], last = first + 15;
        int hit = x->ring <= last && x->ring + 15u >= first;
        hit |= x->spark <= last && x->spark + 3u >= first;
        for (int k = 0; k < 3; ++k) hit |= x->bolt[k] <= last && x->bolt[k] + 31u >= first;
        if (!hit) continue;
        x->claimed |= 1 << i;
        release(sprite_tiles(first), &S.big_held[i], S.bigs[i].before, S.bigs[i].ours, 128);
        forget(&S.sprites[i]);
    }
    each_part(keep);
    copy(x->colours, row_at(SPRITE_COLOURS, x->row), 8);
    x->our_blend = x->blend = BLEND; x->our_alpha = x->alpha = ALPHA;
    x->started = S.frame;
    x->on = 1;
    S.music.sound_end = RAIGEKI->sound_end;
    return 1;
}

static void fx_end(void) {
    if (!S.fx.on) return;
    S.fx.on = 0;
    for (int i = 0; i < S.fx.listed; ++i) SPRITES[4 * i] = 0x200;       // not shown
    S.fx.listed = 0;
    each_part(restore);
    copy(row_at(SPRITE_COLOURS, S.fx.row), S.fx.colours, 8);
    BRIGHTNESS = 0;
    BLEND = S.fx.blend;
    ALPHA = S.fx.alpha;
}

static int sprite(int n, int x, int y, u32 shape, u32 size, u32 tile) {
    if (n >= 128 || y <= -64 || y >= 160 || x <= -64 || x >= 240) return n;
    SPRITES[4 * n] = shape | SEEN_THROUGH | (y & 255);
    SPRITES[4 * n + 1] = size | (x & 511);
    SPRITES[4 * n + 2] = tile | S.fx.row << 12;
    return n + 1;
}

// Puts our sprites into the game's list for the next picture. The game has just uploaded and emptied it, so they come first, in front
// of its own, and there is time: before the upload every line counts.
void after_upload(void) {
    static const s8 way[7][2] = {{-26, -37}, {17, -30}, {-9, -41}, {29, -34}, {5, -27}, {-18, -32}, {11, -39}};    // sparks, in 30 frames
    Effect *x = &S.fx;
    if (S.magic != MAGIC || !x->on || SPRITE_COUNT) return;
    const int t = S.frame + 1 - x->started, scroll = *(volatile short *)0x030046A4;
    int n = 0;
    for (int i = 0; i < x->targets; ++i) {
        const int hit = t - STRIKE - i * STAGGER, cx = x->x[i], cy = x->line[i] - scroll;
        if (hit < 0) continue;
        for (int k = 0; k < 3; ++k) n = sprite(n, cx - 16, cy - 176 + 64 * k, 0x8000, 0xC000 | (i & 1) << 12, x->bolt[k]);
        if (hit < 18 && n < 4 * (27 + i)) {                     // a ring that grows: 6 to 32 pixels, on twice its size
            const int scale = 256 * 15 * 18 / (6 * 18 + 26 * hit + 1);
            u16 *matrix = &SPRITES[16 * (27 + i) + 3];
            matrix[0] = matrix[12] = scale; matrix[4] = matrix[8] = 0;
            n = sprite(n, cx - 32, cy - 32, 0x0300, 0x8000 | (27 + i) << 9, x->ring);
        }
        if (hit < 30)
            for (int k = 0; k < 7; ++k) {
                const int w = (k + i) % 7, side = i & 1 ? -way[w][0] : way[w][0];
                n = sprite(n, cx - 4 + side * hit / 30, cy - 4 + way[w][1] * hit / 30 + 62 * hit * hit / 900, 0, 0, x->spark + (hit >> 3));
            }
    }
    SPRITE_COUNT = x->listed = n;
}

static int least(int a, int b) { return a < b ? a : b; }

// First thing after a picture: our drawings, colours and the light of the whole screen for the next.
static void fx_light(void) {
    Effect *x = &S.fx;
    static const u8 flash[] = {11, 9, 7, 6, 5, 4, 3, 3, 2, 2, 1, 1, 1};    // one for the whole strike: repeated ones can trigger seizures
    const int t = S.frame - x->started, f = t - STRIKE;
    const int left = LENGTH - t, white = f >= 0 && f < (int)sizeof flash ? flash[f] : 0;
    int dark = least(9, least(t * 3 / 2, left * 9 / 12)) - white * 3 / 2;
    if (dark < 0 && left < 4) dark = 0;
    // Our sprites are light on top of what is there; all the rest gets darker or brighter.
    if (BLEND != x->our_blend) x->blend = BLEND;                // the game has changed it
    if (ALPHA != x->our_alpha) x->alpha = ALPHA;
    BLEND = x->our_blend = 0x2F00 | (dark < 0 ? 0x80 : 0xC0) | 0x3F;
    BRIGHTNESS = dark < 0 ? least(16, -dark) : dark;
    ALPHA = x->our_alpha = 16 | (dark < 0 ? 16 : 16 - dark) << 8;
    const u32 *pictures = RAIGEKI->pictures;
    if (t == 0 || t == 1) {
        send(sprite_tiles(x->ring), pictures + 8 + DRAWINGS * 96 * 8, 128);
        send(sprite_tiles(x->spark), pictures + 8 + DRAWINGS * 96 * 8 + 128, 32);
    }
    if (f == -1) S.music.sound = RAIGEKI->sound;
    if (f < 0 ? t <= 1 : f % 3 == 0)
        for (int k = 0; k < 3; ++k) send(sprite_tiles(x->bolt[k]), pictures + 8 + ((x->started + (f < 0 ? 0 : f / 3)) * 7 % DRAWINGS * 96 + 32 * k) * 8, 256);
    const int strength = least(16, left * 16 / 12);             // the lightning fades with the dark
    const u16 *colours = (const u16 *)pictures;
    u16 *to = SPRITE_COLOURS + 16 * x->row;
    for (int i = 0; i < 16; ++i) {
        u32 c = colours[i], out = 0;
        for (int k = 0; k < 15; k += 5) out |= least(31, ((c >> k & 31) * strength >> 4) + (dark < 0 ? -dark : 0)) << k;
        to[i] = out;
    }
}

// The effect's routine is called, once a step: not 0 = it has to wait. B ends the animation.
u32 raigeki(const u8 *effect) {
    if (S.magic != MAGIC || effect[4] & 4) return 0;            // negated
    const int same = S.fx.last_call && S.frame - S.fx.last_call < SAME_CARD;     // it is called again for each monster it destroys
    S.fx.last_call = S.frame;
    if (!same && R8(0x0201AA44) == CALL_AGAIN) return fx_start(effect[2] & 1);
    return S.fx.on;
}

// ---- boss music: opponents and rules as in ../research/boss-music.md

enum { YUGI, KAIBA, BAKURA, FULL = 0x4000, BLOCKS = 1314 };     // sound blocks in a second
static int theme_of(int opponent, int boss) {
    switch (opponent) {
    case 5: case 28: return YUGI;
    case 22: return KAIBA;
    case 3: case 25: return BAKURA;
    }
    if (boss) switch (opponent) {
    case 10: case 11: case 13: return YUGI;
    case 14: case 20: return KAIBA;
    case 8: case 16: case 26: return BAKURA;
    }
    return NONE;
}

static void fade_out(u32 speed) { if (S.music.fade < speed) S.music.fade = speed; }

static void music(void) {
    const int on = R8(0x030056AC) & 0x80, song = R16(0x030056B2);
    int theme = NONE;
    if (on && song >= 1 && song <= 6) {
        const u32 mode = *(volatile u32 *)0x03000290;
        theme = theme_of(R8(0x030046F0) >> 1 & 31, mode - 0x08DA0000 < 0x8000);
        if (theme != NONE && !TRACKS[theme].start) theme = NONE;
    }
    if (theme != NONE) {
        const int ends = !R8(0x030056C3);                       // the game fades its music out
        R8(0x030056C1) = 0;                                     // its music only: effects have a volume of their own
        if (ends) fade_out(FULL / BLOCKS + 1);
        else if (!S.music.at || S.theme != theme || S.music.fade) {
            S.music.at = 0;                                     // the mixer may come in between
            S.theme = theme;
            S.music.start = TRACKS[theme].start;
            S.music.end = TRACKS[theme].end;
            S.music.fade = 0;
            S.music.volume = FULL;
            S.music.at = S.music.start;
        }
    } else if (S.music.at) fade_out(on ? 4 * FULL / BLOCKS : FULL / BLOCKS + 1);    // another song has begun, or silence
}

void every_frame(void) {
    if (S.magic != MAGIC) clear();
    ++S.frame;
    const int was = S.on_duel;
    S.on_duel = on_duel_screen();
    if (S.fx.on) {
        if (!S.on_duel || S.frame - S.fx.started >= LENGTH || (KEYS_NEW & 2 && S.frame - S.fx.started > 2)) fx_end();
        else fx_light();
    }
    if (was && !S.on_duel) give_back();
    if (S.on_duel) colour_sprites();
    music();
}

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

enum { FIELD_BLOCKS = 40, SPRITE_FACES = 10, FIRST_FIELD_TILE = 848, FIRST_ROW = 9, NONE = 0xFF, MAGIC = 0x4155 };   // MAGIC: another one whenever State changes, for older save states
typedef struct { u16 key, original; u32 used; u8 more, palette; u16 tile; } Face;     // key: card * 2 + sideways, 0 = none
typedef struct { u32 before[32], ours[32]; } Block;                                      // four tiles
typedef struct { u32 before[128], ours[128]; } Big;                                    // sixteen
typedef struct { u32 before[8], ours[8]; } Row;
typedef struct { const s8 *volatile at; const s8 *start, *end; volatile u32 volume, fade; const s8 *volatile sound; const s8 *sound_end; } Music;
enum { FX_PARTS = 24 };
typedef struct {
    u8 on, rows[2], targets, listed, parts, used; u16 claimed;  // claimed: which picture blocks our tiles lie in
    u16 blend, alpha, our_blend, our_alpha;                     // what the game has there, and we
    u32 started, last_call;
    const u8 *film, *last;                                      // of films.py, else it is Raigeki; whose routine was called last
    short dx, dy;
    u16 part[FX_PARTS], x[5], line[5];                          // first tiles of what we borrow; the monsters, from left to right
    signed char dark; u8 changed;                               // of the field now; its new colours are ready
    u16 field[256] __attribute__((aligned(4))), shown[256];     // its colours, by the game and by us
    u32 colours[2][8], tiles[FX_PARTS * 128];                   // what was there before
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
_Static_assert(sizeof(State) <= 0xE000, "memory");

static void clear(void) {
    u32 *p = (u32 *)&S;
    for (u32 i = 0; i < sizeof(State) / 4; ++i) p[i] = 0;
    S.magic = MAGIC;
    S.theme = S.last = NONE;
}

enum { WINDOW = 14, FIELD_FACES = 0x86, SPRITE_FACES_AT = 0x60, ALL_FACES = 2 * SIDEWAYS };        // first tiles of the blank faces
#define SPRITE_BLOCKS {768, 784, 800, 816, 832, 848, 864, 912, 944, 992}
#define TILE_OF(block) (FIRST_FIELD_TILE + 4 * (block))         // the first of its four tiles, and back
#define BLOCK_OF(tile) (((tile) - FIRST_FIELD_TILE) >> 2)
#define LIES(tile, first) ((tile) >= (first) + SIDEWAYS)        // is it a face lying on its side?
#define FIELD_CARD S.field_card
#define SPRITE_CARD S.sprite_card
#define AROUND(card, f, first) (first)                          // the tiles beside the picture
#define TINT(card, row)
#define SPRITE_ROW own_row
#define CLAIMED(i) (S.fx.on && S.fx.claimed >> (i) & 1)
#define BUSY_ROWS if (S.fx.on) busy = 1u << S.fx.rows[0] | 1u << S.fx.rows[1];
#include "faces.h"

// ---- card animations, as ../native/card_effects.cpp draws them; effects.py makes the pictures and sounds

typedef struct { const u32 *pictures; const s8 *sound, *sound_end; } Animation;
#define RAIGEKI ((const Animation *)0x08DD0020)
enum { STRIKE = 8, STAGGER = 4, LENGTH = 50, DRAWINGS = 10, SAME_CARD = 120, CALL_AGAIN = 0x80, SEEN_THROUGH = 0x400 };
#define SPRITE_COUNT R8(0x0300069C)
#define BLEND R16(0x04000050)
#define ALPHA R16(0x04000052)
#define KEYS_NEW R16(0x03000046)
#define ZONE(p, z) ((const u16 *)(0x0201BFD0 + 0x13C4 * (p) + 0x98 * (z)))

static void send(volatile void *to, const void *from, u32 words) {      // DMA 3
    volatile u32 *dma = (volatile u32 *)0x040000D4;
    dma[0] = (u32)from; dma[1] = (u32)to; dma[2] = 0x84000000 | words;
    while (dma[2] >> 31) {}
}

// Finds `count` tiles beside each other that no sprite shows; 0 = none. `used`: one bit for each tile.
static u32 find_tiles(u32 *used, u32 count, u32 step) {
    for (u32 first = 688, tries = 0; tries < 512; tries += step, first += step) {
        if (first + count > 1024) first = 512;                  // below 688 lies more of the game's: only if it has to be
        u32 t = first;
        while (t < first + count && !(used[t >> 5] >> (t & 31) & 1)) ++t;
        if (t < first + count) continue;
        for (t = first; t < first + count; ++t) used[t >> 5] |= 1u << (t & 31);
        return first;
    }
    return 0;
}

static u32 *sprite_tiles(u32 first) { return (u32 *)(SPRITE_TILES + 32 * first); }

static const u8 raigeki_sizes[5] = {32, 32, 32, 16, 4};
static u32 part_size(int i) { return S.fx.film ? 16 : raigeki_sizes[i]; }

static void swap_parts(int back) {                              // keeps what is there, or puts it back
    u32 *kept = S.fx.tiles;
    for (int i = 0; i < S.fx.parts; ++i) {
        u32 *at = sprite_tiles(S.fx.part[i]);
        const u32 words = 8 * part_size(i);
        if (back) send(at, kept, words); else send(kept, at, words);
        kept += words;
    }
}

// Borrows sprite tiles and two rows of colours that nothing on the screen uses. A film can do with fewer parts than it would like.
static int fx_borrow(const u8 *film, int parts) {
    static const u8 width[4][4] = {{1, 2, 4, 8}, {2, 4, 4, 8}, {1, 1, 2, 4}, {0}}, height[4][4] = {{1, 2, 4, 8}, {1, 1, 2, 4}, {2, 4, 4, 8}, {0}};
    Effect *x = &S.fx;
    u32 used[32], mine[32], rows = 0;
    int n = 0;
    for (int i = 0; i < 32; ++i) used[i] = mine[i] = 0;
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
    x->film = film;
    x->parts = 0;
    for (int i = 0; i < parts; ++i) {
        const u32 size = part_size(i), first = find_tiles(used, size, size < 16 ? 4 : film ? 16 : 8);
        if (!first && film) break;
        if (!first) return 0;
        x->part[x->parts++] = first;
        for (u32 t = first; t < first + size; ++t) mine[t >> 5] |= 1u << (t & 31);
    }
    if (film && x->parts < 8) return 0;
    for (int j = 0; j < 16 && n < 2; ++j) if (!(rows >> row_order[j] & 1) && !S.sprite_row_held[row_order[j]]) x->rows[n++] = row_order[j];
    if (n < 2) return 0;
    x->claimed = x->listed = 0;
    for (int i = 0; i < SPRITE_FACES; ++i) {                    // the other small cards give their place up
        const u32 first = sprite_blocks[i];
        if (!(mine[first >> 5] >> (first & 16) & 0xFFFF)) continue;
        x->claimed |= 1 << i;
        release(sprite_tiles(first), &S.big_held[i], S.bigs[i].before, S.bigs[i].ours, 128);
        forget(&S.sprites[i]);
    }
    swap_parts(0);
    for (int i = 0; i < 2; ++i) copy(x->colours[i], row_at(SPRITE_COLOURS, x->rows[i]), 8);
    send(x->field, FIELD_COLOURS, 128);
    send(x->shown, FIELD_COLOURS, 128);
    x->dark = x->changed = 0;
    x->our_blend = x->blend = BLEND; x->our_alpha = x->alpha = ALPHA;
    x->on = 1;
    return 1;
}

static void fx_sound(const s8 *start, const s8 *end) {
    S.music.sound = 0;                                          // the mixer may come in between
    S.music.sound_end = end;
    S.music.sound = start;
}

static int raigeki_start(u32 caster) {
    Effect *x = &S.fx;
    int n = 0;
    if (!RAIGEKI->pictures || !S.on_duel || !on_duel_screen()) return 0;
    for (int z = 0; z < 5; ++z) {                               // the opponent's zones run from right to left
        const int zone = caster ? z : 4 - z;
        if (!(*ZONE(!caster, zone) & 0x7FFF)) continue;
        x->x[n] = 56 + 32 * z;
        x->line[n++] = caster ? 191 : 127;
    }
    if (!n || !fx_borrow(0, 5)) return 0;
    x->targets = n;
    x->started = S.frame;
    return 1;
}

static void fx_end(void) {
    if (!S.fx.on) return;
    S.fx.on = 0;
    for (int i = 0; i < S.fx.listed; ++i) SPRITES[4 * i] = 0x200;       // not shown
    S.fx.listed = 0;
    swap_parts(1);
    for (int i = 0; i < 2; ++i) copy(row_at(SPRITE_COLOURS, S.fx.rows[i]), S.fx.colours[i], 8);
    if (S.fx.changed) for (int i = 0; i < 256; ++i) FIELD_COLOURS[i] = S.fx.field[i];
    else for (int i = 0; i < 256; ++i) if (FIELD_COLOURS[i] == S.fx.shown[i]) FIELD_COLOURS[i] = S.fx.field[i];
    BLEND = S.fx.blend;
    ALPHA = S.fx.alpha;
}

// `through`: how strongly see-through sprites add their light, 0-16, to all that is below them.
static void fx_blend(int through) {
    Effect *x = &S.fx;
    if (BLEND != x->our_blend) x->blend = BLEND;                // the game has changed it
    if (ALPHA != x->our_alpha) x->alpha = ALPHA;
    BLEND = x->our_blend = 0x2F00;
    ALPHA = x->our_alpha = through | 16 << 8;
    if (x->changed) { x->changed = 0; send(FIELD_COLOURS, x->shown, 128); }
}

// Makes the field's colours for the next picture: darker, or brighter (dark < 0), up to 16. Not by the hardware's brightness: under
// see-through sprites mGBA darkens a second time, a GBA does not.
static void fx_field(int dark) {
    Effect *x = &S.fx;
    int same = dark == x->dark;
    for (int i = 0; i < 256; ++i) if (FIELD_COLOURS[i] != x->shown[i]) { x->field[i] = FIELD_COLOURS[i]; same = 0; }      // by the game
    if (same) return;
    const u32 part = dark < 0 ? 16 : 16 - dark;
    for (int i = 0; i < 256; ++i) {
        const u32 c = x->field[i];
        u32 out = ((c & 0x7C1F) * part >> 4 & 0x7C1F) | ((c & 0x03E0) * part >> 4 & 0x03E0);
        if (dark < 0) {
            u32 red = (c & 31) - dark, green = (c >> 5 & 31) - dark, blue = (c >> 10 & 31) - dark;
            if (red > 31) red = 31;
            if (green > 31) green = 31;
            if (blue > 31) blue = 31;
            out = red | green << 5 | blue << 10;
        }
        x->shown[i] = out;
    }
    x->dark = dark;
    x->changed = 1;
}

static int least(int a, int b) { return a < b ? a : b; }

static void fx_colours(int row, const u16 *from, int strength, int more) {
    u16 *to = SPRITE_COLOURS + 16 * row;
    for (int i = 0; i < 16; ++i) {
        const u32 c = from[i];
        u32 out = c;
        if (strength < 16 || more) {
            out = 0;
            for (int k = 0; k < 15; k += 5) out |= least(31, ((c >> k & 31) * strength >> 4) + more) << k;
        }
        to[i] = out;
    }
}

// ---- films.py describes the format: its table of cards, films, drawings

typedef struct { u32 routine; u16 card, place; u32 film[2], sound, sound_end; } Entry;
typedef struct { u16 length; u8 drawings, chunks; s8 light[128]; u32 place[]; } Film;
typedef struct { u16 sprites, tiles, colours[2][16]; u32 sprite[]; } Picture;
#define FILMS (*(const u8 *const *)0x08DD002C)
enum { FILM_FADE = 8 };

static const Picture *film_drawing(int n) { return (const Picture *)(S.fx.film + ((const Film *)S.fx.film)->place[n]); }

static void film_load(int n) {                                  // two sets of tiles in turn: one is seen while the other is filled
    const Picture *d = film_drawing(n);
    const u32 *from = d->sprite + d->sprites;
    const int half = S.fx.parts >> 1;
    int left = d->tiles;
    for (int i = 0; i < half && left > 0; ++i, left -= 16, from += 128) send(sprite_tiles(S.fx.part[i + (n & 1 ? half : 0)]), from, 8 * least(16, left));
}

static int film_start(const Entry *e, const u8 *effect) {
    Effect *x = &S.fx;
    const int caster = effect[2] & 1;
    if (!S.on_duel || !on_duel_screen()) return 0;
    const u8 *film = FILMS + e->film[caster];
    if (!fx_borrow(film, least(FX_PARTS, 2 * ((const Film *)film)->chunks))) return 0;
    x->dx = -8; x->dy = e->place == 2 ? 80 - *(volatile short *)0x030046A4 : 0;
    if (e->place == 1) {                                             // chosen cards are held from 0x0A on; before them stands what it answers to
        const u8 *target = effect[0x0A] & 7 ? effect + 0x0C : effect + 6;
        const int player = target[0] & 1, zone = target[1];
        int cx = 120, cy = 79;
        if (zone < 10 && *ZONE(player, zone) & 0x7FFF) {
            const int column = 32 * (zone < 5 ? zone : zone - 5);
            cx = player ? 184 - column : 56 + column;
            cy = (zone < 5 ? player ? 127 : 191 : player ? 95 : 223) - *(volatile short *)0x030046A4;
        }
        x->dx = cx - 128; x->dy = cy - 144;
    }
    x->started = S.frame + 1;
    film_load(0);
    fx_sound((const s8 *)FILMS + e->sound, (const s8 *)FILMS + e->sound_end);
    return 1;
}

static void film_light(int t) {
    for (int i = 0; i < SPRITE_COUNT; ++i) SPRITES[4 * i + 2] &= ~0x0C00;       // the game's own, a hand of cards, stay in front of ours
    const Film *film = (const Film *)S.fx.film;
    const int dark = film->light[t];
    fx_blend(least(16, (film->length - t) * 16 / FILM_FADE));
    const Picture *d = film_drawing(least(t >> 1, film->drawings - 1));
    for (int i = 0; i < 2; ++i) fx_colours(S.fx.rows[i], d->colours[i], 16, i && dark < 0 ? -dark : 0);
}

static void film_sprites(int t) {
    const Film *film = (const Film *)S.fx.film;
    if (t >= film->length || t >> 1 >= film->drawings) return;
    fx_field(film->light[t]);
    const Picture *d = film_drawing(t >> 1);
    const int half = S.fx.parts >> 1, fading = film->length - t < FILM_FADE;
    const u16 *part = S.fx.part + (t >> 1 & 1 ? half : 0);
    u16 *to = SPRITES + 4 * 127 - 4 * least(d->sprites, 112) + 4;     // the end of the list: behind the cards of a hand
    int n = 0;
    for (int i = 0; i < d->sprites && n < 112; ++i) {
        const u32 s = d->sprite[i], tile = s >> 16;
        const int x = (int)(s & 15) * 16 + S.fx.dx, y = (int)(s >> 4 & 15) * 16 + S.fx.dy;
        if ((int)(tile >> 4) >= half || x <= -32 || x >= 240 || y <= -32 || y >= 160) continue;
        const u32 solid = s >> 8 & 1, doubled = s >> 9 & 1, size = (s >> 10 & 1) + !doubled;
        to[0] = (y & 255) | (doubled ? 0x300 : 0) | (solid && !fading ? 0 : SEEN_THROUGH);
        to[1] = (x & 511) | size << 14 | (doubled ? 31 << 9 : 0);
        to[2] = (part[tile >> 4] + (tile & 15)) | S.fx.rows[solid] << 12;
        to += 4; ++n;
    }
    u16 *matrix = &SPRITES[16 * 31 + 3];                        // twice the size
    matrix[0] = matrix[12] = 128; matrix[4] = matrix[8] = 0;
    if (t & 1 && (t >> 1) + 1 < film->drawings) film_load((t >> 1) + 1);
}

static int sprite(int n, int x, int y, u32 shape, u32 size, u32 tile) {
    if (n >= 128 || y <= -64 || y >= 160 || x <= -64 || x >= 240) return n;
    SPRITES[4 * n] = shape | SEEN_THROUGH | (y & 255);
    SPRITES[4 * n + 1] = size | (x & 511);
    SPRITES[4 * n + 2] = tile | S.fx.rows[0] << 12;
    return n + 1;
}

static int raigeki_dark(int t) {
    static const u8 flash[] = {11, 9, 7, 6, 5, 4, 3, 3, 2, 2, 1, 1, 1};    // one for the whole strike: repeated ones can trigger seizures
    const int f = t - STRIKE, left = LENGTH - t, white = f >= 0 && f < (int)sizeof flash ? flash[f] : 0;
    const int dark = least(9, least(t * 3 / 2, left * 9 / 12)) - white * 3 / 2;
    return dark < 0 && left < 4 ? 0 : dark < -16 ? -16 : dark;
}

// Puts our sprites into the game's list for the next picture. The game has just uploaded and emptied it, so they come first, in front
// of its own, and there is time: before the upload every line counts.
void after_upload(void) {
    static const s8 way[7][2] = {{-26, -37}, {17, -30}, {-9, -41}, {29, -34}, {5, -27}, {-18, -32}, {11, -39}};    // sparks, in 30 frames
    Effect *x = &S.fx;
    if (S.magic != MAGIC || !x->on || SPRITE_COUNT) return;
    const int t = S.frame + 1 - x->started;
    if (x->film) { film_sprites(t); return; }
    if (t < LENGTH) fx_field(raigeki_dark(t));
    const int scroll = *(volatile short *)0x030046A4;
    int n = 0;
    for (int i = 0; i < x->targets; ++i) {
        const int hit = t - STRIKE - i * STAGGER, cx = x->x[i], cy = x->line[i] - scroll;
        if (hit < 0) continue;
        for (int k = 0; k < 3; ++k) n = sprite(n, cx - 16, cy - 176 + 64 * k, 0x8000, 0xC000 | (i & 1) << 12, x->part[k]);
        if (hit < 18 && n < 4 * (27 + i)) {                     // a ring that grows: 6 to 32 pixels, on twice its size
            const int scale = 256 * 15 * 18 / (6 * 18 + 26 * hit + 1);
            u16 *matrix = &SPRITES[16 * (27 + i) + 3];
            matrix[0] = matrix[12] = scale; matrix[4] = matrix[8] = 0;
            n = sprite(n, cx - 32, cy - 32, 0x0300, 0x8000 | (27 + i) << 9, x->part[3]);
        }
        if (hit < 30)
            for (int k = 0; k < 7; ++k) {
                const int w = (k + i) % 7, side = i & 1 ? -way[w][0] : way[w][0];
                n = sprite(n, cx - 4 + side * hit / 30, cy - 4 + way[w][1] * hit / 30 + 62 * hit * hit / 900, 0, 0, x->part[4] + (hit >> 3));
            }
    }
    SPRITE_COUNT = x->listed = n;
}

// First thing after a picture: our drawings, colours and the light of the whole screen for the next.
static void fx_light(void) {
    Effect *x = &S.fx;
    if (x->film) { film_light(S.frame - x->started); return; }
    const int t = S.frame - x->started, f = t - STRIKE, left = LENGTH - t;
    fx_blend(16);                                               // our sprites are light on top of what is there
    const u32 *pictures = RAIGEKI->pictures;
    if (t == 0 || t == 1) {
        send(sprite_tiles(x->part[3]), pictures + 8 + DRAWINGS * 96 * 8, 128);
        send(sprite_tiles(x->part[4]), pictures + 8 + DRAWINGS * 96 * 8 + 128, 32);
    }
    if (f == -1) fx_sound(RAIGEKI->sound, RAIGEKI->sound_end);
    if (f < 0 ? t <= 1 : f % 3 == 0)
        for (int k = 0; k < 3; ++k) send(sprite_tiles(x->part[k]), pictures + 8 + ((x->started + (f < 0 ? 0 : f / 3)) * 7 % DRAWINGS * 96 + 32 * k) * 8, 256);
    fx_colours(x->rows[0], (const u16 *)pictures, least(16, left * 16 / 12), 0);      // the lightning fades with the dark
}

// An effect's routine is called, once a step, until it says that it is done; and again for each monster it destroys.
static int fx_first_call(const void *who) {
    const int same = S.fx.last == who && S.frame - S.fx.last_call < SAME_CARD;
    S.fx.last = who;
    S.fx.last_call = S.frame;
    return !same && !S.fx.on && R8(0x0201AA44) == CALL_AGAIN;   // cards that ask for something return with a later step
}

// Not 0 = the effect has to wait. B ends the animation.
u32 raigeki(const u8 *effect) {
    if (S.magic != MAGIC || effect[4] & 4) return 0;            // negated
    if (fx_first_call(RAIGEKI)) return raigeki_start(effect[2] & 1);
    return S.fx.on;
}

u32 film_step(const u8 *effect, u32 routine) {
    if (S.magic != MAGIC || effect[4] & 4 || !FILMS) return 0;
    const u32 card = ((const u16 *)0x08099A64)[*(const u16 *)effect];
    const Entry *e = (const Entry *)FILMS;
    while (e->routine && (e->routine != routine || (e->card && e->card != card))) ++e;
    if (!e->routine) return 0;
    if (fx_first_call(e)) return film_start(e, effect);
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
        if (!S.on_duel || (int)(S.frame - S.fx.started) >= (S.fx.film ? ((const Film *)S.fx.film)->length : LENGTH) || (KEYS_NEW & 2 && (int)(S.frame - S.fx.started) > 2)) fx_end();
        else fx_light();
    }
    if (was && !S.on_duel) give_back();
    if (S.on_duel) colour_sprites();
    music();
}

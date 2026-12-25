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
#include "effect_state.h"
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

// ---- card animations: this game's addresses for animations.h

#define RAIGEKI_AT 0x08DD0020
#define FILMS_AT 0x08DD002C
#define SPRITE_COUNT R8(0x0300069C)
#define KEYS_NEW R16(0x03000046)
#define SCROLL (*(volatile short *)0x030046A4)                  // of the field, in pixels
#define ZONE(p, z) ((const u16 *)(0x0201BFD0 + 0x13C4 * (p) + 0x98 * (z)))
#define CARD_THERE 0x7FFF
#define STEP R8(0x0201AA44)                                     // of the effect that is carried out
#define ID_OF(card) (((const u16 *)0x08099A64)[card])
#define SOUND_BEGINS
#include "animations.h"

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

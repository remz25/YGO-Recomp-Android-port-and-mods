// Each card's own picture on the small cards of a duel, which the game leaves black. The work is done in ../../gba/faces.h, as in the 2004 game;
// here are this game's addresses and the frame of the Convergence Monsters, black and crimson on the small cards too.
// And the animations of the key cards, by ../../gba/animations.h, with what adds their sounds to the game's.
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef unsigned int u32;

enum { CARDS = 1215, SKILLED = 1163, WAR_MAGE = 1207, WITH_COUNTERS = 1211, W = 16, H = 25, COLOURS = 11, FIRST_OURS = 1087, TOON_KINGDOM = 1113, LAST_CONVERGENCE = 1128 };
typedef struct {
    u16 colour[COLOURS];
    u8 count[COLOURS + 3];                                      // how much of the picture each has, 0-255
    u8 pixel[W * H / 2];                                        // 4 bits each, low half first: which of the colours
} Thumb;
#define THUMBS ((const Thumb *)0x08D10000)                      // laid there by make_wwe.py, card 1 first

#define R16(a) (*(volatile u16 *)(a))
#define R8(a) (*(volatile u8 *)(a))
#define FIELD_MAP ((u16 *)0x03001C5C)                           // work copy of the field layer, 32 columns wide
#define FIELD_MAP_ENTRIES (0x1000 / 2)
#define FIELD_TILES 0x06004000
#define SPRITE_TILES 0x06010000
#define SPRITES ((u16 *)0x03004470)                             // work copy of the sprite list
#define FIELD_COLOURS ((u16 *)0x05000000)
#define SPRITE_COLOURS ((u16 *)0x05000200)

enum { FIELD_BLOCKS = 48, SPRITE_FACES = 9, FIRST_ROW = 11, NONE = 0xFF, MAGIC = 0x4158 };       // rows 9 and 10 are the big card's that comes up when a monster is summoned
typedef struct { u16 key, original; u32 used; u8 more, palette; u16 tile; } Face;     // key: card * 2 + sideways, 0 = none
typedef struct { u32 before[32], ours[32]; } Block;                                      // four tiles
typedef struct { u32 before[128], ours[128]; } Big;                                    // sixteen
typedef struct { u32 before[8], ours[8]; } Row;
#include "../../gba/effect_state.h"
#include "looks.h"
#define NOW struct { \
    u16 magic, sprite_card, field_card, on_duel; \
    u32 frame; \
    struct { const s8 *volatile sound; const s8 *sound_end; u32 played[2]; } music;     /* an animation's sound; how much of it went left and right */ \
    u16 mixed[2]; \
    u16 blow, blow_card[2], none;                               /* elements.c: this attack has had its film; the two cards */ \
    u8 block_held[FIELD_BLOCKS], big_held[SPRITE_FACES + 3], field_row_held[16], sprite_row_held[16]; \
    Face field[FIELD_BLOCKS], sprites[SPRITE_FACES]; \
    u16 sprite_colours[SPRITE_FACES][16]; \
}
typedef NOW Now;                                                // stubs.s: sprite_card, field_card
// The first part lies in memory nobody else uses. The rest begins at 0x02030000, where the deck editor has work space: whoever finds something
// else in it than what is on the screen takes no notice of it, and every duel screen that ends forgets the sprites.
typedef struct {
    union { NOW; u8 room[0x02030000 - 0x0202E100]; };
    Block blocks[FIELD_BLOCKS];
    Big bigs[SPRITE_FACES];
    Row field_rows[16], sprite_rows[16];                        // last: the game unpacks single pictures at the beginning
    Effect fx;
} State;
#define S (*(State *)0x0202E100)
_Static_assert(sizeof(Now) <= sizeof S.room && sizeof(State) <= 0x02040000 - 0x0202E100, "memory");

enum { WINDOW = 15, SIDEWAYS = 0x30, FIELD_FACES = 0xB0, SPRITE_FACES_AT = 0x80, ALL_FACES = 6 * 0x40 };  // each colour: upright, two turning, sideways
#define SPRITE_BLOCKS {800, 816, 832, 848, 944, 960, 976, 992, 1008}
// Our tiles for the field are the faces in the act of turning, of all six colours: the game loads them there too, but shows them only as sprites.
// (Behind 723 everything belongs to the message window, which fills up to 942 whatever its size.)
#define TILE_OF(block) (FIELD_FACES + 16 + 0x40 * ((block) >> 3) + 4 * ((block) & 7))
#define BLOCK_OF(tile) block_of((tile) - FIELD_FACES)
#define LIES(tile, first) ((((tile) - (first)) & 0x3F) >= SIDEWAYS)
#define FIELD_CARD S.field_card
#define SPRITE_CARD S.sprite_card
enum { BRIGHT = 21 | 2 << 5 | 5 << 10, DARK = 8 | 2 << 10 };    // crimson; the frame's lines have the colours 7 and 13
#define IS_OURS(card) ((card) >= FIRST_OURS && (card) <= LAST_CONVERGENCE && (card) != TOON_KINGDOM)
#define AROUND(card, f, first) (IS_OURS(card) && is_crimson(FIELD_COLOURS + 16 * (f)->palette) ? ((first) & 0xFFF) | (f)->palette << 12 : (first))
#define TINT(card, row) do { if (IS_OURS(card)) crimson(row); } while (0)
#define SPRITE_ROW tinted_row
#define CLAIMED(i) (S.fx.on && S.fx.claimed >> (i) & 1)
#define BUSY_ROWS if (S.fx.on) busy = 1u << S.fx.rows[0] | 1u << S.fx.rows[1];

static u32 block_of(u32 at) { return at < ALL_FACES && (at & 63) >= 16 && (at & 63) < 48 ? (at >> 6) * 8 + (((at & 63) - 16) >> 2) : NONE; }

static int is_crimson(const u16 *row) { return row[7] == BRIGHT && row[13] == DARK; }
static void crimson(u16 *row) {                                 // the coloured lines of the frame; black, white and grey stay
    for (int i = 1; i < 16; ++i) {
        const int r = row[i] & 31, g = row[i] >> 5 & 31, b = row[i] >> 10 & 31;
        const int most = r > g ? r > b ? r : b : g > b ? g : b, least = r < g ? r < b ? r : b : g < b ? g : b;
        if (most - least > 5) row[i] = 2 * r + 3 * g + b > 70 ? BRIGHT : DARK;
    }
}
#define tinted_row(d, t, from, row, as) do { \
        u16 frame_[16]; \
        for (int i_ = 0; i_ < 16; ++i_) frame_[i_] = (from)[i_]; \
        TINT((t) - THUMBS + 1, frame_); \
        own_row(d, t, frame_, row, as); \
    } while (0)
// Skilled Dark Magician shows his Spell Counters: the pictures behind the last card's are his with one, two and three of them (make_wwe.py).
#define SPELL_COUNTERS ((volatile u8 *)(0x0202DF80 + 33))          // Themed.counters, converge.c
#define PLACE_OF(p, z) ((const int *)(0x0823BD00 + 128 * (p) + 8 * (z)))
static u32 look_at(u32 card, u32 column, u32 line) {
    if (card == SKILLED || card == WAR_MAGE) for (u32 i = 0; i < 10; i++) {
        const int *at = PLACE_OF(i / 5, i % 5);
        if (at[0] >> 3 == (int)(column & 0xFFFF) && at[1] >> 3 == (int)(line & 0xFFFF)) { const u32 n = SPELL_COUNTERS[i]; return n && n < 4 ? WITH_COUNTERS + (card == WAR_MAGE ? 4 : n) : card; }
    }
    return card;
}
#define FACE_CARD(card, column, line) look_at(card, column, line)
#include "../../gba/faces.h"

// ---- card animations: this game's addresses

#define RAIGEKI_AT 0x09000000
#define FILMS_AT 0x0900000C
#define SPRITE_COUNT R8(0x03004870)
#define KEYS_NEW R16(0x03000046)
#define SCROLL (*(volatile short *)0x03004464)                  // of the field, in pixels
#define ZONE(p, z) ((const u16 *)(0x0201900C + 0xD64 * (p) + 0x94 * (z)))
#define CARD_THERE 0x7FF
#define STEP R8(0x02017B20)                                     // of the effect that is carried out
#define ID_OF(card) (((const u16 *)0x08833C80)[(card) & 0x7FF])
#define SOUND_BEGINS S.music.played[0] = S.music.played[1] = 0
#define NOT_NOW (S.on_duel == 2)
#include "../../gba/animations.h"
#include "elements.c"

// The game's mixer has just filled its two rings, left and right, 704 samples each, up to where it says; it takes a whole ring if that is where it was.
void mix_sound(void) {
    if (S.magic != MAGIC) return;
    const s8 *from = S.music.sound;
    for (int side = 0; side < 2; ++side) {
        s8 *const ring = (s8 *)(0x03005314 + 800 * side);
        const u32 now = R16(0x0300530E + 4 * side);
        u32 at = S.mixed[side];
        S.mixed[side] = now;
        if (!from || now > 704 || at > 704) continue;
        const s8 *next = from + S.music.played[side], *const end = S.music.sound_end;
        for (int round = at < now ? 1 : 0; round < 2; ++round, at = 0) {
            const u32 until = round ? now : 704;
            u32 n = until - at;
            if (n > (u32)(end - next)) n = end - next;
            for (s8 *to = ring + at, *stop = to + n; to != stop; ++to) {
                int v = *to + *next++;
                if ((u32)(v + 128) > 255) v = v < 0 ? -128 : 127;
                *to = v;
            }
        }
        S.music.played[side] = next - from;
        if (next >= end && side) S.music.sound = 0;
    }
}

static void clear(void) {
    u32 *p = (u32 *)&S;
    for (u32 i = 0; i < sizeof(Now) / 4; ++i) p[i] = 0;
    S.magic = MAGIC;
}

// The game keeps rarely seen sprites in the tiles we borrow. If one comes up, it gets them back at once and the card is black for a moment.
static void give_way(void) {
    static const u8 tiles[3][4] = {{1, 4, 16, 64}, {2, 4, 8, 32}, {2, 4, 8, 32}};
    for (int i = 0; i < 128; ++i) {
        const u32 shape = SPRITES[4 * i], first = SPRITES[4 * i + 2] & 1023;
        if ((shape & 0x300) == 0x200 || first + 64 <= 800 || shape >> 14 == 3) continue;
        const u32 end = first + (tiles[shape >> 14][SPRITES[4 * i + 1] >> 14] << (shape >> 13 & 1));
        for (int k = 0; k < SPRITE_FACES; ++k) {
            const u32 block = sprite_blocks[k];
            if (!S.big_held[k] || first == block || first >= block + 16 || end <= block) continue;
            for (int j = 0; j < 128; ++j)
                if ((SPRITES[4 * j + 2] & 1023) == block) SPRITES[4 * j + 2] = (SPRITES[4 * j + 2] & ~1023) | S.sprites[k].original;
            release((u32 *)(SPRITE_TILES + 32 * block), &S.big_held[k], S.bigs[k].before, S.bigs[k].ours, 128);
            forget(&S.sprites[k]);
        }
    }
}

// The small backs of the cards have 16 colours of their own, on the field and in the hand. Other colours, and other pictures, if the player chose some: only where
// the game's own still lie, so nothing else can be painted over. The choice is in our block of the save (Block in wwe.c), which lies at 0x0202E000.
static void repaint(u32 *tiles, const u32 *own, const u32 *ours) {  // sixteen tiles, once the game has laid its own there
    for (u32 i = 0; i < 128; i++) if (tiles[i] != own[i]) return;
    for (u32 i = 0; i < 128; i++) tiles[i] = ours[i];
}
static void colour_backs(void) {
    const u32 back = *(volatile u8 *)0x0202E06F;
    if (*(volatile u32 *)0x0202E000 != 0x58455757 || !back || back >= looks->backs) return;
    const u16 *own = (const u16 *)0x089AEE94;
    const Back *b = &looks->back[back];
    for (u32 i = 1; i < 12; i++)
        for (u32 at = 0x05000020; at <= 0x05000200; at += 0x1E0) { volatile u16 *p = (volatile u16 *)at + i; if (((*p ^ own[i]) & 0x7FFF) == 0) *p = b->colour[i]; }
    if (!b->tiles) return;
    for (u32 k = 0; k < 4; k++) {
        repaint((u32 *)(FIELD_TILES + 32 * (112 + 16 * k)), OWN_BACK + 128 * k, b->tiles + 128 * k);
        repaint((u32 *)(SPRITE_TILES + 32 * (64 + 16 * k)), OWN_BACK + 128 * k, b->tiles + 128 * k);
    }
    repaint((u32 *)(FIELD_TILES + 32 * 560), OWN_DECK, b->tiles + 512);
}

void every_frame(void) {                                        // before the game sends sprites and layers to the screen
    if (S.magic != MAGIC) clear();
    ++S.frame;
    const int was = S.on_duel;
    S.on_duel = on_duel_screen() ? 1 : was == 2 && S.fx.on && SCENE == 3 && (R16(0x04000000) & 7) == 2 ? 2 : 0;
    if (was != 1 && S.on_duel == 1) S.fx.on = 0;                         // its memory may have been someone else's
    if (S.fx.on) {
        const int t = S.frame - S.fx.started;
        if (!S.on_duel || t >= (S.fx.film ? ((const Film *)S.fx.film)->length : LENGTH) || (KEYS_NEW & 2 && t > 2)) fx_end();
        else fx_light();
    }
    if (was == 1 && !S.on_duel) give_back();
    if (S.on_duel == 1) { give_way(); colour_sprites(); colour_backs(); }
}

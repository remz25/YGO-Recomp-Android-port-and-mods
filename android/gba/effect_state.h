// What an animation of a card has borrowed and is doing: part of State in hack.c and in ../worldwide/hack/pictures.c. See animations.h.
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

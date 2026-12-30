// Each attack hits with the attribute of the monster that attacks: a film over the card that is hit, in the scene where the game shows the two cards.
// elements.py makes the films and says where they lie; ../gba/animations.h shows them. Included by pictures.c.
#define ELEMENTS ((const Element *)0x09A16000)
typedef struct { u32 film, sound, sound_end; } Element;
#define SCENE R8(0x020182AC)                                    // of the battle: 3 = the cards are there
#define PART R8(0x020182AD)                                     // of that: 0 begins, 1 the numbers, 2 the cards shake, 3 who loses goes, 4 a moment
#define COUNT_OF R8(0x020182AF)
#define KEYS_HELD R16(0x03000044)
#define HURRY (KEYS_HELD & 0x200)                               // L, as the game has it
#define ATTACKS (R16(0x020182C0) >> 15)                         // whose attack: 0 the player's, whose card is on the left, 1 the computer's
#define CARD_STATS ((const u32 *)0x08C00000)
enum { BLOW_HITS = 8, NUMBERS = 30, SHAKING = 30 };

static void blow_start(u32 attacker) {
    const u32 attribute = CARD_STATS[attacker & 0x7FF] >> 29;
    if (!attacker || !attribute) return;
    const Element *e = &ELEMENTS[attribute == 7 ? 0 : attribute - 1];         // the Gods are Divine: light
    const u8 *base = (const u8 *)ELEMENTS, *film = base + e->film;
    Effect *x = &S.fx;
    S.on_duel = 2;                                              // every_frame: the battle scene, no field
    if (!fx_borrow(film, least(FX_PARTS, 2 * ((const Film *)film)->chunks))) return;
    x->dx = (ATTACKS ? 60 : 180) - 128; x->dy = 0;
    x->started = S.frame + 1;
    film_load(0);
    fx_sound((const s8 *)base + e->sound, (const s8 *)base + e->sound_end);
}

// The scene is laid out: the player's card on the left, the computer's on the right, 0 = none.
void blow_cards(u32 left, u32 right) { S.blow_card[0] = left; S.blow_card[1] = right; }

// Before each step of the scene. `flags`: what happens to whom, 0 = nothing. -> not 0: the scene waits
u32 blow(u32 left_atk, u32 right_atk, u32 flags) {
    (void)left_atk; (void)right_atk;
    if (S.magic != MAGIC || SCENE != 3) { S.blow = 0; return 0; }
    const int begins = flags ? PART == 1 && COUNT_OF >= NUMBERS - BLOW_HITS : PART == 0;
    if (begins && !S.blow) { S.blow = 1; blow_start(S.blow_card[ATTACKS]); }
    if (!S.fx.on) return 0;
    if (!flags) return 1;
    if (PART == 2 && COUNT_OF >= SHAKING - 1) {                 // it goes on shaking until the blow is over
        if (HURRY) fx_end(); else COUNT_OF = SHAKING - 2;
    }
    return 0;
}

// After the step. Our drawing waits until now: the step moves a card that shakes, and later than the first line that would tear it.
void blow_drawn(void) {
    if (S.magic == MAGIC && S.fx.on && S.on_duel == 2) film_sprites(S.frame + 1 - S.fx.started);
}

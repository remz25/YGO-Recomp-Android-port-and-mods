// Temporal Reversal, a Normal Trap Card: "When your opponent activates a Spell or Trap Card that would destroy a card on your field: negate that activation, and destroy that card."
// Part of converge.c. Which cards of the game destroy something, and what, was read from their texts and routines; the numbers are the game's IDs.
#define COMPUTER_ANSWERS ((u32 (*)(Entry *))0x08067351)              // the computer looks for an answer to what was just activated
#define COMPUTER_PLAYS ((u32 (*)(Entry *, u32))0x080672AD)           // and this is one: a Set card of its own with that ID
typedef u32 Legal(Entry *, u32);                                    // third column of the effect table: does the card take what lies there? player | zone << 8

static u32 any_monster(u32 p) { u32 n = 0; for (u32 z = 0; z < 5; z++) n |= word_at(p, z) & 0xFFF; return n != 0; }
static u32 chosen_is(Entry *e, u32 p) {                             // the target of the card, + 1, if it is one of player p
    for (u32 i = 0; i < (e->count & 7u) && i < 4; i++) if ((e->target[i] & 1) == p && word_at(p, e->target[i] >> 8) & 0xFFF) return (e->target[i] >> 8) + 1;
    return 0;
}
static u32 dooms(Entry *e, u32 me) {                                // would it destroy a card on the field of `me`? What nobody can know yet does not count.
    u32 n = number_of(e->card), type = STATS[n] >> 20 & 31, id = card_id(n), z;
    if ((e->who & 1) == me || (type != TRAP && type != SPELL)) return 0;
    switch (id) {
    case 0x425: case 0x29F: case 0x426: case 0x42B: return 1;       // Heavy Storm, Harpie's Feather Duster, Gryphon Wing, Final Destiny: this Trap lies there itself
    case 0x14F: case 0x150: case 0x591: case 0x3FE:                 // Dark Hole, Raigeki, Torrential Tribute, Anti Raigeki
    case 0x3EA: case 0x2A8: case 0x2A9: case 0x5FF: case 0x420: case 0x2AD: case 0x3ED:     // Trap Hole, House of Adhesive Tape, Eatgaboon, Destruction Punch, Mirror Force, Widespread Ruin, Two-Pronged Attack
        return any_monster(me);
    case 0x40D: case 0x297: case 0x296: case 0x293: case 0x28F: case 0x28C: case 0x295: case 0x40C: case 0x3E9: {       // those that take a Type, Eternal Rest, Fissure
        Legal *legal = (*(Legal ***)0x08053B90)[6 * effect_of(n) + 2];
        for (z = 0; z < 5; z++) if (word_at(me, z) & 0xFFF && legal(e, me | z << 8)) return 1;
        return 0;
    }
    case 0x294:                                                     // Crush Card: 1500 ATK or more
        for (z = 0; z < 5; z++) if (word_at(me, z) & 0xFFF) { Monster m; monster_with_bonus(me, z, &m); if (m.atk >= 1500) return 1; }
        return 0;
    case 0x4E0:                                                     // Makiu: face-up, less DEF than the chosen monster has ATK
        if (e->count & 7) { Monster his, mine; monster_with_bonus(e->target[0] & 1, e->target[0] >> 8, &his);
            for (z = 0; z < 5; z++) if (face_up(me, z)) { monster_with_bonus(me, z, &mine); if (mine.def < his.atk) return 1; } }
        return 0;
    case 0x51F: return (FIELD_ZONE(me) & 0xFFF) != 0;               // Burning Land
    case 0x437: case 0x446: case 0x46E: case 0x46F: case 0x4BB: case 0x515: case 0x3FF: case 0x5AB: case 0x3AB: case 0x486: case 0x485: case 0x3EC: case 0x4BD:
        return chosen_is(e, me) != 0;                               // Mystical Space Typhoon, Dust Tornado, Gust, Driving Snow, Thousand Knives, Michizure, Tribute to and Offerings to the Doomed, Bell of Destruction, Noblemen, Remove Trap, Mystic Box
    case 0x3F1: z = chosen_is(e, me); return z && (STATS[number_of(word_at(me, z - 1))] >> 20 & 31) == SPELL;       // De-Spell: only a Spell Card
    case 0x2AC: z = chosen_is(e, me); return z && (STATS[number_of(word_at(me, z - 1))] & 511) <= 200;              // Acid Trap Hole: 2000 DEF or less
    }
    return n == TEMPORAL_REVERSAL && any_card(me);                  // and what this card itself takes
}
static u32 reversal_ready(Entry *e, Entry *below, u32 other) { return !(other & 0xFFFF) && below && dooms(below, e->who & 1); }
static u32 reversal(Entry *e, Entry *below) {
    u32 me = e->who & 1, foe = below ? below->who & 1 : 0;
    if (below && foe != me) { order(me << 15 | 0xB0, 1, 0, 0); order(foe << 15 | 0xB1, below->who >> 4 & 63, 1, 0); }     // as Magic Jammer does it: negated, destroyed
    return 0;
}
u32 computer_answers(Entry *e) {
    if (!(e->who & 1) && dooms(e, 1))
        for (u32 z = 5; z < 10; z++) {
            Entry own;
            if (number_of(word_at(1, z)) != TEMPORAL_REVERSAL || face_up(1, z)) continue;
            own.card = word_at(1, z) & 0xFFF; own.who = 1 | z << 4; own.flags = own.count = 0; own.p6 = own.p8 = 0;
            if (activable(&own, (u32)e, 0) && COMPUTER_PLAYS(e, card_id(TEMPORAL_REVERSAL))) return 1;
        }
    return mai_answers(e) || COMPUTER_ANSWERS(e);
}

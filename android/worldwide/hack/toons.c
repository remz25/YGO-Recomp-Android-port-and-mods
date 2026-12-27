// The Toon cards, Pegasus's prizes (../masters.toml): Toon Dark Magician, Toon Table of Contents, Comic Hand, and what Toon Kingdom does since then: it is a Toon World, protects Toons and
// costs cards of the Deck. Part of converge.c, behind mai.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
F(game_toon, 0x10A9C, u32, u32);                                    // by ID: Toon Summoned Skull, Manga Ryu-Ran, Toon Mermaid, Blue-Eyes Toon Dragon
F(game_toon_world, 0x11B98, u32, u32);                              // Toon World lies face-up on this player's side
F(game_direct, 0x57CE8, u32, u32, u32);                             // may attack directly although there are monsters
F(game_other_one, 0x119CC, u32, u32, u32, u32);                    // another one with this ID is active
F(game_breaks, 0x20920, void, u32, u32, u32, u32);                  // player, zone, 1, 1: destroyed, not in battle
F(game_snatches, 0x3EC54, u32, Entry *, u32);                       // Snatch Steal is carried out; stubs.s says that Comic Hand is one
enum { ALLIGATOR = 608, TOON_WORLD = 612, TOON_DRAGON = 801 };                 // make_wwe.py checks the names
enum { TOON_CARD = 0x97, TOON_MONSTER, TOON_SPELL };                // more for `wanted`
typedef struct { u16 turn, card; u8 owed[2], saved[2], mode, stood; } Toons;       // owed: one bit a zone that was protected from an effect, one card of the Deck each; saved: from a battle
#define to_ ((volatile Toons *)0x0202DE80)                          // behind mai.c's
_Static_assert(sizeof(Mai) <= 0x80 && sizeof(Toons) <= 0x20, "toons.c begins there, marik.c 0x20 further on");

static u32 toon_mark(u32 n) { return game_toon((u16)card_id(n)) & 0xFFFF || n == TOON_MAGICIAN; }
static u32 is_toon_card(u32 word) { u32 n = number_of(word); return n - ALLIGATOR <= TOON_WORLD - ALLIGATOR || n == TOON_DRAGON || n == TOON_KINGDOM || n == TOON_MAGICIAN || n == CONTENTS; }
static u32 in_hand_of(u32 p, u32 z) {                               // Comic Hand holds it
    for (u32 k = 0; k < TIES(p, z); k++) if ((TIED_AS(p, z, k) & 0xFF) == 1 && stands(TIED(p, z, k) & 1, TIED(p, z, k) >> 8, COMIC_HAND)) return 1;
    return 0;
}
static u32 toon_at(u32 p, u32 z) { return z < 5 && face_up(p, z) && (toon_mark(number_of(word_at(p, z))) || in_hand_of(p, z)); }
static u32 kingdom(u32 p) { return stands(p, 10, TOON_KINGDOM); }
u32 toon_world(u32 p) { p &= 1; return kingdom(p) || (u16)game_toon_world(p); }
u32 has_toon(u32 p) { p &= 1; for (u32 z = 0; z < 5; z++) if (toon_at(p, z)) return 1; return 0; }
u32 comes_as_toon(u32 id) { return game_toon(id) & 0xFFFF || id == card_id(TOON_MAGICIAN); }        // no attack in the turn it comes
u32 goes_direct(u32 p, u32 z) {
    if ((u16)game_direct(p, z)) return 1;
    p &= 1;
    if (z > 4 || has_toon(!p) || !face_up(p, z) || switched_off(p, z)) return 0;
    return in_hand_of(p, z) ? toon_world(0) || toon_world(1) : stands(p, z, TOON_MAGICIAN) && toon_world(p);
}
u32 toon_target(u32 id) { return game_toon(id) & 0xFFFF || toon_at(1, *(volatile u32 *)0x0201D4DC); }      // the player's Toon must attack a Toon if there is one; the zone chosen
u32 other_world(u32 p, u32 id, u32 z) { return z != 10 && kingdom(p & 1) ? 1 : game_other_one(p, id, z); }      // a Toon World leaves: the Toons go only with the last one

// ---- what Toon Kingdom protects ----
static u32 toon_safe(u32 p, u32 z) { return z < 5 && kingdom(p) && toon_at(p, z); }
static u32 debts(u32 p) { u32 n = to_->saved[p]; for (u32 z = 0; z < 5; z++) n += to_->owed[p] >> z & 1; return n; }
static u32 may_pay(u32 p) { return SIDE(p, N_DECK, u8) > debts(p) + 1; }             // never the last card
static u32 toon_stays(u32 p, u32 z) {                               // it would be destroyed by an effect. Raigeki tries it several times
    if (!toon_safe(p, z)) return 0;
    if (to_->owed[p] >> z & 1) return 1;
    if (!may_pay(p)) return 0;
    to_->owed[p] = to_->owed[p] | 1 << z;
    return 1;
}
// Dark Hole and Raigeki destroy the first monster they find until there is none left: one that has been protected from the effect is not there any more.
static u32 toons_hide(u32 *kept) {                                  // -> which zones, for `show` in gods.c
    u32 which = 0;
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) if (to_->owed[p] >> z & 1 || bk->spared >> (5 * p + z) & 1) {
        kept[5 * p + z] = word_at(p, z); which |= 1 << (5 * p + z);
        *(volatile u32 *)ZONE(p, z) = kept[5 * p + z] & ~0xFFF;
    }
    return which;
}
static void toon_fights(void) {                                     // the result of a battle is worked out, more than once if something changes it
    for (u32 p = 0; p < 2; p++) {
        volatile u8 *f = BATTLE + 8 + 12 * p;
        to_->saved[p] = 0;
        to_->saved[p] = f[0] & 8 && toon_safe(p, battle_zone(p)) && may_pay(p);
        if (to_->saved[p]) f[0] = f[0] & ~8;
    }
}
static void leaves_deck(u32 p, u32 i) { send(p, 0x65, PILE(p, DECK)[i]); }          // out of play

static u32 toon_wanted(u32 me, u32 what, u32 card) {
    u32 n = number_of(card);
    if (what == TOON_CARD) return is_toon_card(card);
    if (what == TOON_MONSTER) return toon_mark(n) && n != TOON_MAGICIAN;
    return (STATS[n] >> 20 & 31) == SPELL && is_toon_card(card) && (n == TOON_KINGDOM ? !(word_at(me, 10) & 0xFFF) : spell_zone(me) >= 0);
}
static int toon_worth(u32 word) {                                   // for the computer, when it searches or has to give one away
    u32 n = number_of(word), world = toon_world(1) || holds(1, TOON_KINGDOM) || holds(1, TOON_WORLD);
    if (n == TOON_KINGDOM) return kingdom(1) || holds(1, TOON_KINGDOM) ? 5 : world ? 150 : 900;
    if (n == TOON_WORLD) return world ? 4 : 850;
    if (n == CONTENTS) return 20;
    if (n == MERMAID && free_zones(1) > 3) return 700;              // she needs no Tribute
    return 100 + (STATS[n] >> 9 & 511);
}

// ---- Toon Dark Magician ----
static u32 toon_discard(u32 p, u32 c) { (void)p; return is_toon_card(c); }
static u32 toon_ready(u32 p, u32 z) {
    return main_phase(p) && stands(p, z, TOON_MAGICIAN) && ma->used[p][z] != (word_at(p, z) & 0xFFF) && from_hand(p, toon_discard) && (possible(p, FROM_DECK, TOON_MONSTER) || (!p && possible(p, SEARCH, TOON_SPELL)));
}
static u32 toon_magic(Entry *e, u32 me, u32 z) {
    u32 i, c, r;
    switch (STEP) {
    case 0x80:
        if (!from_hand(me, toon_discard)) return 0;
        if (stands(me, z, TOON_MAGICIAN)) ma->used[me][z] = word_at(me, z) & 0xFFF;
        list_top();
        if (!me) return message("Select a \"Toon\" card to discard."), 0x6F;
        c = LIST[0];
        for (i = 1; i < LIST_COUNT; i++) if (toon_worth(LIST[i]) < toon_worth(c)) c = LIST[i];
        goto discarded;
    case 0x6F: open_list(0, -1, 0, 0); from_hand(0, toon_discard); return 0x6E;
    case 0x6E:
        c = chosen_card();
    discarded:
        if ((i = hand_index(me, c)) == 99) return 0;
        throw_away(me, i, 0, 1);
        return 0x6D;
    case 0x6D:
        i = possible(me, FROM_DECK, TOON_MONSTER) != 0;
        r = !me && possible(me, SEARCH, TOON_SPELL);
        to_->mode = !i;
        if (!i && !r) return 0;
        if (i && r) return ask("Special Summon a Toon monster? (No: Set a \"Toon\" Spell Card)"), 0x6C;
        STEP = 0x80;
        break;
    case 0x6C: to_->mode = !ANSWER; STEP = 0x80; break;
    case 0x5F:                                                      // it has come to the hand, and goes on to the field face-down
        i = hand_index(me, to_->card);
        c = number_of(to_->card) == TOON_KINGDOM ? 10 : (u32)spell_zone(me);
        if (i != 99 && c < 11) order(me << 15 | 0xC5, to_->card, i << 4 | c, 0);
        return 0;
    }
    ma->choosing = 2;
    r = to_->mode ? choose(e, me, SEARCH, TOON_SPELL, 1, "Select a \"Toon\" Spell Card to Set.", 0) : choose(e, me, FROM_DECK, TOON_MONSTER, 1, "Select a Toon monster to Special Summon.", 0);
    ma->choosing = 0;
    if (to_->mode && r == 0x7C) to_->card = chosen_card() & 0xFFF;
    return to_->mode && !r ? 0x5F : r;
}

// ---- together ----
static u32 toons_idle(void) {
    if (to_->turn != TURN) { to_->turn = TURN; to_->owed[0] = to_->owed[1] = to_->saved[0] = to_->saved[1] = 0; }
    for (u32 p = 0; p < 2; p++) {
        u32 n = debts(p);
        to_->owed[p] = to_->saved[p] = 0;
        if (!n) continue;
        for (u32 i = 0; i < n && i + 1 < SIDE(p, N_DECK, u8); i++) leaves_deck(p, i);
        return 1;
    }
    u32 stood = to_->stood, now = kingdom(0) | kingdom(1) << 1;     // another Field Spell has taken its place: the game breaks no Toons for that
    to_->stood = now;
    for (u32 p = 0; p < 2; p++) if ((stood & ~now) >> p & 1 && !toon_world(p) && field_spell_now()) {
        u32 n = 0;
        for (u32 i = 0; i < 10; i++) if (word_at(i & 1, i >> 1) & 0xFFF && game_toon((u16)card_id(number_of(word_at(i & 1, i >> 1)))) & 0xFFFF) game_breaks(i & 1, i >> 1, 1, 1), n++;
        if (n) return 1;
    }
    if (!toon_world(0) && !toon_world(1))
        for (u32 p = 0; p < 2; p++) for (u32 z = 5; z < 10; z++) if (stands(p, z, COMIC_HAND)) { destroy_card(p, z); return 1; }
    return 0;
}
static u32 toons_effect(Entry *e, u32 me, u32 z, u32 n) {
    u32 r;
    switch (n) {
    case TOON_KINGDOM:
        if (STEP == 0x80) { GAME_FIELD(e, 0); return 0x7F; }
        for (u32 i = 0; i < 3 && i < SIDE(me, N_DECK, u8); i++) leaves_deck(me, i);
        return 0;
    case TOON_MAGICIAN: return toon_magic(e, me, z);
    case CONTENTS:
        ma->choosing = 2;
        r = choose(e, me, SEARCH, TOON_CARD, 1, "Select a \"Toon\" card to add to your hand.", 0);
        ma->choosing = 0;
        return r;
    case COMIC_HAND: return game_snatches(e, 0);
    }
    return 0;
}
static u32 toons_condition(Entry *e) {
    u32 me = e->who & 1;
    switch (number_of(e->card)) {
    case TOON_MAGICIAN: return toon_ready(me, e->who >> 4 & 63);
    case CONTENTS: return possible(me, SEARCH, TOON_CARD) != 0;
    case COMIC_HAND: return toon_world(me) && free_zones(me) > 0;
    }
    return 1;
}

// ---- the computer ----
static u32 comic_worth(void) {                                      // the player's monster it would take
    int most = -1, own = strongest(1); Monster m;
    for (u32 z = 0; z < 5; z++) if (face_up(0, z) && !toon_safe(0, z) && !is_god(word_at(0, z))) { monster_with_bonus(0, z, &m); if (m.atk > most) most = m.atk; }
    return most >= 1500 && (most >= own || !has_toon(0));
}
static u32 toons_spell(void) {
    u32 world = toon_world(1), n = marik_spell();
    if (n) return n;
    if (holds(1, CONTENTS) && possible(1, SEARCH, TOON_CARD) && SIDE(1, N_DECK, u8) > 8) return CONTENTS;
    if (holds(1, TOON_KINGDOM) && !kingdom(1) && SIDE(1, N_DECK, u8) > 12) return TOON_KINGDOM;
    if (holds(1, TOON_WORLD) && !world && spell_zone(1) >= 0 && SIDE(1, 0, u16) > 2500) return TOON_WORLD;
    if (holds(1, COMIC_HAND) && world && spell_zone(1) >= 0 && free_zones(1) > 0 && comic_worth()) return COMIC_HAND;
    return 0;
}
static u32 toons_plan(void) {                                       // -> the zone of the Toon Dark Magician that acts, 5: none
    u32 z = 0;
    while (z < 5 && !(stands(1, z, TOON_MAGICIAN) && toon_world(1) && toon_ready(1, z))) z++;
    return z;
}

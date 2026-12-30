// The Dark Magician's cards, Arkana's prizes (../masters.toml): Dark Magician of Chaos, Dedication through Light and Darkness, Magician's Circle, Skilled Dark Magician,
// Dark Magical Circle. Part of converge.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
F(game_count, 0x11BFC, int, u32, u32);
F(game_wants, 0x66E9C, u32, Entry *, u32);
F(draw_zone, 0x73C20, void, u32, u32);
enum { BY_BATTLE = 1, MAGE = 0x90, CURTAIN = 262, KNIVES = 324 };    // MAGE: more for `wanted`
#define COPY(p) (BATTLE + 0x20 + 0x94 * (p))                        // of the fighter's zone, good after the monster has gone
#define CHAIN_LENGTH (*(volatile u16 *)(0x02017740 + 0x3C0))
#define CHAIN_ENTRY(i) ((Entry *)(0x02017740 + 0x280) + (i))

_Static_assert(__builtin_offsetof(Themed, counters) == 33, "pictures.c: SPELL_COUNTERS");
static u32 is_magician(u32 word) { return number_of(word) - 789 < 3; }             // each of his pictures has a number of its own
static u32 is_mage(u32 word) {                                      // for Magician's Circle, out of the Deck
    u32 s = STATS[number_of(word)];
    return (s >> 20 & 31) == SPELLCASTER && (s >> 9 & 511) <= 200 && (s >> 18 & 3) < 2 && !(u16)no_special(number_of(word));
}
static u32 names_him(u32 word) {                                    // the Dark Magician, or a Spell or Trap Card with his name in its text; make_wwe.py checks the list
    u32 n = number_of(word);
    return is_magician(n) || n == CURTAIN || n == KNIVES || n == DEDICATION || n == DARK_CIRCLE;
}

// ---- out of the hand, the Deck or the Graveyard ----
static u32 is_white_dragon(u32 word), is_old_one(u32 word);         // kaiba.c
static u32 called_one(u32 word, u32 what) {                         // what: 0 Dark Magician, 1 Dark Magician of Chaos; only out of the hand: 2 Blue-Eyes White Dragon, 3 for Ancient Rules
    return what == 3 ? is_old_one(word) : what == 2 ? is_white_dragon(word) : what ? number_of(word) == CHAOS_MAGICIAN : is_magician(word);
}
static u32 gather_called(u32 me, u32 what) {                        // the computer takes the first: what lies in its hand is of the least use there
    static const u16 at[3] = {IN_HAND, DECK, GRAVE}; static const u8 many[3] = {N_HAND, N_DECK, N_GRAVE}, sort[3] = {1, 2, 4};
    u32 n = 0;
    for (u32 k = 0; k < (what == 7 ? 2 : what > 1 && what != 5 ? 1 : 3); k++) for (u32 i = 0; i < SIDE(me, many[k], u8); i++) {
        u32 c = PILE(me, at[k])[i];
        if (what == 7 ? hero_wanted(me, 0xA3, c) : what > 3 ? k != 1 && called_nameless(me, c, what, k == 2, i) : called_one(c, what) && (k < 2 || (u16)may_revive(me, i))) LIST_KIND[n] = sort[k], LIST[n++] = c;
    }
    if (me && what > 2) for (u32 i = 1; i < n; i++) if (original_atk(LIST[i]) > original_atk(LIST[0])) { u32 c = LIST[0], t = LIST_KIND[0]; LIST[0] = LIST[i]; LIST[i] = c; LIST_KIND[0] = LIST_KIND[i]; LIST_KIND[i] = t; }
    return LIST_COUNT = n;
}
static u32 call_forth(Entry *e, u32 me, u32 what) {
    u32 c, from;
    switch (STEP) {
    case 0x80:
        list_top();
        if (!(u16)may_summon(me) || free_zones(me) <= 0 || !gather_called(me, what)) return 0;
        if (me || LIST_COUNT == 1) goto take;
        message(what > 1 ? "Select a monster to Special Summon." : what ? "Select a \"Dark Magician of Chaos\"." : "Select a \"Dark Magician\" to Special Summon.");
        return 0x7F;
    case 0x7F: open_list(me, -1, 0, 0); gather_called(me, what); return 0x7E;
    case 0x7E:
    take:
        c = chosen_card(); from = LIST_KIND[LIST_AT + (LIST_LINE & 3)];
        e->target[0] = c; e->target[1] = c >> 16; e->target[2] = from;
        send(me, from == 1 ? 0xC2 : from == 2 ? 0x65 : 0xD3, c);
        return 0x7D;
    case 0x7D:
        c = e->target[0] | e->target[1] << 16;
        special_summon(me, &c, 1, 0x30);
        if (e->target[2] == 2) send(me, 0x60, 0);                   // shuffle
    }
    return 0;
}

// ---- Dedication and the Skilled Dark Magician: the cost ----
static u32 can_tribute(void) { return active(0, 0x58A) <= 0 && active(1, 0x58A) <= 0; }       // Mask of Restrict
static u32 magician_zone(u32 p) { u32 z = 0; while (z < 5 && !(face_up(p, z) && is_magician(word_at(p, z)))) z++; return z; }
u32 magician_cost(Entry *e) {                                       // column 4 of the effect table
    u32 me = e->who & 1, z = number_of(e->card) == DEDICATION ? magician_zone(me) : e->who >> 4 & 63;
    if (z < 5) tribute(me, z);
    return 1;
}
static u32 counters_on(u32 p, u32 z) { return stands(p, z, SKILLED) && td->skilled[p][z] == (word_at(p, z) & 0xFFF) ? td->counters[p][z] : 0; }
static u32 skilled_ready(u32 p, u32 z) { return z < 5 && counters_on(p, z) == 3 && can_tribute() && (u16)may_summon(p) && gather_called(p, 0); }

// ---- Spell Counters ----
static void spell_begins(u32 card, int by) {                        // whoever stands there now gets one when the chain is over
    if ((STATS[number_of(card)] >> 20 & 31) != SPELL) return;
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) if (stands(p, z, SKILLED)) td->pending[p][z] = td->pending[p][z] + by;
}
static u32 holder(u32 p, u32 z) { return stands(p, z, SKILLED) || stands(p, z, WAR_MAGE); }
static void counters_idle(void) {
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) {
        u32 has = td->skilled[p][z], n = td->counters[p][z] + td->pending[p][z];
        if (has && (!face_up(p, z) || (word_at(p, z) & 0xFFF) != has)) {               // gone, turned over, or it has changed sides
            for (u32 i = 0; i < 5; i++) if (!word_at(p, z) || (word_at(p, z) & 0xFFF) != has)
                if (holder(!p, i) && (word_at(!p, i) & 0xFFF) == has && !td->skilled[!p][i]) { td->skilled[!p][i] = has; td->counters[!p][i] = n > 3 ? 3 : n; draw_zone(!p, i); break; }
            td->skilled[p][z] = 0; td->counters[p][z] = td->pending[p][z] = 0;
        } else if (td->pending[p][z]) {
            td->pending[p][z] = 0;
            if (n > 3) n = 3;
            if (stands(p, z, SKILLED) && n != td->counters[p][z]) td->skilled[p][z] = word_at(p, z) & 0xFFF, td->counters[p][z] = n, draw_zone(p, z);
        }
    }
}

// ---- what happens around them ----
static void magician_order(u32 what, u32 a) {                       // every command of the duel, from seen_order
    sun_order(what, a);
    if ((what & 0x7FFF) == 0x72) spell_begins(a, 1);
    if ((what & 0x7FFF) == 0xB0 && CHAIN_LENGTH > 1) spell_begins(CHAIN_ENTRY(CHAIN_LENGTH - 2)->card, -1);         // its activation is negated
}
static void magician_arrival(u32 p, u32 z, u32 word, u32 how) {
    td->skilled[p][z] = 0; td->counters[p][z] = td->pending[p][z] = 0; td->fresh[p][z] = 0;
    if (how != 5 && how != 7) return;
    if (number_of(word) == CHAOS_MAGICIAN) td->fresh[p][z] = word;
    if (is_magician(word) && td->banished[p] != TURN + 1 && any_card(!p))
        for (u32 i = 5; i < 10; i++) if (stands(p, i, DARK_CIRCLE)) { queue_trigger((word_at(p, i) & 0xFFF) | i << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0); break; }
}
static u32 magician_idle(void) {
    counters_idle();
    if (td->fresh_turn != TURN) { td->fresh_turn = TURN; if (phase_now() < 2) for (u32 i = 0; i < 10; i++) td->fresh[0][i] = 0; }
    if (phase_now() == 5) for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) {
        u32 c = td->fresh[p][z];
        td->fresh[p][z] = 0;
        if (c && stands(p, z, CHAOS_MAGICIAN) && (word_at(p, z) & 0xFFF) == c && possible(p, TO_HAND, SPELL)) { queue_trigger(c | z << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0); return 1; }
    }
    return 0;
}
// A card is about to leave the field for the Graveyard: not there, but out of play? Asked where the game asks for Banisher of the Light (stubs.s).
u32 stays_out(u32 p, u32 z, u32 how) {
    p &= 1;
    if (z > 4) return 0;
    if (how != BY_BATTLE) return stands(p, z, CHAOS_MAGICIAN);
    u32 mine = number_of(*(volatile u32 *)COPY(p)) == CHAOS_MAGICIAN && !(COPY(p)[0x91] & 8), his = number_of(*(volatile u32 *)COPY(!p)) == CHAOS_MAGICIAN && !(COPY(!p)[0x91] & 8);
    if (mine || his) monster_destroyed(p);
    return mine || his;
}
void to_elsewhere(u32 command, u32 z, u32 b) {                       // to the hand or the Deck
    u32 p = command >> 15 & 1;
    if (z < 5 && stands(p, z, CHAOS_MAGICIAN)) order(p << 15 | 0x7A, z, 1, 0); else order(command, z, b, 0);
}

// ---- the effects ----
static u32 circle_target(Entry *e, u32 x) { td->banished[e->who & 1] = TURN + 1; return banish_target(e, x); }
static u32 dark_circle(Entry *e, u32 me, u32 z) {
    static const char text[] = "Your top 3 cards. Add a card about \"Dark Magician\" to your hand?";
    u32 n = SIDE(me, N_DECK, u8), c;
    if (e->who >> 10 == 0x22) {                                     // he has come
        if (!stands(me, z, DARK_CIRCLE) || td->banished[me] == TURN + 1) return 0;
        if (!me && STEP == 0x7F && KEYS_NEW & B) return sound(2), 0;
        return STEP == 0x60 ? 0 : point(e, me, theirs(me, ALL_CARDS), 1, circle_target, "Select a card to remove from play. (B: none)", 0);
    }
    if (n > 3) n = 3;
    switch (STEP) {
    case 0x80:
        if (!n || td->looked[me] == TURN + 1) return 0;
        td->looked[me] = TURN + 1; list_top();
        if (me) { for (u32 i = 0; i < n; i++) if (names_him(TOP_OF_DECK(me, i))) { LIST[0] = TOP_OF_DECK(me, i); goto take; } return 0; }
        message(text);
        return 0x7F;
    case 0x7F:
        open_list(0, -1, 0, 0);
        for (u32 i = 0; i < n; i++) LIST[i] = TOP_OF_DECK(0, i), LIST_KIND[i] = 2;
        LIST_COUNT = n;
        return 0x7E;
    case 0x7E:
        c = chosen_card(); e->target[0] = c;
        if (!names_him(c)) { ask("This card stays in your Deck. Look at the 3 cards again?"); return 0x7C; }
        ask("Add this card to your hand?");
        return 0x7D;
    case 0x7D:
        if (!ANSWER) return 0;
        LIST[0] = e->target[0]; list_top();
    take:
        c = LIST[0];
        grave_to_hand(me, c & 0xFFF);
        show_deck_card(me, card_id(number_of(c)));
        return 0;
    case 0x7C:
        if (ANSWER) { list_top(); message(text); return 0x7F; }
    }
    return 0;
}
static u32 magician_effect(Entry *e, u32 me, u32 z, u32 n) {
    switch (n) {
    case CHAOS_MAGICIAN: {
        static const char pick[] = "Select a Spell Card to add to your hand.";
        if (STEP == 0x80 && !me) { if (!possible(me, TO_HAND, SPELL)) return 0; ask("Dark Magician of Chaos: add a Spell Card from your Graveyard to your hand?"); return 0x78; }
        if (STEP == 0x78) { if (!ANSWER) return 0; list_top(); e->target[3] = 0; message(pick); return 0x7F; }
        return choose(e, me, TO_HAND, SPELL, 1, pick, 0);
    }
    case DEDICATION: return call_forth(e, me, 1);
    case SKILLED: return call_forth(e, me, 0);
    case DARK_CIRCLE: return dark_circle(e, me, z);
    case MAGICIANS_CIRCLE: {                                        // each player, its owner first
        u32 second = STEP == 0x80 ? 0 : e->target[2];
        if (STEP == 0x80) e->target[2] = 0;
        if (STEP == 0x70) { STEP = 0x80; second = e->target[2] = 1; }
        u32 r = choose(e, second ? 1 - me : me, FROM_DECK, MAGE, 1, "Select a Spellcaster to Special Summon.", 0);
        return r || second ? r : 0x70;
    }
    }
    return 0;
}
static u32 magician_condition(Entry *e, u32 other) {
    u32 me = e->who & 1, p = e->p6 & 1, z = e->p6 >> 8;
    switch (number_of(e->card)) {
    case DEDICATION: return magician_zone(me) < 5 && can_tribute() && (u16)may_summon(me) && gather_called(me, 1);
    case SKILLED: return skilled_ready(me, e->who >> 4 & 63);
    case MAGICIANS_CIRCLE:                                           // 0x10: an attack is declared
        return !(other & 0xFFFF) && e->who >> 10 == 0x10 && z < 5 && (kind_now(p, z) & 31) == SPELLCASTER && possible(me, FROM_DECK, MAGE);
    }
    return 1;
}
static u32 skilled_plan(void) {                                     // the computer
    for (u32 z = 0; z < 5; z++) if (skilled_ready(1, z)) { cv->entry = word_at(1, z) & 0xFFF; cv->zone[0] = z; return 1; }
    return 0;
}
// The Spells it plays before all else: the Circle, so that it lies there when he comes; Thousand Knives before he is Tributed for Dedication.
static u32 magician_spell(void) {
    u32 z = 5;
    while (z < 10 && !stands(1, z, DARK_CIRCLE)) z++;
    if (z > 9 && holds(1, DARK_CIRCLE)) return DARK_CIRCLE;
    if (holds(1, ANCIENT_RULES) && (u16)may_summon(1) && free_zones(1) > 0 && gather_called(1, 3)) return ANCIENT_RULES;      // kaiba.c
    if (holds(1, FLUTE) && (u16)may_summon(1) && free_zones(1) > 0 && lord_there() && gather_called(1, 4)) return FLUTE;      // nameless.c
    if (blast_wanted()) return INFERNO;                             // joey.c
    { u32 n = mai_spell(); if (n) return n; }
    if (magician_zone(1) > 4) return 0;
    if (holds(1, KNIVES) && free_zones(0) < 5) return KNIVES;
    return holds(1, DEDICATION) && can_tribute() && gather_called(1, 1) ? DEDICATION : 0;
}
// An attack is declared and this Set card of the computer's can be activated: does it want to?
u32 computer_wants(Entry *e, u32 b) { return number_of(e->card) == MAGICIANS_CIRCLE || (number_of(e->card) == ICARUS && icarus_worth()) || game_wants(e, b); }

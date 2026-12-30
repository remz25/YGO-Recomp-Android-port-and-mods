// The Harpie cards, Mai's prizes (../masters.toml): Harpie Queen, Harpies' Hunting Ground, Icarus Attack, Harpie Channeler, Hysteric Sign, Harpie Dancer, Harpie's Feather Storm,
// Harpie's Feather Rest. Part of converge.c, behind joey.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
F(throw_away, 0x22A8C, void, u32, u32, u32, u32);                   // player, place in the hand: to the Graveyard, as Thunder Dragon goes
#define GAME_FIELD ((u32 (*)(Entry *, u32))0x0803971D)               // a Field Spell Card is carried out
enum { BROTHER = 675, PET_DRAGON = 680, DUSTER, HARPIE, CYBER_HARPIE, SISTERS, CYBER_SHIELD = 317, EGOTIST = 909, DUST_TORNADO = 327, GRAVITY_BIND = 0x52B };       // make_wwe.py checks the names
enum { DECK_HARPIE = 0x93, HARPIE_CARD, LOST_HARPIE, EGOTIST_ };     // more for `wanted`: out of the Deck, but no Channeler; any card with that name; for the way back; Elegant Egotist
typedef struct {
    u16 turn, still[2][5], used[2][5];                              // still: silenced by Feather Storm; used: Dancer and Channeler, once per turn. The card that stands there
    u16 taken[3], sent[2], signed_[2], offered; u8 signs_in_grave[2], signs, defends, choosing, dances, asking;       // Hysteric Sign: the turn + 1 it went to the Graveyard in, one of its effects was used in
} Mai;
#define ma ((volatile Mai *)0x0202DE00)                             // free: progress.h ends before it, gods.c begins at 0x0202DF00
_Static_assert(sizeof(Mai) <= 0x100 && __builtin_offsetof(Mai, defends) == 0x3D, "size; stubs.s");
F(game_position, 0x66048, u32, u32, u32);                           // the computer chooses: 0 Attack, 1 Defense
u32 position(u32 card, u32 b) { return ma->defends ? 1 : game_position(card, b); }

static u32 is_harpie_card(u32 word) {                               // "Harpie" is in its name; make_wwe.py checks the list
    u32 n = number_of(word);
    return n == BROTHER || n - PET_DRAGON <= SISTERS - PET_DRAGON || n == QUEEN || n == HUNTING || n == CHANNELER || n == DANCER || n == FEATHERS || n == FEATHER_REST;
}
static u32 is_harpie(u32 word) { return is_harpie_card(word) && (STATS[number_of(word)] >> 20 & 31) <= REPTILE; }
static u32 new_lady(u32 word) { u32 n = number_of(word); return n == QUEEN || n == CHANNELER || n == DANCER; }      // named Harpie Lady on the field
static u32 is_lady(u32 word) { return number_of(word) == HARPIE || number_of(word) == CYBER_HARPIE || new_lady(word); }
static u32 has_harpie(u32 p) { for (u32 z = 0; z < 5; z++) if (face_up(p, z) && is_harpie(word_at(p, z))) return 1; return 0; }
static u32 winged(u32 p, u32 z) { return (kind_now(p, z) & 31) == WINGED_BEAST; }
static u32 backs(u32 p) { u32 n = 0; for (u32 z = 5; z < 11; z++) n += (word_at(p, z) & 0xFFF) != 0; return n; }
static u32 main_phase(u32 p) { return my_turn(p) && (phase_now() == 2 || phase_now() == 4); }
static u32 field_on(u32 number) { return field_spell_now() == card_id(number); }

static u32 mai_wanted(u32 me, u32 what, u32 place, u32 card) {
    u32 n = number_of(card);
    switch (what) {
    case DECK_HARPIE: return is_harpie(card) && n != CHANNELER && !(u16)no_special(n);
    case HARPIE_CARD: return is_harpie_card(card) && n != ma->taken[0] && n != ma->taken[1] && n != ma->taken[2];
    case LOST_HARPIE: return is_harpie(card);
    }
    return n == EGOTIST;
    (void)me; (void)place;
}
static int harpie_worth(u32 word) {                                 // for the computer, when it searches or has to give one away
    static const u8 order_[] = {QUEEN - 1175, CHANNELER - 1175, HUNTING - 1175, DANCER - 1175};
    u32 n = number_of(word);
    if (n == HUNTING && (field_on(HUNTING) || holds(1, HUNTING))) return 0;
    for (u32 i = 0; i < 4; i++) if (n == order_[i] + 1175u) return 900 - 10 * i;
    return n == SIGN ? 1 : n == FEATHER_REST ? 2 : n == DUSTER ? 850 : n == FEATHERS ? 700 : 100 + (STATS[n] >> 9 & 511);
}
// The game counts the Harpie Ladies of both sides for Elegant Egotist and Harpie's Pet Dragon.
u32 ladies(u32 p, u32 id) {
    u32 n = active(p, id);
    for (u32 z = 0; z < 5; z++) n += face_up(p, z) && new_lady(word_at(p, z));
    return n;
}
static u32 shield_bonus(u32 p, u32 z) {                             // Cyber Shield on one of them: the game gives it to its own Harpies only
    u32 n = 0;
    if (new_lady(word_at(p, z))) for (u32 k = 0; k < TIES(p, z); k++) if ((TIED_AS(p, z, k) & 0xFF) == 1 && stands(TIED(p, z, k) & 1, TIED(p, z, k) >> 8, CYBER_SHIELD)) n += 500;
    return n;
}
static u32 heavy(u32 p, u32 z) {                                    // the Channeler beside a Dragon is of Level 7: under Gravity Bind no attack
    if (!stands(p, z, CHANNELER) || (active(0, GRAVITY_BIND) <= 0 && active(1, GRAVITY_BIND) <= 0)) return 0;
    return others(p, DRAGON, 5) != 0;
}
static u32 high_harpie(u32 p) {                                     // of Level 5 or more
    for (u32 z = 0; z < 5; z++) if (face_up(p, z) && is_harpie(word_at(p, z)) && ((STATS[number_of(word_at(p, z))] >> 25 & 15) > 4 || (stands(p, z, CHANNELER) && others(p, DRAGON, 5)))) return 1;
    return 0;
}
u32 hand_way(u32 x, u32 id) { return id != 0x1A8 && id != card_id(QUEEN); (void)x; }        // a monster is activated in the hand. 0: discarded for its effect, as Thunder Dragon

static u32 searching(void) { return ma->choosing; }

// ---- a hand of cards to choose from ----
static u32 from_hand(u32 p, u32 (*fits_)(u32, u32)) {
    u32 n = 0;
    for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) { u32 c = PILE(p, IN_HAND)[i]; if (fits_(p, c)) LIST_KIND[n] = 1, LIST[n++] = c; }
    return LIST_COUNT = n;
}
static u32 hand_index(u32 p, u32 word) { for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) if ((PILE(p, IN_HAND)[i] & 0xFFF) == (word & 0xFFF)) return i; return 99; }
static u32 discardable(u32 p, u32 c) { (void)p; return is_harpie_card(c); }

// ---- Harpies' Hunting Ground ----
static u32 hunts(Entry *e, u32 me) {
    if (STEP == 0x60) return 0;
    if (!me) return point(e, me, (SPELLS_TRAPS << 16 | SPELLS_TRAPS) | MUST, 1, destroy_target, "Select a Spell or Trap Card to destroy.", 0);
    int at = first_place(0, SPELLS_TRAPS);
    if (at < 0) {                                                   // only its own: Hysteric Sign is of use in the Graveyard, and the Ground has done its work
        for (u32 z = 5; z < 10 && at < 0; z++) if (stands(1, z, SIGN)) at = 1 | z << 8;
        if (at < 0 && stands(1, 10, HUNTING)) at = 1 | 10 << 8;
        if (at < 0) at = first_place(1, SPELLS_TRAPS);
        if (at < 0) return 0;
    }
    e->target[0] = at; e->target[1] = word_at(at & 1, at >> 8) & 0xFFF; e->count = (e->count & ~7) | 1;
    destroy_target(e, 0);
    return 0x60;
}
static void mai_arrival(u32 p, u32 z, u32 word, u32 how) {
    ma->used[p][z] = 0; ma->still[p][z] = 0;
    if (ma->defends) { if (ma->defends == 1 + p && how == 7) ZONE(p, z)[6] = ZONE(p, z)[6] | 1; ma->defends = 0; }
    if (p && my_turn(1) && (number_of(word) == CHANNELER || number_of(word) == DANCER)) cv->phase = 0xFF;             // the computer thinks again
    if ((how != 5 && how != 7) || !(is_lady(word) || number_of(word) == SISTERS)) return;
    for (u32 q = 0; q < 2; q++) if (stands(q, 10, HUNTING)) { queue_trigger((word_at(q, 10) & 0xFFF) | 10 << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0); return; }
}

// ---- Icarus Attack ----
static u32 beast_to_give(u32 p) { for (u32 z = 0; z < 5; z++) if (winged(p, z) && (u16)tributable(p, z)) return z; return 5; }
static u32 icarus_takes(u32 me, u32 place, u32 self, u32 first) {   // not itself, and not the same card twice
    u32 p = place & 1, z = place >> 8;
    return z < 11 && word_at(p, z) & 0xFFF && place != (me | self << 8) && place != first && may_point(p, z < 5 ? 0 : z < 10 ? 5 : 10, z < 5 ? z : z < 10 ? z - 5 : 0, ALL_CARDS << 16 | ALL_CARDS);
}
static u32 icarus_targets(u32 me, u32 self) { u32 n = 0; for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 11; z++) n += icarus_takes(me, p | z << 8, self, 0xFFFF); return n; }
static u32 icarus_best(u32 self, u32 first) {                       // the computer: the player's cards, the strongest monster first
    int best = -1; u32 at = 0xFFFF; Monster m;
    for (u32 z = 0; z < 11; z++) if (icarus_takes(1, z << 8, self, first)) {
        int worth = z > 9 ? 1000 : z > 4 ? 1600 : 1500;
        if (z < 5 && face_up(0, z)) monster_with_bonus(0, z, &m), worth = m.atk;
        if (worth > best) best = worth, at = z << 8;
    }
    if (at == 0xFFFF) for (u32 z = 11; z-- > 5;) if (icarus_takes(1, 1 | z << 8, self, first)) at = 1 | z << 8;
    return at;
}
static u32 icarus_strikes(Entry *e, u32 place, u32 word) {
    if (place == 0xFFFF || (word_at(place & 1, place >> 8) & 0xFFF) != word || !word) return 0;
    e->target[0] = place; e->target[1] = word; e->count = (e->count & ~7) | 1;
    destroy_target(e, 0);
    return 1;
}
static u32 icarus(Entry *e, u32 me, u32 self) {
    static const char first[] = "Select a card to destroy.", second[] = "Select another card to destroy.";
    u32 z, place;
    switch (STEP) {
    case 0x80:
        e->target[2] = 0xFFFF; e->target[3] = 0;
        if (beast_to_give(me) > 4 || !can_tribute()) return 0;
        if (!me) return message("Select a Winged Beast to Tribute."), 0x7F;
        { u32 but = 0; for (z = 0; z < 5; z++) if (!winged(1, z)) but |= 1 << z; tribute(1, weakest(1, but)); }
        return 0x7E;
    case 0x7F:
        if (!move_cursor(FACE_UP_MONSTERS)) return 0x7F;
        z = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || !winged(0, z) || !(u16)tributable(0, z)) return sound(3), 0x7F;
        tribute(0, z);
        return 0x7E;
    case 0x7E:
        if (!icarus_targets(me, self)) return 0;
        if (!me) return message(first), 0x7D;
        place = icarus_best(self, 0xFFFF); goto chosen;
    case 0x7D: case 0x7C:
        if (!move_cursor(ALL_CARDS << 16 | ALL_CARDS)) return STEP;
        place = CURSOR[0] | (CURSOR[1] + CURSOR[2]) << 8;
        if (!icarus_takes(0, place, self, STEP == 0x7C ? e->target[2] : 0xFFFF)) return sound(3), STEP;
        if (STEP == 0x7C) goto both;
    chosen:
        e->target[2] = place; e->target[3] = word_at(place & 1, place >> 8) & 0xFFF;
        if (icarus_targets(me, self) < 2) { icarus_strikes(e, place, e->target[3]); return 0; }
        if (!me) return message(second), 0x7C;
        place = icarus_best(self, place);
    both:
        icarus_strikes(e, place, word_at(place & 1, place >> 8) & 0xFFF);
        return 0x7B;
    case 0x7B: icarus_strikes(e, e->target[2], e->target[3]);
    }
    return 0;
}
static u32 icarus_worth(void) {                                     // the computer: two cards of the player's, one of them a monster it would like to see gone
    u32 n = backs(0); int most = 0;
    for (u32 z = 0; z < 5; z++) if (word_at(0, z) & 0xFFF) n++;
    for (u32 z = 0; z < 5; z++) if (winged(1, z)) { Monster m; monster_with_bonus(1, z, &m); if (m.atk > most) most = m.atk; }
    return n > 1 && beast_to_give(1) < 5 && strongest(0) >= most;
}
static u32 set_trap(u32 number, Entry *against) {                   // where the computer has it and may activate it, or 0
    for (u32 z = 5; z < 10; z++) {
        Entry own;
        if (number_of(word_at(1, z)) != number || face_up(1, z) || !(ZONE(1, z)[0x91] & 4) || jinzo()) continue;
        own.card = word_at(1, z) & 0xFFF; own.who = 1 | z << 4; own.flags = own.count = 0; own.p6 = own.p8 = 0;
        if (activable(&own, (u32)against, 0)) return z;
    }
    return 0;
}

// ---- Harpie Channeler ----
static u32 channel_ready(u32 p, u32 z) {
    return main_phase(p) && stands(p, z, CHANNELER) && ma->used[p][z] != (word_at(p, z) & 0xFFF) && from_hand(p, discardable) && possible(p, FROM_DECK, DECK_HARPIE);
}
static u32 channel(Entry *e, u32 me, u32 z) {
    static const char pick[] = "Select a \"Harpie\" monster to Special Summon.";
    u32 i, c, r;
    switch (STEP) {
    case 0x80:
        if (!from_hand(me, discardable) || !possible(me, FROM_DECK, DECK_HARPIE)) return 0;
        if (stands(me, z, CHANNELER)) ma->used[me][z] = word_at(me, z) & 0xFFF;
        list_top();
        if (!me) return message("Select a \"Harpie\" card to discard."), 0x6F;
        from_hand(1, discardable); c = LIST[0];
        for (i = 1; i < LIST_COUNT; i++) if (harpie_worth(LIST[i]) < harpie_worth(c)) c = LIST[i];
        goto discarded;
    case 0x6F: open_list(0, -1, 0, 0); from_hand(0, discardable); return 0x6E;
    case 0x6E:
        c = chosen_card();
    discarded:
        if ((i = hand_index(me, c)) == 99) return 0;
        throw_away(me, i, 0, 1);
        return 0x6D;
    case 0x6D: STEP = 0x80;
    }
    ma->defends = 1 + me; ma->choosing = 1;
    r = choose(e, me, FROM_DECK, DECK_HARPIE, 1, pick, 0);
    ma->choosing = 0;
    if (r != 0x7C && r) ma->defends = 0;
    return r;
}

// ---- Harpie Dancer ----
static u32 is_wind(u32 p, u32 z) { return kind_now(p, z) >> 5 == A_WIND; }
static u32 tributes_for(u32 card) { u32 l = STATS[number_of(card)] >> 25 & 15; return l > 6 ? 2 : l > 4; }
static u32 wind_in_hand(u32 p, u32 c) {                             // may it be Normal Summoned, whether or not that was done in this turn?
    u32 s = STATS[number_of(c)], flags = SIDE(p, 8, u8), r;
    if (s >> 29 != A_WIND || (s >> 20 & 31) > REPTILE || is_god(c)) return 0;
    SIDE(p, 8, u8) = flags & ~0x30;
    r = (u16)game_summonable(p, c);
    SIDE(p, 8, u8) = flags;
    return r && (tributes_for(c) || free_zones(p) > 0);
}
static u32 dance_ready(u32 p, u32 z) {
    if (!main_phase(p) || !stands(p, z, DANCER) || ma->used[p][z] == (word_at(p, z) & 0xFFF)) return 0;
    for (u32 i = 0; i < 5; i++) if (is_wind(p, i)) return 1;
    return 0;
}
static u32 dance_partner(u32 self) {                                // the computer: a weak lady, so that a better one hunts in her place; 5: none
    u32 at = 5; int low = 99999; Monster m;
    if (!field_on(HUNTING) || !backs(0)) return 5;
    for (u32 z = 0; z < 5; z++) if (is_wind(1, z) && is_lady(word_at(1, z)) && !TIES(1, z)) {
        monster_with_bonus(1, z, &m);
        if (z == self) m.atk += 1;                                  // she may dance again when she comes back
        if (m.atk < low) low = m.atk, at = z;
    }
    return at;
}
static u32 dance(Entry *e, u32 me, u32 z) {
    u32 at, c, i; int to;
    switch (STEP) {
    case 0x80:
        if (stands(me, z, DANCER)) ma->used[me][z] = word_at(me, z) & 0xFFF;
        if (!me) return message("Select a WIND monster to return to your hand."), 0x7F;
        if ((at = dance_partner(z)) > 4) return 0;
        goto back;
    case 0x7F:
        if (!move_cursor(FACE_UP_MONSTERS)) return 0x7F;
        at = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || !is_wind(0, at)) return sound(3), 0x7F;
    back:
        e->target[0] = me | at << 8; e->target[1] = word_at(me, at) & 0xFFF; e->count = (e->count & ~7) | 1;
        return_target(e, 0);
        return 0x7E;
    case 0x7E:
        if (!(u16)may_summon(me) || !from_hand(me, wind_in_hand)) return 0;
        if (!me) return ask("Normal Summon 1 WIND monster?"), 0x7D;
        c = 0;
        for (i = 0; i < LIST_COUNT; i++) if (!tributes_for(LIST[i]) && is_lady(LIST[i]) && (!c || original_atk(LIST[i]) > original_atk(c))) c = LIST[i];
        if (!c) return 0;
        goto chosen;
    case 0x7D:
        if (!ANSWER) return 0;
        list_top(); message("Select a WIND monster to Normal Summon.");
        return 0x7C;
    case 0x7C: open_list(0, -1, 0, 0); from_hand(0, wind_in_hand); return 0x7B;
    case 0x7B:
        c = chosen_card();
    chosen:
        e->target[2] = c & 0xFFF; e->target[3] = tributes_for(c);
        goto next;
    case 0x7A:
        if (!move_cursor(MONSTERS)) return 0x7A;
        at = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || !(u16)tributable(0, at)) return sound(3), 0x7A;
        tribute(0, at); e->target[3] = (e->target[3] - 1) | 0x100;
    next:
        if (e->target[3] & 0xFF) return message("Select a monster to Tribute."), 0x7A;
        return 0x79;
    case 0x79:
        i = hand_index(me, e->target[2]); to = free_zone(me);
        if (i == 99 || to < 0) return 0;
        e->target[1] = SIDE(me, 8, u8) & 0x30;
        summon_from_hand(me, i, to, e->target[3] ? 7 : 0, 1);
        return 0x78;
    case 0x78: SIDE(me, 8, u8) = (SIDE(me, 8, u8) & ~0x30) | e->target[1];                 // the turn's own Normal Summon stays as it was
    }
    return 0;
}

// ---- Hysteric Sign ----
static u32 fetch(u32 me, u32 what, const char *question) {           // the one card wanted, out of the Graveyard or the Deck
    u32 deck = possible(me, SEARCH, what), grave = possible(me, TO_HAND, what), c;
    if (STEP == 0x80 && !me && deck && grave && question) return ask(question), 0x7F;
    if (grave && (!deck || me || !question || (STEP == 0x7F && ANSWER))) {
        gather(me, TO_HAND, what); c = LIST[0];
        show_grave_card(me, card_id(number_of(c))); grave_to_hand(me, c & 0xFFF);
    } else if (deck) {
        gather(me, SEARCH, what); c = LIST[0];
        grave_to_hand(me, c & 0xFFF); show_deck_card(me, card_id(number_of(c)));
        send(me, 0x60, 0);
    }
    return 0;
}
static u32 sign(Entry *e, u32 me) {
    u32 r;
    if (e->who >> 10 == 0x1E) {                                     // the End Phase
        if (STEP == 0x80) ma->taken[0] = ma->taken[1] = ma->taken[2] = 0, ma->signed_[me] = TURN + 1;
        ma->choosing = 1;
        r = choose(e, me, SEARCH, HARPIE_CARD, 3, "Select a \"Harpie\" card to add to your hand.", "Add another \"Harpie\" card with a different name?");
        ma->choosing = 0;
        if (r == 0x7C && e->target[3] < 3) ma->taken[e->target[3]] = number_of(chosen_card());
        return r;
    }
    ma->signed_[me] = TURN + 1;
    return fetch(me, EGOTIST_, "Take \"Elegant Egotist\" from your Graveyard? (No: from your Deck)");
}
static void signs_look(void) {                                      // one more in a Graveyard and one less in hands and on the field: it was sent there from one of them
    u32 on = 0;
    for (u32 p = 0; p < 2; p++) {
        for (u32 z = 5; z < 10; z++) on += number_of(word_at(p, z)) == SIGN;
        for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) on += number_of(PILE(p, IN_HAND)[i]) == SIGN;
    }
    for (u32 p = 0; p < 2; p++) {
        u32 n = 0;
        for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += number_of(PILE(p, GRAVE)[i]) == SIGN;
        if (n > ma->signs_in_grave[p] && ma->signs > on) ma->sent[p] = TURN + 1;
        ma->signs_in_grave[p] = n;
    }
    ma->signs = on;
}
static u32 sign_word(u32 p) { for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == SIGN) return PILE(p, GRAVE)[i] & 0xFFF; return 0; }

// ---- Harpie's Feather Storm ----
static u32 with_effect(u32 p, u32 z) { return face_up(p, z) && STATS[number_of(word_at(p, z))] >> 18 & 3 && !is_god(word_at(p, z)) && !switched_off(p, z); }
static u32 storm_hits(u32 p) { u32 n = 0; for (u32 z = 0; z < 5; z++) n += with_effect(!p, z) != 0; return n; }
static u32 storm_ready(u32 p, u32 in_hand) {
    u32 z = 0;
    while (z < 5 && !(winged(p, z) && is_wind(p, z))) z++;
    return z < 5 && storm_hits(p) && (!in_hand || has_harpie(p));
}
static u32 silenced(Entry *e) {                                     // the effect of a monster that the Storm has struck
    u32 p = e->who & 1, z = e->who >> 4 & 63, c = e->card & 0xFFF;
    return z < 5 && c && e->who >> 10 != 0x1E && ma->still[p][z] == c && (word_at(p, z) & 0xFFF) == c && switched_off(p, z);
}
static u32 storm(u32 me) {
    u32 other = 1 - me;
    for (u32 z = 0; z < 5; z++) if (with_effect(other, z)) { ma->still[other][z] = word_at(other, z) & 0xFFF; order(other << 15 | 0xB1, z, 1, 0); }
    return 0;
}
static u32 storm_offer(void) {                                      // the player is asked once for each new state of the computer's monsters
    u32 sum = TURN << 4 | 1, i = holds(0, FEATHERS);
    int to = spell_zone(0);
    if (ma->asking) {                                               // it goes to a free zone and is activated there
        ma->asking = 0;
        if (!ANSWER || !i || to < 0 || !storm_ready(0, 1)) return 0;
        u32 c = PILE(0, IN_HAND)[i - 1] & 0xFFF;
        order(0xC5, c, 0x100 | (i - 1) << 4 | to, 0);            // face-up, its place in the hand, the zone
        queue_trigger(c | to << 16 | 2 << 21, 0);
        return 1;
    }
    if (!my_turn(1) || phase_now() < 2 || phase_now() > 4 || !i || to < 0 || jinzo() || !storm_ready(0, 1)) return 0;
    for (u32 z = 0; z < 5; z++) if (with_effect(1, z)) sum = sum * 31 + (word_at(1, z) & 0xFFF);
    if (ma->offered == (u16)sum) return 0;
    ma->offered = sum;
    ma->asking = 1;
    ask("Activate Harpie's Feather Storm from your hand?");
    return 1;
}

// ---- together ----
static u32 mai_idle(void) {
    if (ma->turn != TURN) {
        if (!TURN) for (u32 i = 0; i < sizeof *ma; i++) ((volatile u8 *)ma)[i] = 0;
        ma->turn = TURN; ma->defends = ma->asking = 0;
        for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) {
            ma->used[p][z] = 0;
            if (ma->still[p][z] && (word_at(p, z) & 0xFFF) == ma->still[p][z] && switched_off(p, z)) order(p << 15 | 0xB1, z, 0, 0);        // the Storm is over
            ma->still[p][z] = 0;
        }
    }
    signs_look();
    if (phase_now() == 5) for (u32 p = 0; p < 2; p++) if (ma->sent[p] == TURN + 1) {
        ma->sent[p] = 0; ma->taken[0] = ma->taken[1] = ma->taken[2] = 0;
        if (ma->signed_[p] == TURN + 1 || !sign_word(p) || !gather(p, SEARCH, HARPIE_CARD)) continue;        // one of its effects per turn, once
        queue_trigger(sign_word(p) | 3 << 21 | 0x1E << 25 | p << 31, 0);
        return 1;
    }
    return storm_offer();
}
static u32 mai_effect(Entry *e, u32 me, u32 z, u32 n) {
    switch (n) {
    case QUEEN:
        for (u32 i = 0; i < SIDE(me, N_DECK, u8); i++) {
            u32 c = PILE(me, DECK)[i];
            if (number_of(c) != HUNTING) continue;
            grave_to_hand(me, c & 0xFFF); show_deck_card(me, card_id(HUNTING)); send(me, 0x60, 0);
            break;
        }
        return 0;
    case HUNTING: return e->who >> 10 == 0x22 ? hunts(e, me) : GAME_FIELD(e, 0);
    case ICARUS: return icarus(e, me, z);
    case CHANNELER: return channel(e, me, z);
    case SIGN: return sign(e, me);
    case DANCER: return dance(e, me, z);
    case FEATHERS: return storm(me);
    case FEATHER_REST: {
        u32 r = STEP == 0x80 && gather(me, TO_HAND, LOST_HARPIE) < 3 ? 0 : choose(e, me, TO_DECK, LOST_HARPIE, 3, "Select 3 \"Harpie\" monsters to return to your Deck.", 0);
        if (!r && e->target[3] == 3) draw_cards(me, high_harpie(me) ? 2 : 1);
        return r;
    }
    }
    return 0;
}
static u32 in_deck(u32 p, u32 number) { for (u32 i = 0; i < SIDE(p, N_DECK, u8); i++) if (number_of(PILE(p, DECK)[i]) == number) return 1; return 0; }
static u32 mai_condition(Entry *e) {
    u32 me = e->who & 1, z = e->who >> 4 & 63;
    switch (number_of(e->card)) {
    case ICARUS: return beast_to_give(me) < 5 && can_tribute() && icarus_targets(me, z) > 2;            // the beast itself is among them
    case CHANNELER: return channel_ready(me, z);
    case DANCER: return dance_ready(me, z);
    case SIGN: return ma->signed_[me] != TURN + 1 && (possible(me, SEARCH, EGOTIST_) || possible(me, TO_HAND, EGOTIST_));
    case FEATHERS: return storm_ready(me, z < 5);
    case FEATHER_REST: return gather(me, TO_HAND, LOST_HARPIE) >= 3;
    }
    return 1;
}
static u32 queen_ready(u32 p) { return main_phase(p) && in_deck(p, HUNTING); }
static u32 mai_acts(u32 n, u32 p, u32 z) { return !p && (n == CHANNELER ? channel_ready(p, z) : dance_ready(p, z)); }
static u32 mai_actions(u32 r) {                                     // the menu of the card under the cursor; the player's
    u32 n = number_of(card_here());
    if (CURSOR[1] == HAND_ROW && ((n == QUEEN && queen_ready(0)) || (n == FEATHERS && main_phase(0) && storm_ready(0, 1) && spell_zone(0) >= 0 && !jinzo()))) r |= 0x41;
    if (phase_now() == 3 && !CURSOR[1] && heavy(0, CURSOR[2])) r &= ~ATTACK;
    return r;
}

// ---- the computer ----
static u32 lady_to_summon(void) {                                   // in the hand, for this turn's Normal Summon
    if (SIDE(1, 8, u8) & 0x10 || free_zones(1) <= 0) return 0;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) if (is_lady(PILE(1, IN_HAND)[i])) return 1;
    return 0;
}
static u32 shows(u32 at) {                                           // it Summons her face-up although it would rather Set her: the Hunting Ground has something to hunt
    return at < SIDE(1, N_HAND, u8) && is_lady(PILE(1, IN_HAND)[at]) && field_on(HUNTING) && backs(0) && SIDE(1, 0, u16) > 2000;
}
static u32 mai_spell(void) {                                        // what it plays before all else
    u32 n = toons_spell(), beasts = 0;
    if (n) return n;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) n += is_harpie(PILE(1, IN_HAND)[i]);
    for (u32 z = 0; z < 5; z++) beasts += winged(1, z);
    if (holds(1, SIGN) && ma->signed_[1] != TURN + 1 && spell_zone(1) >= 0 && possible(1, SEARCH, EGOTIST_) && !holds(1, EGOTIST) && (n || has_harpie(1))) return SIGN;
    if (holds(1, HUNTING) && !field_on(HUNTING) && ((backs(0) && lady_to_summon()) || beasts > 1)) return HUNTING;
    if (holds(1, FEATHER_REST) && gather(1, TO_HAND, LOST_HARPIE) >= 3 && SIDE(1, N_DECK, u8) > 2) return FEATHER_REST;
    return 0;
}
// Dust Tornado: the game wrote only the player's side of it. The computer takes its target as with Mystical Space Typhoon and leaves the second half, a card to Set.
u32 tornado(Entry *e) { return e->who & 1 && STEP < 0x80 ? 0 : ((u32 (*)(Entry *))0x0803F4D9)(e); }
u32 tornado_choice(Entry *e) { return ((u32 (*)(Entry *))(e->who & 1 ? 0x0804B61D : 0x0804B7E5))(e); }
static u32 tornado_worth(void) {                                    // a card that choice takes: Set, or a Spell
    for (u32 z = 5; z <= 10; z++) if ((word_at(0, z) & 0xFFF) && (!face_up(0, z) || (STATS[number_of(word_at(0, z))] >> 20 & 31) == SPELL)) return 1;
    return 0;
}
static u32 mai_plan(void) {                                         // -> what to do in `computer`
    u32 n = marik_plan(), magician = toons_plan();
    if (n) return n;
    if (toon_world(1) && holds(1, MERMAID) && (u16)may_summon(1) && free_zones(1) > 0) return 73;      // the game has her come before it plays its Spells only
    if (magician < 5) { ma->dances = magician; return 71; }
    for (u32 z = 0; z < 5; z++) if (stands(1, z, DANCER) && dance_ready(1, z) && dance_partner(z) < 5) { ma->dances = z; return 71; }
    for (u32 z = 0; z < 5; z++) if (stands(1, z, CHANNELER) && channel_ready(1, z)) { ma->dances = z; return 71; }
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) n += is_harpie(PILE(1, IN_HAND)[i]) != 0;
    if (holds(1, QUEEN) && queen_ready(1) && !field_on(HUNTING) && !holds(1, HUNTING) && (n > 1 || SIDE(1, 8, u8) & 0x10)) return 70;      // another one for the field is left
    if (icarus_worth() && set_trap(ICARUS, 0)) return 72;
    if (phase_now() == 2 && tornado_worth() && set_trap(DUST_TORNADO, 0)) return 82;         // before it attacks; the game's own routine only ever Sets it
    return 0;
}
static void mai_plays(u32 what) {
    u32 i = holds(1, QUEEN), z = ma->dances;
    if (what == 70 && i) { u32 c = PILE(1, IN_HAND)[i - 1] & 0xFFF; throw_away(1, i - 1, 0, 1); queue_trigger(c | 3 << 21 | 1u << 31, 0); }
    if (what == 71 && word_at(1, z) & 0xFFF) queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0);
    if (what == 82 && (z = set_trap(DUST_TORNADO, 0))) { order(0x8007, 0, 0, 0); turn_up(1, z, 0); queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 1 << 21 | 1u << 31, 0); }
    if (what == 72 && (z = set_trap(ICARUS, 0))) { order(0x8007, 0, 0, 0); turn_up(1, z, 0); queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0); }
}
static u32 mai_answers(Entry *e) {                                  // the player has activated something
    u32 z = e->who >> 4 & 63;
    if (e->who & 1) return 0;
    if ((STATS[number_of(e->card)] >> 20 & 31) <= REPTILE && z < 5 && with_effect(0, z) && (word_at(0, z) & 0xFFF) == (e->card & 0xFFF) && set_trap(FEATHERS, e) && COMPUTER_PLAYS(e, card_id(FEATHERS))) return 1;
    return dooms(e, 1) && icarus_worth() && set_trap(ICARUS, e) && COMPUTER_PLAYS(e, card_id(ICARUS));
}

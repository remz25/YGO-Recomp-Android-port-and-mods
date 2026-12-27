// Yami Bakura's prizes (../masters.toml): Dark Spirit's Mastery, Sentence of Doom, Dark Sanctuary, Curse Necrofear, Dark Spirit of Banishment, Dark Spirit of Malice; and Destiny Board, whose
// Spirit Messages the game itself lays in a fixed order, one zone after the other. Part of converge.c, behind marik.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
F(game_step_declared, 0x59578, u32, u32);                           // the step of an attack in which it is declared and answered; the attacker's player
F(game_step_choice, 0x58804, u32, u32);                             // those in which it is chosen
F(game_step_choice_2, 0x59070, u32, u32);
F(game_step_choice_3, 0x594E8, u32, u32);
F(attack_again, 0x582AC, u32, u32);                                 // the monsters are others than before: back to the choice. -> 1: it does
F(from_deck_to, 0x23754, u32, u32, u32, u32);                       // player, ID, zone: face-up
enum { REMOVED = 0xB84, N_REMOVED = 6, GRAVE_ROW = 14 };
enum { BOARD_OR_EIGHT = 0x9D, EIGHT };                              // more for `wanted`: for the Mastery; a Fiend of Level 8 that may come back
#define ATTACK_STEP (DUEL(0x1B14, u32) >> 9 & 255)
#define ATTACK_PART (DUEL(0x1B16, u16) >> 1 & 255)
static const u16 letters[4] = {LETTER_I, LETTER_N, LETTER_A, LETTER_L};             // F is Destiny Board itself

static u32 letter_of(u32 word) { for (u32 i = 0; i < 4; i++) if (number_of(word) == letters[i]) return i; return 4; }
static u32 is_letter(u32 word) { return number_of(word) - LETTER_I < 4; }
u32 message_at(u32 p, u32 z) { return z < 5 && face_up(p, z) && is_letter(word_at(p, z)); }          // a Spirit Message that stands there as a monster
static u32 spoken(u32 p) {                                          // which are there: one bit each, bit 4 Destiny Board
    u32 r = 0;
    for (u32 z = 0; z < 10; z++) if (face_up(p, z)) { u32 w = word_at(p, z); if (is_letter(w)) r |= 1 << letter_of(w); if (z > 4 && number_of(w) == BOARD) r |= 16; }
    return r;
}
u32 all_spoken(u32 p) { p &= 1; return spoken(p) == 31 && active(p, card_id(BOARD)) > 0; }           // F I N A L
static u32 damage_step(void) { return phase_now() == 3 && ATTACK_STEP - 6 < 6; }

static u32 is_eight(u32 word) { u32 s = STATS[number_of(word)]; return (s >> 20 & 31) == FIEND && (s >> 25 & 15) == 8; }
static u32 is_fiend(u32 word) { u32 s = STATS[number_of(word)]; return (s >> 20 & 31) == FIEND && (s >> 18 & 3) != 2; }        // none of the Fusion Deck
static u32 bakura_wanted(u32 me, u32 what, u32 place, u32 card) {
    if (what == EIGHT) return is_eight(card) && (u16)may_revive(me, place);
    return number_of(card) == BOARD || (is_eight(card) && is_fiend(card));
}

// ---- where a message goes ----
static u32 sanctuary(u32 p) { return stands(p, 10, SANCTUARY); }
static u32 as_monster(u32 p) { return sanctuary(p) && free_zones(p) > 0 && (u16)may_summon(p); }
int room_for_letter(u32 p) { int z = spell_zone(p); p &= 1; return z < 0 && as_monster(p) ? 0 : z; }          // the End Phase asks this before Destiny Board does anything
static u32 letter_where(u32 p, u32 i, u32 grave) {                  // 1 Deck, 2 hand, 3 Graveyard, 0 nowhere
    if (in_deck(p, letters[i])) return 1;
    if (holds(p, letters[i])) return 2;
    return grave && count_in(p, letters[i]) ? 3 : 0;
}
static u32 next_letter(u32 p) { u32 on = spoken(p), i = 0; while (i < 4 && (on >> i & 1 || !letter_where(p, i, 0))) i++; return i; }
u32 board_speaks(u32 p, u32 z) { p &= 1; bk->due = 1 + p; bk->letter = 0; return 0; (void)z; }          // the message itself comes when the game has nothing else to do
static u32 whole_card(u32 p, u32 pile, u32 count, u32 number) { for (u32 i = 0; i < SIDE(p, count, u8); i++) if (number_of(PILE(p, pile)[i]) == number) return PILE(p, pile)[i]; return 0; }
static void letter_lies(u32 p, u32 i) {                             // in the Spell & Trap Zone
    u32 from = letter_where(p, i, 0), at; int z = spell_zone(p);
    if (z < 0 || !from) return;
    if (from == 1) { from_deck_to(p, card_id(letters[i]), z); return; }
    if ((at = holds(p, letters[i]))) order(p << 15 | 0xC5, PILE(p, IN_HAND)[at - 1] & 0xFFF, 0x100 | (at - 1) << 4 | z, 0);
}
static void letter_leaves(u32 p, u32 i) {                           // and out of its pile, on the way to the Monster Zone
    static const u16 pile[3] = {DECK, IN_HAND, GRAVE}; static const u8 count_[3] = {N_DECK, N_HAND, N_GRAVE}, how[3] = {0x65, 0xC2, 0xD3};
    u32 from = letter_where(p, i, 1);
    bk->entry = from ? whole_card(p, pile[from - 1], count_[from - 1], letters[i]) : 0;
    if (from) send(p, how[from - 1], bk->entry);
}
static u32 set_falls(void) {                                        // one of them has left: the others go as well. The game itself sees to those in the Spell & Trap Zone only
    for (u32 p = 0; p < 2; p++) {
        u32 now = spoken(p), lost = bk->spelled[p] & ~now, n = 0;
        bk->spelled[p] = now;
        if (!lost || !now) continue;
        for (u32 z = 0; z < 10; z++) if (face_up(p, z) && (is_letter(word_at(p, z)) || (z > 4 && number_of(word_at(p, z)) == BOARD))) { if (z < 5) destroy(p, z); else game_breaks(p, z, 1, 1); n++; }
        bk->spelled[p] = spoken(p);
        if (n) return 1;
    }
    return 0;
}
// The messages of player p are not there while an attack is chosen: they are no targets, and nobody stands in the way.
static u32 letters_hide(u32 p, u32 *kept) {                         // -> which zones, for `show` in gods.c
    u32 which = 0;
    for (u32 z = 0; z < 5; z++) if (message_at(p, z)) { kept[5 * p + z] = word_at(p, z); which |= 1 << (5 * p + z); *(volatile u32 *)ZONE(p, z) = kept[5 * p + z] & ~0xFFF; }
    return which;
}
static u32 without_letters(u32 (*step)(u32), u32 p) { u32 kept[10], which = letters_hide(!(p & 1), kept), r = step(p); show(which, kept); return r; }
u32 step_choice(u32 p) { return without_letters(game_step_choice, p); }
u32 step_choice_2(u32 p) { return without_letters(game_step_choice_2, p); }
u32 step_choice_3(u32 p) { return without_letters(game_step_choice_3, p); }

// ---- the two Dark Spirits ----
enum { BANISHES, ANSWERS };                                         // Dark Spirit of Banishment, of Malice
static u32 spirit(u32 k) { return k ? MALICE : BANISHMENT; }
static u32 spirit_ready(u32 p, u32 k) {
    if (bk->used[p][k] == TURN + 1 || !(u16)may_summon(p) || spent(p, spirit(k))) return 0;
    u32 on = 0; for (u32 z = 0; z < 5; z++) on |= stands(p, z, spirit(k));
    return ((holds(p, spirit(k)) && free_zones(p) > 0) || on) && gather(p, FROM_GRAVE, EIGHT);
}
static void spirit_goes(u32 p, u32 k) {                             // the cost: out of the hand, else off the field
    u32 i = holds(p, spirit(k)), z = 0;
    bk->used[p][k] = TURN + 1; bk->came = 0;
    if (i && free_zones(p) > 0) { throw_away(p, i - 1, 0, 1); return; }
    while (z < 5 && !stands(p, z, spirit(k))) z++;
    if (z < 5) tribute(p, z);
}
static u32 spirit_calls(u32 p, u32 k) {                             // and what it does then
    u32 c = last_in_grave(p, spirit(k));
    if (c) queue_trigger(c | 3 << 21 | 0x22 << 25 | p << 31, 0);
    return c != 0;
}
static u32 came_to(u32 p) { for (u32 z = 0; z < 5; z++) if (bk->came && (word_at(p, z) & 0xFFF) == bk->came) return z; return 5; }
static u32 spirit_effect(Entry *e, u32 me, u32 k) {
    u32 r;
    if (e->who >> 10 == 0x1E) {                                     // a Fiend of Level 8 has gone to the Graveyard: back to the hand
        u32 c = last_in_grave(me, spirit(k));
        if (c) show_grave_card(me, card_id(spirit(k))), grave_to_hand(me, c);
        return 0;
    }
    if (STEP == 0x5E) {
        u32 z = came_to(me);
        if (z < 5) order(me << 15 | 0xB1, z, 1, 0);                 // its effects are negated
        return 0;
    }
    if (me && k == BANISHES && phase_now() == 3) {                  // the computer: it is to stand the attack
        Monster m; u32 a = battle_zone(0), high = 0;
        gather(1, FROM_GRAVE, EIGHT);
        for (u32 i = 0; i < LIST_COUNT; i++) if (original_atk(LIST[i]) > high) high = original_atk(LIST[i]);
        if (STEP == 0x80 && a < 5 && face_up(0, a)) { monster_with_bonus(0, a, &m); if (m.atk > (int)high) ma->defends = 2; }
    }
    r = choose(e, me, FROM_GRAVE, EIGHT, 1, "Select a Level 8 Fiend to Special Summon.", 0);
    if (r == 0x7C) bk->came = chosen_card() & 0xFFF;
    return !r && STEP == 0x7C ? 0x5E : r;
}

// ---- an attack is declared: Dark Sanctuary, then Dark Spirit of Banishment ----
static u32 declared(u32 p) { return without_letters(game_step_declared, p); }
static u32 fought_again(u32 p) { return (u16)without_letters(attack_again, p); }
u32 attack_declared(u32 p) {
    u32 d = !(p & 1), z;
    if (!ATTACK_PART) bk->stage = 0;
    switch (bk->stage) {
    case 0:
        if (!(u16)declared(p)) return 0;
        bk->stage = 1;
        /* fall through */
    case 1:
        bk->stage = 2;
        if (sanctuary(d)) { queue_trigger((word_at(d, 10) & 0xFFF) | 10 << 16 | 2 << 21 | 0x22 << 25 | d << 31, 0); return 0; }
        /* fall through */
    case 2:
        if (fought_again(p)) { bk->stage = 0; return 0; }
        if (!spirit_ready(d, BANISHES) || (d && !banishment_worth())) break;
        bk->stage = 3;
        if (!d) { ask("Send Dark Spirit of Banishment to the Graveyard and let a Level 8 Fiend take the attack?"); return 0; }
        /* fall through */
    case 3:
        if (!d && !ANSWER) break;
        spirit_goes(d, BANISHES);
        bk->stage = 4;
        return 0;
    case 4:
        bk->stage = 5;
        if (spirit_calls(d, BANISHES)) return 0;
        /* fall through */
    case 5:
        if ((z = came_to(d)) < 5) { BATTLE[1] = (BATTLE[1] & ~0xE) | z << 1; BATTLE[0] = BATTLE[0] & ~2; }
        else if (fought_again(p)) { bk->stage = 0; return 0; }
    }
    bk->stage = 0;
    return 1;
}
static u32 coin(u32 me) {
    u32 heads = random() & 1;
    order(me << 15 | 0xE0, 1, heads, 0); order(me << 15 | 0x12, 0, 0, 0);
    return heads;
}
static u32 sanctuary_effect(Entry *e, u32 me) {
    Monster m; u32 a = battle_zone(!me);
    if (e->who >> 10 != 0x22) return GAME_FIELD(e, 0);
    if (STEP == 0x80) {
        if (phase_now() != 3 || !sanctuary(me) || a > 4 || !face_up(!me, a)) return 0;
        bk->heads = coin(me);
        return 0x7F;
    }
    if (!bk->heads || a > 4 || !face_up(!me, a)) return 0;
    monster_with_bonus(!me, a, &m);
    order(me << 15 | 0x37, 0, 0, 0);                                // the attack is negated
    if (m.atk > 1) damage(!me, m.atk / 2);
    return 0;
}

// ---- Curse Necrofear ----
static u32 removed_fiends(u32 p) { u32 n = 0; for (u32 i = 0; i < SIDE(p, N_REMOVED, u8); i++) n += is_fiend(PILE(p, REMOVED)[i]); return n; }
static u32 curse_ready(u32 p) { return main_phase(p) && holds(p, CURSE) && bk->cursed[p] != TURN + 1 && !spent(p, CURSE) && (u16)may_summon(p) && free_zones(p) > 0 && removed_fiends(p) >= 3; }
static void curse_begins(u32 p) { queue_trigger((PILE(p, IN_HAND)[holds(p, CURSE) - 1] & 0xFFF) | 3 << 21 | 0x22 << 25 | p << 31, 0); }
static u32 removed_list(u32 p, Entry *e, u32 n) {                   // without those chosen already
    u32 k = 0;
    for (u32 i = 0; i < SIDE(p, N_REMOVED, u8); i++) {
        u32 c = PILE(p, REMOVED)[i], but = 0;
        for (u32 j = 0; j < n; j++) but |= e->target[j] == (c & 0xFFF);
        if (is_fiend(c) && !but) LIST_KIND[k] = 4, LIST[k++] = c;
    }
    return LIST_COUNT = k;
}
static u32 names_shown(u32 p) {                                     // face-up Spell and Trap Cards with different names
    u32 n = 0;
    for (u32 z = 5; z < 11; z++) if (face_up(p, z)) { u32 again = 0; for (u32 i = 5; i < z; i++) again |= face_up(p, i) && number_of(word_at(p, i)) == number_of(word_at(p, z)); n += !again; }
    return n;
}
static u32 curse_returns(Entry *e, u32 me) {
    static const char pick[] = "Select a card to destroy. (B: stop)";
    u32 c, places = theirs(me, ALL_CARDS); int at;
    if (STEP == 0x80) {
        c = whole_card(me, GRAVE, N_GRAVE, CURSE);
        if (!c || free_zones(me) <= 0 || !(u16)may_summon(me)) return 0;
        send(me, 0xD3, c); special_summon(me, &c, 1, 0x30);
        return 0x7F;
    }
    if (STEP == 0x7F) e->target[3] = names_shown(me);
    if (STEP == 0x7D) {
        if (KEYS_NEW & B) return sound(2), 0;
        if (!move_cursor(places)) return 0x7D;
        if (!may_point(CURSOR[0], CURSOR[1], CURSOR[2], places)) return sound(3), 0x7D;
        at = CURSOR[0] | (CURSOR[1] + CURSOR[2]) << 8;
    } else {
        if (!e->target[3] || first_place(!me, places) < 0) return 0;
        if (!me) return message(pick), 0x7D;
        at = best_place(places);
    }
    e->target[0] = at; e->target[1] = word_at(at & 1, at >> 8) & 0xFFF; e->count = (e->count & ~7) | 1;
    destroy_target(e, 0);
    e->target[3] = e->target[3] - 1;
    return 0x7E;
}
static u32 curse_effect(Entry *e, u32 me) {
    u32 c, n = e->target[3];
    if (e->who >> 10 == 0x1E) return curse_returns(e, me);
    switch (STEP) {
    case 0x80:
        if (!holds(me, CURSE) || removed_fiends(me) < 3 || free_zones(me) <= 0 || !(u16)may_summon(me)) return 0;
        bk->cursed[me] = TURN + 1; e->target[3] = n = 0;
        if (me || removed_fiends(me) == 3) { removed_list(me, e, 0); for (; n < 3; n++) e->target[n] = LIST[n] & 0xFFF; goto comes; }
    next:
        list_top(); message(n ? "Select another Fiend monster for your Deck." : "Select 3 of your Fiend monsters out of play: they return to your Deck.");
        return 0x7F;
    case 0x7F: open_list(0, -1, 0, 0); removed_list(0, e, n); return 0x7E;
    case 0x7E:
        e->target[n] = chosen_card() & 0xFFF; e->target[3] = ++n;
        if (n < 3) goto next;
    comes:
        c = PILE(me, IN_HAND)[holds(me, CURSE) - 1];
        send(me, 0xC2, c); special_summon(me, &c, 1, 0x30);
        return 0x7D;
    case 0x7D: case 0x7C: case 0x7B:                                // one after the other, by way of the Graveyard
        c = 0;
        for (u32 i = 0; i < SIDE(me, N_REMOVED, u8); i++) if ((PILE(me, REMOVED)[i] & 0xFFF) == e->target[0x7D - STEP]) c = PILE(me, REMOVED)[i];
        bk->passing = 1;
        if (c) { send(me, 0xDE, c); order(me << 15 | 0xD0, c & 0xFFF, 0, 0); }
        return STEP - 1;
    case 0x7A: send(me, 0x60, 0);
    }
    return 0;
}
static void curse_falls(u32 p, u32 word) { if (number_of(word) == CURSE && (word >> 12 & 1) == p) bk->fallen[p] = word & 0xFFF; }     // destroyed by the opponent
static u32 curse_action(void) { if (!(MENU_STEP >> 2 & 0xFF) && curse_ready(0)) curse_begins(0); return 0; }        // Special Summon in the menu

// ---- Dark Spirit's Mastery ----
static u32 both_piles(u32 me, u32 what) {                           // Deck, then Graveyard
    u32 n = 0;
    for (u32 k = 0; k < 2; k++) for (u32 i = 0; i < SIDE(me, k ? N_GRAVE : N_DECK, u8); i++) { u32 c = PILE(me, k ? GRAVE : DECK)[i]; if (bakura_wanted(me, what, i, c)) LIST_KIND[n] = k ? 4 : 2, LIST[n++] = c; }
    return LIST_COUNT = n;
}
static u32 mastery_ready(u32 p, u32 in_hand) { return bk->mastered[p] != TURN + 1 && SIDE(p, N_HAND, u8) > (in_hand != 0) && both_piles(p, BOARD_OR_EIGHT); }
static u32 mastery(u32 me) {
    u32 c = 0, i, best;
    switch (STEP) {
    case 0x80:
        if (!from_hand(me, any_of_hand) || !both_piles(me, BOARD_OR_EIGHT)) return 0;
        bk->mastered[me] = TURN + 1; list_top();
        if (!me) return message("Select a card to discard."), 0x7F;
        for (i = 0, best = 9999; i < SIDE(1, N_HAND, u8); i++) if (hand_worth(PILE(1, IN_HAND)[i]) < best) best = hand_worth(PILE(1, IN_HAND)[i]), c = PILE(1, IN_HAND)[i];
        goto discarded;
    case 0x7F: open_list(0, -1, 0, 0); from_hand(0, any_of_hand); return 0x7E;
    case 0x7E:
        c = chosen_card();
    discarded:
        if ((i = hand_index(me, c)) == 99) return 0;
        throw_away(me, i, 0, 1);
        return 0x7D;
    case 0x7D:
        list_top();
        if (!both_piles(me, BOARD_OR_EIGHT)) return 0;
        if (!me) return message("Select a card to add to your hand."), 0x7C;
        for (i = 0, best = 0; i < LIST_COUNT; i++) if (board_worth(LIST[i]) > best) best = board_worth(LIST[i]), LIST_AT = i;
        goto taken;
    case 0x7C: open_list(0, -1, 0, 0); both_piles(0, BOARD_OR_EIGHT); return 0x7B;
    case 0x7B:
    taken:
        c = chosen_card(); i = LIST_KIND[LIST_AT + (LIST_LINE & 3)] == 4;
        if (i) show_grave_card(me, card_id(number_of(c)));
        grave_to_hand(me, c & 0xFFF);
        if (!i) show_deck_card(me, card_id(number_of(c))), send(me, 0x60, 0);
    }
    return 0;
}
// In the Graveyard, but not in the turn it went there: messages under the Deck, and as many cards drawn.
static u32 fifth(u32 word) { u32 i = letter_of(word); return i < 4 ? i : number_of(word) == BOARD ? 4 : 5; }
static u32 five(u32 me, u32 but) {                                  // one of each name, the Graveyard's first; `but`: names already gone, one bit each
    u32 n = 0;
    for (u32 k = 0; k < 2; k++) for (u32 i = 0; i < SIDE(me, k ? N_HAND : N_GRAVE, u8); i++) {
        u32 c = PILE(me, k ? IN_HAND : GRAVE)[i], f = fifth(c);
        if (f > 4 || but >> f & 1 || (me && f == 4 && (k || !(spoken(1) & 16)))) continue;         // the computer keeps its Board
        but |= 1 << f; LIST_KIND[n] = k ? 1 : 4; LIST[n++] = c;
    }
    return LIST_COUNT = n;
}
static u32 below_ready(u32 p) { return main_phase(p) && bk->below[p] != TURN + 1 && count_in(p, MASTERY) > bk->sent[p] && !spent(p, MASTERY) && five(p, 0); }
static void below_begins(u32 p) { queue_trigger((whole_card(p, GRAVE, N_GRAVE, MASTERY) & 0xFFF) | 3 << 21 | 0x1E << 25 | p << 31, 0); }
static u32 below(Entry *e, u32 me) {
    static const char pick[] = "Select a card for the bottom of your Deck.";
    u32 c;
    switch (STEP) {
    case 0x80:
        c = whole_card(me, GRAVE, N_GRAVE, MASTERY);
        if (!c || !five(me, 0)) return 0;
        bk->below[me] = TURN + 1; e->target[2] = e->target[3] = 0;
        send(me, 0xD4, c);
        list_top();
        if (me) return 0x7D;
        message(pick);
        return 0x7F;
    case 0x7F: open_list(0, -1, 0, 0); five(0, e->target[2]); return 0x7E;
    case 0x7D:
        if (!five(1, e->target[2])) goto draws;
        list_top();
        /* fall through */
    case 0x7E:
        c = chosen_card();
        e->target[2] = e->target[2] | 1 << fifth(c); e->target[3] = e->target[3] + 1;
        send(me, LIST_KIND[LIST_AT + (LIST_LINE & 3)] == 1 ? 0xC2 : 0xD3, c);
        { u32 n = SIDE(me, N_DECK, u8); PILE(me, DECK)[n] = c; SIDE(me, N_DECK, u8) = n + 1; }
        if (me) return 0x7D;
        if (!five(0, e->target[2])) goto draws;
        ask("Another card with a different name?");
        return 0x7C;
    case 0x7C:
        if (ANSWER) { list_top(); message(pick); return 0x7F; }
    draws:
        if (e->target[3]) draw_cards(me, e->target[3]);
    }
    return 0;
}
u32 grave_menu(void) { return !CURSOR[0] && CURSOR[1] == GRAVE_ROW && below_ready(0); }
F(open_pile, 0x3334C, void, u32, u32, u32, u32);
void pile_opens(u32 p, u32 row, u32 a, u32 b) {                     // A on a Graveyard or on the cards out of play shows them at once; with a Mastery to use there is a menu first
    if (!grave_menu()) { open_pile(p, row, a, b); return; }
    u32 may = menu_actions();
    MENU = MENU | 1; DUEL(0x1B2F, u8) = DUEL(0x1B2F, u8) & 3; DUEL(0x1B30, u8) = DUEL(0x1B30, u8) & ~3;
    DUEL(0x1B2C, u32) = (DUEL(0x1B2C, u32) & 0xFC0003FF) | (may & 0xFFFF) << 10;
}

// ---- Sentence of Doom ----
static u32 lost_fiends(u32 p) {                                     // Graveyard, then out of play
    u32 n = 0;
    for (u32 k = 0; k < 2; k++) for (u32 i = 0; i < SIDE(p, k ? N_REMOVED : N_GRAVE, u8); i++) { u32 c = PILE(p, k ? REMOVED : GRAVE)[i]; if (is_fiend(c)) LIST_KIND[n] = k ? 5 : 4, LIST[n++] = c; }
    return LIST_COUNT = n;
}
static u32 can_say(u32 p) { u32 on = spoken(p), r = 0; for (u32 i = 0; i < 4; i++) if (!(on >> i & 1) && letter_where(p, i, 1)) r |= 1 << i; return r; }     // messages that could come
static u32 can_recall(u32 p) { return spoken(p) && lost_fiends(p); }
static u32 sentence_ready(u32 p) { return bk->doomed[p] != TURN + 1 && (can_recall(p) || can_say(p)); }
static u32 say_list(u32 p) {
    static const u16 pile[3] = {DECK, IN_HAND, GRAVE}; static const u8 count_[3] = {N_DECK, N_HAND, N_GRAVE}, sort[3] = {2, 1, 4};
    u32 may = can_say(p), n = 0;
    for (u32 i = 0; i < 4; i++) if (may >> i & 1) { u32 k = letter_where(p, i, 1) - 1; LIST_KIND[n] = sort[k]; LIST[n++] = whole_card(p, pile[k], count_[k], letters[i]); }
    return LIST_COUNT = n;
}
static u32 sentence(Entry *e, u32 me, u32 z) {
    static const char pick[] = "Select a Fiend monster to add to your hand.";
    u32 c, i, best;
    switch (STEP) {
    case 0x80:
        if (!sentence_ready(me) || !stands(me, z, SENTENCE)) return 0;
        bk->doomed[me] = TURN + 1; e->target[3] = bits(spoken(me)); e->target[2] = 0;
        if (me) { if (can_say(1) && (spoken(1) & 16 || !can_recall(1))) goto says; goto recalls; }
        if (can_say(0) && can_recall(0)) return ask("Add Fiend monsters to your hand? (No: place a \"Spirit Message\")"), 0x7F;
        if (can_recall(0)) goto recalls;
        goto says;
    case 0x7F:
        if (!ANSWER) goto says;
    recalls:
        list_top();
        if (!lost_fiends(me)) return 0;
        if (!me) return message(pick), 0x7E;
        for (i = 0, best = 0; i < LIST_COUNT; i++) if (1 + original_atk(LIST[i]) + 5000 * (number_of(LIST[i]) == CURSE) > best) best = 1 + original_atk(LIST[i]) + 5000 * (number_of(LIST[i]) == CURSE), LIST_AT = i;
        goto recalled;
    case 0x7E: open_list(0, -1, 0, 0); lost_fiends(0); return 0x7D;
    case 0x7D:
    recalled:
        c = chosen_card();
        if (LIST_KIND[LIST_AT + (LIST_LINE & 3)] == 5) bk->passing = 1, send(me, 0xDE, c);
        else show_grave_card(me, card_id(number_of(c)));
        e->target[0] = c & 0xFFF; e->target[3] = e->target[3] - 1;
        return 0x7C;
    case 0x7C:
        grave_to_hand(me, e->target[0]);
        if (!e->target[3]) return 0;
        return 0x7B;
    case 0x7B:
        if (!lost_fiends(me)) return 0;
        if (me) goto recalls;
        ask("Add another Fiend monster to your hand?");
        return 0x7A;
    case 0x7A:
        if (!ANSWER) return 0;
        goto recalls;
    says:
        list_top();
        say_list(me);
        if (me || LIST_COUNT == 1) goto said;
        message("Select a \"Spirit Message\" to place.");
        return 0x79;
    case 0x79: open_list(0, -1, 0, 0); say_list(0); return 0x78;
    case 0x78:
    said:
        bk->letter = 1 + letter_of(chosen_card()); bk->due = 1 + me;        // it comes when this is over
        game_breaks(me, z, 1, 0);                                   // sent there, not destroyed
    }
    return 0;
}

// ---- when nothing is being carried out ----
enum { ASK_PLACE = 1, FETCHED, SUMMON_LETTER, ASK_MALICE, MALICE_CALLS };
static u32 bakura_step(void) {
    u32 now = bk->doing, p = bk->who, c;
    bk->doing = 0;
    switch (now) {
    case FETCHED: goto lies;
    case ASK_PLACE:
        if (!p && !ANSWER) goto lies;
    goes:
        letter_leaves(p, bk->letter - 1);
        bk->doing = SUMMON_LETTER;
        return 1;
    case SUMMON_LETTER:
        if (!(c = bk->entry)) return 0;
        ma->defends = 1 + p; special_summon(p, &c, 1, 0x30);
        return 1;
    case ASK_MALICE:
        if ((!p && !ANSWER) || !spirit_ready(p, ANSWERS)) return 0;
        spirit_goes(p, ANSWERS);
        bk->doing = MALICE_CALLS;
        return 1;
    case MALICE_CALLS: return spirit_calls(p, ANSWERS);
    }
    if (!bk->due) return 0;
    p = bk->who = bk->due - 1;
    if (!bk->letter) bk->letter = 1 + next_letter(p);
    bk->due = 0;
    if (bk->letter > 4) return 0;
    if (as_monster(p) && (spell_zone(p) < 0 || (p && letters_as_monsters()))) goto goes;
    if (p || !as_monster(p)) {
    lies:
        now = bk->letter - 1;
        if (letter_where(p, now, 1) == 3) { show_grave_card(p, card_id(letters[now])); grave_to_hand(p, whole_card(p, GRAVE, N_GRAVE, letters[now]) & 0xFFF); bk->doing = FETCHED; return 1; }      // by way of the hand
        letter_lies(p, now);
        return 1;
    }
    bk->doing = ASK_PLACE;
    ask("Special Summon the \"Spirit Message\" as a monster? (No: to the Spell & Trap Zone)");
    return 1;
}
static u32 spirits_look(void) {                                     // Fiends of Level 8 that have come to a Graveyard with a Dark Spirit in it; Masteries of this turn
    for (u32 p = 0; p < 2; p++) {
        u32 n = 0, m = count_in(p, MASTERY);
        for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += is_eight(PILE(p, GRAVE)[i]);
        if (n > bk->eights[p] && !damage_step() && !bk->passing) bk->back |= (bk->there[p][0] != 0) << 2 * p | (bk->there[p][1] != 0) << (2 * p + 1);
        bk->eights[p] = n;
        if (m > bk->masteries[p]) bk->sent[p] = bk->sent[p] + m - bk->masteries[p];
        bk->masteries[p] = m;
        for (u32 k = 0; k < 2; k++) bk->there[p][k] = count_in(p, spirit(k));
    }
    bk->passing = 0;
    for (u32 p = 0; p < 2; p++) for (u32 k = 0; k < 2; k++) if (bk->back >> (2 * p + k) & 1) {
        bk->back &= ~(1 << (2 * p + k));
        if (bk->returned[p][k] == TURN + 1 || !bk->there[p][k] || spent(p, spirit(k))) continue;
        bk->returned[p][k] = TURN + 1;
        queue_trigger(last_in_grave(p, spirit(k)) | 3 << 21 | 0x1E << 25 | p << 31, 0);
        return 1;
    }
    return 0;
}
static u32 bakura_idle(void) {
    if (!TURN && bk->turn) for (u32 i = 0; i < sizeof *bk; i++) ((volatile u8 *)bk)[i] = 0;
    if (bk->turn != TURN) { bk->turn = TURN; bk->doing = bk->due = bk->stage = 0; for (u32 p = 0; p < 2; p++) bk->fallen[p] = 0, bk->sent[p] = 0, bk->heard[p] = 0; }
    bk->spared = 0;
    if (set_falls()) return 1;
    if ((bk->doing || bk->due) && bakura_step()) return 1;
    if (spirits_look()) return 1;
    if (phase_now() == 5) for (u32 p = 0; p < 2; p++) if (bk->fallen[p]) {
        u32 c = bk->fallen[p];
        bk->fallen[p] = 0;
        if (bk->avenged[p] == TURN + 1 || (last_in_grave(p, CURSE) != c && !count_in(p, CURSE)) || free_zones(p) <= 0 || !(u16)may_summon(p)) continue;
        bk->avenged[p] = TURN + 1;
        queue_trigger((whole_card(p, GRAVE, N_GRAVE, CURSE) & 0xFFF) | 3 << 21 | 0x1E << 25 | p << 31, 0);
        return 1;
    }
    if (!damage_step()) for (u32 p = 0; p < 2; p++) if (bk->heard[p]) {
        bk->heard[p] = 0;
        if (!SIDE(p, 0, u16) || !spirit_ready(p, ANSWERS)) continue;
        bk->doing = ASK_MALICE; bk->who = p;
        if (!p) ask("Send Dark Spirit of Malice to the Graveyard to Special Summon a Level 8 Fiend?");
        return 1;
    }
    return 0;
}
static void heard(Entry *e) { if (STEP == 0x80) bk->heard[!(e->who & 1)] = 1; }                      // from run_effect: somebody's card or effect is carried out

// ---- together ----
static u32 bakura_effect(Entry *e, u32 me, u32 z, u32 n) {
    switch (n) {
    case MASTERY: return e->who >> 10 == 0x1E ? below(e, me) : mastery(me);
    case SENTENCE: return sentence(e, me, z);
    case SANCTUARY: return sanctuary_effect(e, me);
    case CURSE: return curse_effect(e, me);
    case BANISHMENT: case MALICE: return spirit_effect(e, me, n == MALICE);
    }
    return 0;
}
static u32 bakura_condition(Entry *e) {
    u32 me = e->who & 1, z = e->who >> 4 & 63;
    switch (number_of(e->card)) {
    case MASTERY: return e->who >> 10 == 0x1E ? below_ready(me) : mastery_ready(me, z < 5);
    case SENTENCE: return sentence_ready(me);
    case CURSE: return e->who >> 10 == 0x1E || curse_ready(me);
    }
    return 1;
}
static u32 bakura_actions(u32 r) {                                  // the menu of what is under the cursor; the player's
    u32 z = CURSOR[2];
    if (CURSOR[1] == HAND_ROW && number_of(card_here()) == CURSE) return (r & ~0x30) | (curse_ready(0) ? 0x801 : 0);
    if (!CURSOR[1] && message_at(0, z)) return 0;
    if (CURSOR[1] == 5 && main_phase(0) && stands(0, 5 + z, SENTENCE) && sentence_ready(0) && !jinzo() && !spent(0, SENTENCE)) r |= 0x41;
    if (grave_menu()) r |= 0x41;
    return r;
}

// ---- the computer ----
static u32 any_of_hand(u32 p, u32 c) { return 1; (void)p; (void)c; }
static u32 board_there(void) { for (u32 z = 5; z < 10; z++) if (number_of(word_at(1, z)) == BOARD) return 1; return 0; }
static u32 board_worth(u32 word) {                                  // when it searches
    u32 n = number_of(word);
    if (n == BOARD) return board_there() || holds(1, BOARD) ? 1 : 900;
    if (n == CURSE) return holds(1, CURSE) ? 5 : removed_fiends(1) >= 3 ? 800 : 300;
    return n == NECROFEAR && !holds(1, NECROFEAR) ? 400 : 100;
}
static u32 hand_worth(u32 word) {                                   // when it has to give one away
    u32 n = number_of(word), i = letter_of(word);
    if (n == BOARD) return board_there() ? 10 : 900;
    if (i < 4) return spoken(1) >> i & 1 || in_deck(1, n) ? 15 : 950;
    if (n == CURSE) return removed_fiends(1) >= 3 ? 700 : 20;       // the Dark Spirits fetch it from there
    if (n == BANISHMENT || n == MALICE) return 400;
    if (n == SANCTUARY) return field_on(SANCTUARY) ? 12 : 600;
    if (n == SENTENCE) return 300;
    return (STATS[n] >> 20 & 31) <= REPTILE ? 40 + original_atk(word) / 10 : 350;
}
static u32 banishment_worth(void) {                                 // the attack would hurt
    Monster m, k; u32 a = battle_zone(0), z = BATTLE[1] >> 1 & 7;
    if (a > 4 || !face_up(0, a)) return 0;
    monster_with_bonus(0, a, &m);
    if (BATTLE[0] & 2) return m.atk >= 1000;
    if (z > 4 || !(word_at(1, z) & 0xFFF)) return 0;
    monster_with_bonus(1, z, &k);
    return m.atk >= (ZONE(1, z)[6] & 1 ? k.def : k.atk);
}
static u32 letters_as_monsters(void) { return free_zones(1) > 1; }  // so that the other zones stay free; one is left for a Fiend
static u32 missing(void) { return 4 - bits(spoken(1) & 15); }
static u32 zones_free(u32 p) { u32 n = 0; for (u32 z = 5; z < 10; z++) n += !(word_at(p, z) & 0xFFF); return n; }
// The computer looks for a zone for one more Set card. With Destiny Board those are for the messages; the Board itself is laid by bakura_plan.
int computer_sets(u32 p) {
    p &= 1;
    if (p && (board_there() || holds(1, BOARD)) && zones_free(1) <= missing() + !board_there()) return -1;
    return spell_zone(p);
}
static u32 bakura_spell(void) {
    if (holds(1, SANCTUARY) && !field_on(SANCTUARY)) return SANCTUARY;
    if (!holds(1, MASTERY) || !mastery_ready(1, 1)) return 0;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) {                 // something it can do without
        u32 c = PILE(1, IN_HAND)[i];
        if (number_of(c) != MASTERY && hand_worth(c) < 300) { both_piles(1, BOARD_OR_EIGHT); for (u32 k = 0; k < LIST_COUNT; k++) if (board_worth(LIST[k]) >= 300) return MASTERY; return 0; }
    }
    return 0;
}
static u32 face_up_sentence(void) { for (u32 z = 5; z < 10; z++) if (stands(1, z, SENTENCE)) return z; return 0; }
static u32 sentence_worth(void) { return sentence_ready(1) && !jinzo() && ((spoken(1) & 16 && can_say(1)) || (can_recall(1) && bits(spoken(1)) > 1)); }
static u32 bakura_plan(void) {                                      // -> what to do in `computer`
    if (curse_ready(1)) return 80;
    if (holds(1, BOARD) && !board_there() && spell_zone(1) >= 0) return 78;
    if (!(spoken(1) & 16) && board_there() && zones_free(1) + (sanctuary(1) ? free_zones(1) : 0) >= 2 && set_trap(BOARD, 0)) return 77;
    if (sentence_worth() && (face_up_sentence() || set_trap(SENTENCE, 0))) return 79;
    if (below_ready(1) && SIDE(1, N_DECK, u8) > 8) return 81;
    return 0;
}
static void bakura_plays(u32 what) {
    u32 z = what == 77 ? set_trap(BOARD, 0) : face_up_sentence(), i = holds(1, BOARD), up = what == 79 && z; int to = spell_zone(1);
    if (what == 78 && i && to >= 0) order(0x80C5, PILE(1, IN_HAND)[i - 1] & 0xFFF, (i - 1) << 4 | to, 0);
    if (what == 79 && !z) z = set_trap(SENTENCE, 0);
    if ((what == 77 || what == 79) && z) { if (!up) order(0x8007, 0, 0, 0), turn_up(1, z, 0); queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0); }
    if (what == 80) curse_begins(1);
    if (what == 81) below_begins(1);
}

// Kaiba's prizes (../masters.toml): Dragon Spirit of White, Ancient Rules, The White Stone of Legend, Kaiser Sea Horse, Kaibaman. Part of converge.c, behind magician.c.
// Where they differ from the real cards: ../../research/worldwide-edition.md.
enum { WHITE_DRAGON = 802 };                                        // and 803: each picture has a number of its own

static u32 is_white_dragon(u32 word) { return number_of(word) - WHITE_DRAGON < 2; }
static u32 is_old_one(u32 word) {                                   // for Ancient Rules: a Normal Monster of Level 5 or more. The Spirit is one in the hand
    u32 s = STATS[number_of(word)];
    return number_of(word) == DRAGON_SPIRIT || ((s >> 20 & 31) <= REPTILE && !(s >> 18 & 3) && (s >> 25 & 15) > 4);
}
static u32 dragon_in_hand(u32 p) { for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) if (is_white_dragon(PILE(p, IN_HAND)[i])) return 1; return 0; }
static u32 calls_dragon(u32 p, u32 z) {                             // may the Spirit or Kaibaman there be Tributed for him?
    if (z > 4 || !dragon_in_hand(p) || !can_tribute() || !(u16)may_summon(p)) return 0;
    return stands(p, z, KAIBAMAN) || (stands(p, z, DRAGON_SPIRIT) && monsters_of(!p));
}

// ---- Kaiser Sea Horse ----
static u32 sea_horse(u32 p) { u32 z = 0; while (z < 5 && !(stands(p, z, KAISER) && (u16)tributable(p, z))) z++; return z; }
static u32 double_for(u32 p, u32 word) {                            // would he be enough for this card of the hand?
    u32 n = number_of(word), s = STATS[n];
    return s >> 29 == A_LIGHT && (s >> 20 & 31) <= REPTILE && (s >> 18 & 3) < 2 && (s >> 25 & 15) > 6 && n != 801 && sea_horse(p) < 5        // 801: Blue-Eyes Toon Dragon has its own way
        && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && !(SIDE(p, 8, u8) & 0x10) && (u16)may_summon(p);
}
static void double_summon(u32 p, u32 i) {                           // the computer: the game's own path for one Tribute. For the player the game Tributes elsewhere, see below
    u32 z = sea_horse(p);
    if (z > 4) return;
    summon_from_hand(p, i, z, 0x90 | z, 1);
    SIDE(p, 8, u8) = SIDE(p, 8, u8) | 0x30;                         // the turn's Normal Summon is used
}
static u32 double_action(u32 up, u32 special) {                     // the menu's Summon. -> 0: the game's own way
    u32 card = DUEL(0x1B28, u16);
    if (!(MENU_STEP >> 2 & 0xFF) && !td->sea) {
        if (!up || special || !double_for(0, card)) return 0;
        ask("Tribute only Kaiser Sea Horse? It counts as 2 Tributes.");
        td->sea = 1; MENU_STEP = MENU_STEP + 4;
        return 1;
    }
    if (td->sea == 3) {                                             // he is gone: now the dragon
        u32 i = hand_place(0, number_of(card)); int z = free_zone(0);
        if (i && z >= 0) { summon_from_hand(0, i - 1, z, 7, 1); SIDE(0, 8, u8) = SIDE(0, 8, u8) | 0x30; }
        MENU = MENU & ~2;
        return 1;
    }
    if (td->sea != 1) return 0;                                     // 2: with two others, as always
    if (ANSWER) { if (double_for(0, card)) td->sea = 3, cv->paid = 1, tribute(0, sea_horse(0)); else MENU = MENU & ~2; return 1; }
    MENU_STEP = MENU_STEP & ~0x3FC;
    if ((u16)game_summonable(0, card)) td->sea = 2; else MENU = MENU & ~2;
    return 1;
}
static void summon_kaibaman(void) { summon_from_hand(1, cv->entry, free_zone(1), 0, 1); SIDE(1, 8, u8) = SIDE(1, 8, u8) | 0x30; }
static u32 kaiser_plan(void) {                                      // the computer: the strongest that he is enough for
    u32 best = 0;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) {
        u32 c = PILE(1, IN_HAND)[i];
        if (double_for(1, c) && original_atk(c) > best) best = original_atk(c), cv->entry = i;
    }
    return best > 1700;
}

// ---- when nothing is being carried out ----
static u32 kaiba_idle(void) {
    td->sea = 0;
    for (u32 p = 0; p < 2; p++) {                                   // a White Stone more in a Graveyard, wherever it came from
        u32 n = 0, last = 0;
        for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == WHITE_STONE) n++, last = PILE(p, GRAVE)[i] & 0xFFF;
        if (n > td->stones[p]) { td->stones[p] = td->stones[p] + 1; queue_trigger(last | 3 << 21 | 0x1E << 25 | p << 31, 0); return 1; }
        td->stones[p] = n;
    }
    if (phase_now() == 3 && td->omen != TURN + 1) {                 // the Battle Phase of the other player: now or never
        u32 p = my_turn(0);
        td->omen = TURN + 1;
        for (u32 z = 0; z < 5; z++) if (stands(p, z, DRAGON_SPIRIT) && calls_dragon(p, z)) { td->calling = 2 + p; queue_trigger((word_at(p, z) & 0xFFF) | z << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0); return 1; }
    }
    return 0;
}
static void kaiba_arrival(u32 p, u32 z, u32 word, u32 how) {
    if (number_of(word) != DRAGON_SPIRIT || (how != 5 && how != 7)) return;
    for (u32 i = 5; i < 11; i++) if (word_at(!p, i) & 0xFFF) { queue_trigger((word & 0xFFF) | z << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0); return; }
}

// ---- the effects ----
static u32 kaiba_effect(Entry *e, u32 me, u32 z, u32 n) {
    switch (n) {
    case ANCIENT_RULES: return call_forth(e, me, 3);
    case KAIBAMAN: return call_forth(e, me, 2);
    case WHITE_STONE:
        for (u32 i = 0; i < SIDE(me, N_DECK, u8); i++) {
            u32 c = PILE(me, DECK)[i];
            if (!is_white_dragon(c)) continue;
            grave_to_hand(me, c & 0xFFF);
            show_deck_card(me, card_id(number_of(c)));
            send(me, 0x60, 0);
            break;
        }
        return 0;
    case DRAGON_SPIRIT:
        if (STEP == 0x80) {
            u32 calling = td->calling;
            td->calling = 0;
            if (e->who >> 10 == 0x22 && !calling) goto banishes;
            if (!calls_dragon(me, z)) return 0;
            if (calling && !me) { ask("Tribute Dragon Spirit of White and Special Summon \"Blue-Eyes White Dragon\"?"); return 0x71; }
            goto tributed;
        }
        if (STEP == 0x71) {
            if (!ANSWER || !calls_dragon(me, z)) return 0;
        tributed:
            e->target[3] = 0x77; tribute(me, z);
            return 0x70;
        }
        if (STEP == 0x70) STEP = 0x80, z = 1; else z = e->target[3] == 0x77;
        if (z) return call_forth(e, me, 2);
    banishes:
        if (!me && STEP == 0x7F && KEYS_NEW & B) return sound(2), 0;
        return STEP == 0x60 ? 0 : point(e, me, theirs(me, SPELLS_TRAPS), 1, banish_target, "Select a Spell or Trap Card to remove from play. (B: none)", 0);
    }
    return 0;
}
static u32 kaiba_condition(Entry *e) {
    u32 me = e->who & 1;
    if (number_of(e->card) == ANCIENT_RULES) return (u16)may_summon(me) && free_zones(me) > 0 && gather_called(me, 3);
    return calls_dragon(me, e->who >> 4 & 63);
}
static u32 kaiba_plan(void) {                                       // the computer. -> what to do in `computer`
    for (u32 z = 0; z < 5; z++) if (calls_dragon(1, z)) { cv->entry = word_at(1, z) & 0xFFF; cv->zone[0] = z; return stands(1, z, KAIBAMAN) ? 40 : 45; }
    if (kaiser_plan()) return 50;
    cv->entry = holds(1, KAIBAMAN) - 1;                             // out of the hand, for the dragon beside him
    return cv->entry < 80 && dragon_in_hand(1) && free_zones(1) > 0 && !(SIDE(1, 8, u8) & 0x10) && can_tribute() && (u16)may_summon(1) && (u16)game_summonable(1, PILE(1, IN_HAND)[cv->entry]) ? 51 : 0;
}

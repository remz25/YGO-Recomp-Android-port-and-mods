// The Red-Eyes cards, prizes of the Red-Eyes Cup (../masters.toml): Black Metal Dragon, Red-Eyes Wyvern, Red-Eyes Spirit, Inferno Fire Blast, Red-Eyes Darkness Dragon.
// Part of converge.c, behind kaiba.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
F(game_equip, 0x38E98, u32, Entry *, u32);                          // an Equip Card is carried out
F(game_equip_choice, 0x487A4, u32, Entry *);                        // and its target chosen, when it is activated
F(game_may_equip, 0x33948, u32, Entry *, u32);
F(spell_zone, 0x1219C, int, u32);                                   // a free one, or -1
F(move_zone, 0x22730, void, u32, u32, u32);                         // a card goes to another zone; places: player | zone << 8
F(loosen, 0x21264, void, u32, u32, u32);                            // and what it was tied to
F(turn_up, 0x22480, void, u32, u32, u32);                        // a Set Spell or Trap Card
F(tie, 0x20F88, void, u32, u32, u32);                               // player, Equip Card, monster
enum { RED_EYES = 1061, RED_METAL = 1062, RED_MONSTER = 0x91, RED_CARD = 0x92 };      // the last two: more for `wanted`
#define TIED(p, z, i) (*(volatile u16 *)(ZONE(p, z) + 0xA + 2 * (i)))
#define TIED_AS(p, z, i) (*(volatile u16 *)(ZONE(p, z) + 0x4A + 2 * (i)))
#define TIES(p, z) (*(volatile u16 *)(ZONE(p, z) + 0x8A))

static u32 new_lady(u32 word);                                     // mai.c
static u32 is_red(u32 word) { u32 n = number_of(word); return n == RED_EYES || n == RED_METAL || n == WYVERN || n == DARKNESS || n == DARK_METAL; }
static u32 red_wanted(u32 me, u32 what, u32 place, u32 card) {
    if (what == RED_CARD) return is_red(card) || number_of(card) == RED_SPIRIT;
    return is_red(card) && number_of(card) != DARKNESS && (u16)may_revive(me, place);
}
static u32 dragon_zone(u32 p) { u32 z = 0; while (z < 5 && !(face_up(p, z) && number_of(word_at(p, z)) == RED_EYES)) z++; return z; }
static u32 best_red(u32 p) {                                        // for the computer's Black Metal Dragon; 5: none
    u32 best = 5; int most = -1; Monster m;
    for (u32 z = 0; z < 5; z++) if (face_up(p, z) && is_red(word_at(p, z))) { monster_with_bonus(p, z, &m); if (m.atk > most) most = m.atk, best = z; }
    return best;
}

// ---- Black Metal Dragon ----
u32 equip_takes(Entry *e, u32 place) { place = (u16)place; return (place & 1) == (e->who & 1) && place >> 8 < 5 && face_up(place & 1, place >> 8) && is_red(word_at(place & 1, place >> 8)); }        // third column of the effect table
u32 may_equip(Entry *e, u32 place) { 
    place = (u16)place;
    if (number_of(e->card) == 317 && place >> 8 < 5 && face_up(place & 1, place >> 8) && new_lady(word_at(place & 1, place >> 8))) return 1;         // Cyber Shield, mai.c
    return number_of(e->card) == BLACK_METAL ? equip_takes(e, place) : game_may_equip(e, place);
}       // the game's own list of what each Equip Card takes
u32 equip_choice(Entry *e) { u32 kind = e->who >> 10; return kind == 0x1E || kind == 0x22 ? 1 : game_equip_choice(e); }        // sixth; 0: still choosing
static u32 metal_ready(u32 p) { return best_red(p) < 5 && spell_zone(p) >= 0; }
static u32 metal_acts(u32 p) { return !p && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && metal_ready(p); }
static u32 metal_bonus(u32 p, u32 z) {                              // what a monster is equipped with stands in its own list, kind 1
    u32 n = 0;
    for (u32 k = 0; k < TIES(p, z); k++) if ((TIED_AS(p, z, k) & 0xFF) == 1 && stands(TIED(p, z, k) & 1, TIED(p, z, k) >> 8, BLACK_METAL)) n += 600;
    return n;
}
static u32 metal_effect(Entry *e, u32 me, u32 z) {
    u32 kind = e->who >> 10, on; int to = spell_zone(me);
    if (kind == 0x1E) return choose(e, me, SEARCH, RED_CARD, 1, "Select a \"Red-Eyes\" card to add to your hand.", 0);
    if (z > 4 && kind != 0x22) return game_equip(e, 0);             // out of the hand, like Cocoon of Evolution: it lies there already
    if (kind == 0x22) {                                             // the computer's
        u32 i = holds(me, BLACK_METAL);
        if ((on = best_red(me)) > 4 || !i || to < 0) return 0;
        order(me << 15 | 0xC5, PILE(me, IN_HAND)[i - 1] & 0xFFF, 0x100 | (i - 1) << 4 | to, 0);
        on = me | on << 8;
    } else {
        on = e->target[0];
        if (to < 0 || (e->count & 7) != 1 || !equip_takes(e, on) || !stands(me, z, BLACK_METAL)) return 0;
        move_zone(me, me | z << 8, me | to << 8);
        loosen(me, z, 0);
        order(me << 15 | 0x8C, to, 1, 0);
    }
    tie(me, me | to << 8, on);
    return 0;
}
static u32 metal_idle(void) {                                       // one more in a Graveyard and one less on the field: it was sent there from the field
    u32 on = 0;
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 10; z++) on += number_of(word_at(p, z)) == BLACK_METAL;
    for (u32 p = 0; p < 2; p++) {
        u32 n = 0, last = 0;
        for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == BLACK_METAL) n++, last = PILE(p, GRAVE)[i] & 0xFFF;
        if (n > td->metal_grave[p] && td->metals > on) {
            td->metal_grave[p] = td->metal_grave[p] + 1; td->metals = td->metals - 1;
            if (gather(p, SEARCH, RED_CARD)) { queue_trigger(last | 3 << 21 | 0x1E << 25 | p << 31, 0); return 1; }
        }
        td->metal_grave[p] = n;
    }
    td->metals = on;
    return 0;
}

// ---- Red-Eyes Wyvern ----
static u32 wyvern_place(u32 p) { for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == WYVERN) return i + 1; return 0; }
static u32 wyvern_ready(u32 p) {                                    // he himself is one of those that could come back
    if (SIDE(p, 8, u8) & 0x10 || !wyvern_place(p) || !(u16)may_summon(p) || free_zones(p) <= 0) return 0;
    u32 n = gather(p, FROM_GRAVE, RED_MONSTER);
    return n > ((u16)may_revive(p, wyvern_place(p) - 1) != 0);
}
static u32 wyvern_effect(Entry *e, u32 me) {
    static const char pick[] = "Select a \"Red-Eyes\" monster to Special Summon.";
    if (STEP == 0x80 || STEP == 0x78) {
        if (!wyvern_ready(me)) return 0;
        if (STEP == 0x80 && !me) { ask("Remove Red-Eyes Wyvern in your Graveyard from play and Special Summon a \"Red-Eyes\" monster?"); return 0x78; }
        if (!me && !ANSWER) return 0;
        send(me, 0xD4, PILE(me, GRAVE)[wyvern_place(me) - 1]);
        return 0x70;
    }
    if (STEP == 0x70) STEP = 0x80;
    return choose(e, me, FROM_GRAVE, RED_MONSTER, 1, pick, 0);
}

// ---- Red-Eyes Darkness Dragon ----
static u32 darkness_ready(u32 p) {
    u32 z = dragon_zone(p);
    return z < 5 && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && can_tribute() && (u16)tributable(p, z) && (u16)may_summon(p) && hand_place(p, DARKNESS);
}
static u32 darkness_leaves(u32 p) { u32 i = hand_place(p, DARKNESS), c = i ? PILE(p, IN_HAND)[i - 1] : 0; if (c) send(p, 0xC2, c); return c; }
static u32 darkness_action(void) {                                  // Special Summon in the menu, as Cyber Dragon's
    u32 c;
    switch (MENU_STEP >> 2 & 0xFF) {
    case 0: if (!darkness_ready(0)) return 0; cv->paid = 1; tribute(0, dragon_zone(0)); break;
    case 1: if (!(c = darkness_leaves(0))) return 0; cv->entry = c; break;
    case 2: c = cv->entry; special_summon(0, &c, 1, 1); break;
    default: return 0;
    }
    MENU_STEP = MENU_STEP + 4;
    return 1;
}
static u32 darkness_bonus(u32 p, u32 z) { return stands(p, z, DARKNESS) ? 300 * in_grave(p, DRAGON, 0) : 0; }

// ---- Inferno Fire Blast ----
static u32 scorched(u32 p, u32 z) { return td->scorched[p] == TURN + 1 && z < 5 && number_of(word_at(p, z)) == RED_EYES; }           // no attack
static u32 blast_ready(u32 p) { return dragon_zone(p) < 5 && td->struck[p] != TURN + 1; }
static void joey_order(u32 what) {
    u32 p = what >> 15 & 1, z = battle_zone(p);
    if (((what & 0x7FFF) == 0x33 || (what & 0x7FFF) == 0x34) && z < 5 && number_of(word_at(p, z)) == RED_EYES) td->struck[p] = TURN + 1;
}

// ---- together ----
static u32 joey_idle(void) {
    if (metal_idle()) return 1;
    if (phase_now() == 5 && td->wyvern != TURN + 1) {
        u32 p = my_turn(1);
        td->wyvern = TURN + 1;                                      // once per turn
        if (wyvern_ready(p)) { queue_trigger((PILE(p, GRAVE)[wyvern_place(p) - 1] & 0xFFF) | 3 << 21 | 0x1E << 25 | p << 31, 0); return 1; }
    }
    return 0;
}
static u32 joey_effect(Entry *e, u32 me, u32 z, u32 n) {
    u32 at;
    switch (n) {
    case BLACK_METAL: return metal_effect(e, me, z);
    case WYVERN: return wyvern_effect(e, me);
    case RED_SPIRIT: return choose(e, me, FROM_GRAVE, RED_MONSTER, 1, "Select a \"Red-Eyes\" monster to Special Summon.", 0);
    case INFERNO:
        if ((at = dragon_zone(me)) < 5) damage(1 - me, original_atk(word_at(me, at)));
        td->scorched[me] = TURN + 1;
        return 0;
    }
    return 0;
}
static u32 joey_condition(Entry *e) {
    u32 me = e->who & 1, z = e->who >> 4 & 63;
    switch (number_of(e->card)) {
    case BLACK_METAL: return best_red(me) < 5 && (z > 4 || spell_zone(me) >= 0);
    case RED_SPIRIT: return possible(me, FROM_GRAVE, RED_MONSTER) != 0;
    case INFERNO: return blast_ready(me);
    }
    return 1;
}
static u32 joey_actions(u32 r) {                                    // the menu of the card under the cursor; the player's
    if (CURSOR[1] == HAND_ROW) {
        u32 n = number_of(card_here());
        if (n == DARKNESS) return (r & ~0x30) | (darkness_ready(0) ? 0x801 : 0);
        if (n == BLACK_METAL && metal_acts(0)) r |= 0x41;           // Activate
    }
    if (phase_now() == 3 && !CURSOR[1] && scorched(0, CURSOR[2])) r &= ~ATTACK;
    return r;
}
static u32 jinzo(void) { for (u32 i = 0; i < 10; i++) if (stands(i & 1, i >> 1, 419)) return 1; return 0; }       // Trap Cards are negated
static u32 spirit_zone(void) {                                      // of a Set Red-Eyes Spirit the computer may activate, or 0
    for (u32 z = 5; z < 10; z++) {
        if (number_of(word_at(1, z)) != RED_SPIRIT || face_up(1, z) || !(ZONE(1, z)[0x91] & 4) || jinzo()) continue;
        Entry own;
        own.card = word_at(1, z) & 0xFFF; own.who = 1 | z << 4; own.flags = own.count = 0; own.p6 = own.p8 = 0;
        if (activable(&own, 0, 0) && possible(1, FROM_GRAVE, RED_MONSTER)) return z;
    }
    return 0;
}
static u32 joey_plan(void) {                                        // the computer. -> what to do in `computer`
    if (darkness_ready(1)) return 60;
    if (spirit_zone()) return 65;
    return metal_ready(1) && holds(1, BLACK_METAL) ? 66 : 0;
}
static void play_spirit(void) {                                     // turned up and activated of its own accord, not as an answer to something
    u32 z = spirit_zone();
    if (!z) return;
    order(0x8007, 0, 0, 0); turn_up(1, z, 0);
    queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0);
}
static u32 blast_wanted(void) {                                     // when it wins the duel, or when the Dragon would not get past what stands there
    return holds(1, INFERNO) && blast_ready(1) && (SIDE(0, 0, u16) <= 2400 || strongest(0) >= 2400);
}

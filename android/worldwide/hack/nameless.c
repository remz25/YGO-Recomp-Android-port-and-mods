// The cards of the Nameless Duelist's five decks (../rival.toml) that the game did not have. Part of converge.c, behind bakura.c. Luster Dragon and Luster Dragon #2 have no effect;
// Spear Dragon has his by two lists of the game (make_wwe.py). Where the others differ from the real cards: ../../research/worldwide-edition.md.
enum { LIGHT_CARD = 0xA0, DARK_CARD };                              // more for `wanted`: a monster of a Graveyard that pays for the Envoy
#define ATTACKED(p) SIDE(p, 0x26, u16)                              // the game's own: one bit a zone
#define F_ATK(p) (*(volatile u16 *)(BATTLE + 0x10 + 12 * (p)))
#define F_HURT(p) (*(volatile u16 *)(BATTLE + 0x12 + 12 * (p)))     // Life Points this player loses
#define F_CARD(p) (*(volatile u16 *)(BATTLE + 0xA + 12 * (p)) & 0xFFF)
_Static_assert(sizeof(Bakura) <= 0xA0 && sizeof(Nameless) <= 0x60, "size");

static u32 is_dragon(u32 word) { u32 s = STATS[number_of(word)]; return (s >> 20 & 31) == DRAGON; }
static u32 level_of(u32 word) { return STATS[number_of(word)] >> 25 & 15; }
static void rethink(u32 p) { if (p && my_turn(1)) cv->phase = 0xFF; }                         // the computer looks at its plans once more

// ---- Lord of D. ----
static u32 lord_there(void) { for (u32 i = 0; i < 10; i++) if (stands(i / 5, i % 5, LORD_D)) return 1; return 0; }
u32 no_target(u32 p, u32 z) { return z < 5 && (stands(p, z, OBELISK) || (face_up(p, z) && lord_there() && (kind_now(p, z) & 31) == DRAGON)); }

// ---- Marauding Captain: the other Warriors behind him cannot be attacked. Cave Dragon ----
static u32 behind_captain(u32 p, u32 z) {
    if (z > 4 || !face_up(p, z) || (kind_now(p, z) & 31) != WARRIOR) return 0;
    for (u32 i = 0; i < 5; i++) if (i != z && stands(p, i, CAPTAIN)) return 1;
    return 0;
}
static u32 nobody_open(u32 p) {                                     // player p has monsters, and none of them can be attacked
    u32 any = 0;
    for (u32 z = 0; z < 5; z++) if (word_at(p, z) & 0xFFF && !message_at(p, z)) { if (!behind_captain(p, z)) return 0; any = 1; }
    return any;
}
static u32 stuck(u32 p, u32 z) { return stands(p, z, CAVE) && !others(p, DRAGON, z); }
static u32 no_summon(u32 p, u32 word) { u32 n = number_of(word); return n == ENVOY || (n == CAVE && monsters_of(p) > 0); }
static u32 other_target(u32 r, u32 z, u16 *to) {                    // the computer's choice, if the Captain is in its way
    Monster m, k; u32 best = 5; int worth = -1;
    if (stuck(1, z)) return 0;
    if (!(u16)r || to[0] & 2 || !behind_captain(0, to[0] >> 7 & 7)) return r;
    monster_with_bonus(1, z, &m);
    for (u32 i = 0; i < 5; i++) if (word_at(0, i) & 0xFFF && !behind_captain(0, i) && !message_at(0, i)) {
        int v = 1400;                                               // nobody knows what lies there
        if (face_up(0, i)) monster_with_bonus(0, i, &k), v = ZONE(0, i)[6] & 1 ? k.def : k.atk;
        if (v < m.atk && v > worth) worth = v, best = i;
    }
    if (best > 4) return 0;
    to[0] = (to[0] & ~(7 << 7)) | best << 7;
    return r;
}

// ---- a card out of the hand or the Graveyard, for call_forth ----
static u32 called_nameless(u32 me, u32 word, u32 what, u32 from_grave, u32 i) {      // 4: Flute, 5: Darkness Metal Dragon, 6: Marauding Captain
    if ((STATS[number_of(word)] >> 20 & 31) > REPTILE || (STATS[number_of(word)] >> 18 & 3) > 1 + from_grave || (u16)not_special(word)) return 0;
    if (from_grave && (what != 5 || !(u16)may_revive(me, i))) return 0;
    return what == 6 ? level_of(word) <= 4 : is_dragon(word) && (what == 4 || number_of(word) != DARK_METAL);
}
static u32 can_call(u32 me, u32 what) { return (u16)may_summon(me) && free_zones(me) > 0 && gather_called(me, what); }

// ---- what pays for a Special Summon out of the hand ----
static u32 dragon_to_give(u32 p, u32 z) { return z < 5 && face_up(p, z) && !message_at(p, z) && !is_god(word_at(p, z)) && (kind_now(p, z) & 31) == DRAGON; }
static u32 metal_comes(u32 p) {
    if (!main_phase(p) || nl->came[p] == TURN + 1 || !(u16)may_summon(p) || !hand_place(p, DARK_METAL)) return 0;
    for (u32 z = 0; z < 5; z++) if (dragon_to_give(p, z)) return 1;
    return 0;
}
static u32 envoy_wanted(u32 what, u32 card) { u32 s = STATS[number_of(card)]; return (s >> 20 & 31) <= REPTILE && s >> 29 == (what == LIGHT_CARD ? A_LIGHT : A_DARK); }
static u32 payer(u32 p, u32 what) {                                 // of the Graveyard, the weakest; 0: none
    u32 best = 0;
    for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) { u32 c = PILE(p, GRAVE)[i]; if (envoy_wanted(what, c) && (!best || original_atk(c) < original_atk(best))) best = c; }
    return best;
}
static u32 guards_graves(u32 p) { for (u32 z = 0; z < 5; z++) if (stands(p, z, 1052)) return 1; return 0; }        // Kycoo: nothing is removed from the other Graveyard
static u32 envoy_comes(u32 p) { return !guards_graves(!p) && main_phase(p) && (u16)may_summon(p) && free_zones(p) > 0 && hand_place(p, ENVOY) && payer(p, LIGHT_CARD) && payer(p, DARK_CARD); }
static u32 leaves_hand(u32 p, u32 number) { u32 i = hand_place(p, number), c = i ? PILE(p, IN_HAND)[i - 1] : 0; if (c) send(p, 0xC2, c); return c; }
static void envoy_pays(u32 p, u32 light, u32 dark) { send(p, 0xD4, light); send(p, 0xD4, dark); }
static void envoy_list(u32 what) {
    u32 n = 0;
    open_list(0, -1, 0, 0);
    for (u32 i = 0; i < SIDE(0, N_GRAVE, u8); i++) if (envoy_wanted(what, PILE(0, GRAVE)[i])) LIST_KIND[n] = 4, LIST[n++] = PILE(0, GRAVE)[i];
    LIST_COUNT = n;
}
// Special Summon in the menu of the hand. -> 0: done
static u32 nameless_action(u32 card) {
    u32 c, step = MENU_STEP >> 2 & 0xFF, z = CURSOR[2];
    if (step > 9) switch (step) {                                   // the card comes
    case 10: if (!(c = leaves_hand(0, card))) return 0; cv->entry = c; break;
    case 11: c = cv->entry; special_summon(0, &c, 1, 1); break;
    default: return 0;
    } else if (card == DARK_METAL) switch (step) {
    case 0: if (!metal_comes(0)) return 0; message("Select a face-up Dragon to remove from play. (B: stop)"); break;
    default:
        if (KEYS_NEW & B) return sound(2), 0;
        if (!move_cursor(0xF0)) return 1;
        if (CURSOR[0] || CURSOR[1] || !dragon_to_give(0, z)) return sound(3), 1;
        nl->came[0] = TURN + 1; cv->paid = 1; banish(0, z, 0);
        MENU_STEP = (MENU_STEP & ~0x3FC) | 10 << 2;
        return 1;
    } else {
        switch (step) {
    case 0: if (!envoy_comes(0)) return 0; list_top(); message("Select a LIGHT monster in your Graveyard to remove from play."); break;
    case 1: envoy_list(LIGHT_CARD); break;
    case 2: nl->paid = chosen_card(); list_top(); message("Select a DARK monster in your Graveyard to remove from play."); break;
    case 3: envoy_list(DARK_CARD); break;
    default: cv->paid = 1; envoy_pays(0, nl->paid, chosen_card()); MENU_STEP = (MENU_STEP & ~0x3FC) | 10 << 2; return 1;
        }
    }
    MENU_STEP = MENU_STEP + 4;
    return 1;
}

// ---- once per turn, in the menu of the field ----
static u32 breaker_ready(u32 p, u32 z) { return stands(p, z, WAR_MAGE) && td->skilled[p][z] == (word_at(p, z) & 0xFFF) && td->counters[p][z]; }
static u32 any_spell(u32 p) { for (u32 z = 5; z < 11; z++) if (word_at(p, z) & 0xFFF) return 1; return 0; }
static u32 nameless_acts(u32 n, u32 p, u32 z) {
    if (z > 4 || !main_phase(p) || !stands(p, z, n)) return 0;
    switch (n) {
    case WAR_MAGE: return breaker_ready(p, z) && (any_spell(0) || any_spell(1));
    case DARK_METAL: return nl->called[p] != TURN + 1 && can_call(p, 5);
    case ENVOY: return nl->struck[p] != TURN + 1 && !(ATTACKED(p) >> z & 1) && (monsters_of(p) > 1 || monsters_of(!p) > 0);
    }
    return 0;
}

// ---- around a battle ----
static void nameless_order(u32 what) {                              // every command of the duel; 0x31: the battle is fought
    if ((what & 0x7FFF) != 0x31) return;
    u32 a = what >> 15 & 1, d = !a, z = battle_zone(d);
    nl->bounce = nl->duel = 0;
    if (BATTLE[0] & 2) {                                            // directly
        if (number_of(F_CARD(a)) == REAPER && F_HURT(d) && !(COPY(a)[0x91] & 8)) nl->drains = 1 + a, nl->at = battle_zone(a);
        return;
    }
    if (number_of(F_CARD(d)) == BOUNDER && !(BATTLE[8 + 12 * d] & 0x10) && !(COPY(d)[0x91] & 8)) nl->bounce = F_ATK(a), nl->bouncer = F_CARD(d), nl->owner = d, nl->at = z;
    for (u32 p = 0; p < 2; p++) if (number_of(F_CARD(p)) == LADY && !(COPY(p)[0x91] & 8) && !nl->duel) nl->duel = 1 + p;
    for (u32 p = 0; p < 2; p++) nl->fought[p] = F_CARD(p), nl->ring[p] = battle_zone(p);
}
static u32 in_grave_of(u32 word) { for (u32 p = 0; p < 2; p++) for (u32 i = SIDE(p, N_GRAVE, u8); i--;) if ((PILE(p, GRAVE)[i] & 0xFFF) == word) return 1 + p + 2 * i; return 0; }
static void out_of_play(u32 p) {                                    // the fighter of player p, wherever it is now
    u32 z = nl->ring[p], c = nl->fought[p], at;
    if (z < 5 && (word_at(p, z) & 0xFFF) == c) banish(p, z, 0);
    else if ((at = in_grave_of(c))) at--, send(at & 1, 0xD4, PILE(at & 1, GRAVE)[at >> 1]);
}
static u32 lady_wants(u32 me) {                                     // the computer: not if the other one has fallen already
    u32 z = nl->ring[!me]; Monster m;
    if (z > 4 || (word_at(!me, z) & 0xFFF) != nl->fought[!me]) return 0;
    if (!face_up(!me, z)) return 0;
    monster_with_bonus(!me, z, &m);
    return (word_at(me, nl->ring[me]) & 0xFFF) != nl->fought[me] || m.atk > 1500;
}
static void nameless_fights(void) {                                 // the result is worked out: bit 3 of a side = destroyed
    for (u32 p = 0; p < 2; p++) {
        volatile u8 *f = BATTLE + 8 + 12 * p; u32 z = battle_zone(p);
        if (!(f[0] & 8) || z > 4 || number_of(F_CARD(p)) != REAPER || COPY(p)[0x91] & 8 || nl->outlived[p][z] == TURN + 1) continue;
        f[0] &= ~8; nl->outlived[p][z] = TURN + 1;                      // only the first battle of a turn that would destroy it
    }
}
static void envoy_wins(u32 me, u32 card, u32 z) {                   // one more attack
    if (number_of(card) != ENVOY || !my_turn(me) || nl->struck[me] == TURN + 1 || !stands(me, z, ENVOY)) return;
    nl->struck[me] = TURN + 1;
    ATTACKED(me) = ATTACKED(me) & ~(1 << z);
}
static void head_falls(u32 word) {                                  // destroyed, on its way to the Graveyard
    u32 p = word >> 12 & 1;
    if (number_of(word) == BEHEMOTH && !nl->risen[p]) nl->heads[p] = TURN + 1;
}
static u32 head_loses(u32 p, u32 z) { return number_of(word_at(p, z)) == BEHEMOTH && nl->small[p][z] == (word_at(p, z) & 0xFFF); }

// ---- a card is chosen as a target ----
static u32 aims_at(Entry *e, u32 number) {                          // -> 1 + 5 * player + zone
    u32 p = e->target[0] & 1, z = e->target[0] >> 8;
    return (e->count & 7) - 1 < 2 && z < 5 && !(e->target[0] & 0xFE) && stands(p, z, number) && (word_at(p, z) & 0xFFF) == (e->target[1] & 0xFFF) ? 1 + 5 * p + z : 0;
}
static u32 aimed(Entry *e) {                                        // from run_effect. -> 1: Chaos Command Magician negates it
    u32 at = aims_at(e, REAPER);
    if (at) nl->reaped |= 1 << (at - 1);
    return (STATS[number_of(e->card)] >> 20 & 31) <= REPTILE && aims_at(e, COMMANDER);
}

// ---- arrivals, and when nothing is being carried out ----
static void nameless_arrival(u32 p, u32 z, u32 word, u32 how) {
    nl->small[p][z] = how == 7 && nl->rises == 1 + p && number_of(word) == BEHEMOTH ? word : 0;
    nl->rises = 0; nl->outlived[p][z] = 0;
    if (how == 5 && number_of(word) == CAPTAIN) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word;
    if (how == 5 && number_of(word) == WAR_MAGE) td->skilled[p][z] = word, td->counters[p][z] = 1, draw_zone(p, z);
    if (number_of(word) - DARK_METAL < 15) rethink(p);
}
static u32 wears(u32 p, u32 z) {                                    // an Equip Card has chosen it
    for (u32 k = 0; k < TIES(p, z); k++) if ((TIED_AS(p, z, k) & 0xFF) == 1) return 1;
    return 0;
}
static u32 nameless_idle(void) {
    u32 at = nl->at, a = nl->drains, d = nl->duel, n = nl->bounce;
    if (damage_step()) return 0;
    for (u32 i = 0; i < 10; i++) if (nl->reaped >> i & 1 || (stands(i / 5, i % 5, REAPER) && wears(i / 5, i % 5))) {
        nl->reaped &= ~(1 << i);
        if (stands(i / 5, i % 5, REAPER)) { destroy_card(i / 5, i % 5); return 1; }
    }
    if (n) {
        u32 p = nl->owner, there = (word_at(p, at) & 0xFFF) == nl->bouncer;
        nl->bounce = 0; nl->hits = n;
        queue_trigger(nl->bouncer | at << 16 | (there ? 2 : 3) << 21 | 0x22 << 25 | p << 31, 0);
        return 1;
    }
    if (a) {
        nl->drains = 0;
        if (SIDE(a & 1, N_HAND, u8) && stands(a - 1, at, REAPER)) { queue_trigger((word_at(a - 1, at) & 0xFFF) | at << 16 | 2 << 21 | 0x22 << 25 | (a - 1) << 31, 0); return 1; }
    }
    if (d) {
        d--; nl->duel = 0; at = nl->ring[d];
        if (!d || lady_wants(1)) { queue_trigger(nl->fought[d] | at << 16 | ((word_at(d, at) & 0xFFF) == nl->fought[d] ? 2 : 3) << 21 | 0x22 << 25 | d << 31, 0); return 1; }
    }
    if (phase_now() == 5) for (u32 p = 0; p < 2; p++) if (nl->heads[p] == TURN + 1) {
        u32 i = 0;
        nl->heads[p] = 0;
        while (i < SIDE(p, N_GRAVE, u8) && number_of(PILE(p, GRAVE)[i]) != BEHEMOTH) i++;
        if (i == SIDE(p, N_GRAVE, u8) || free_zones(p) <= 0 || !(u16)may_summon(p)) continue;
        nl->risen[p] = 1;
        queue_trigger((PILE(p, GRAVE)[i] & 0xFFF) | 3 << 21 | 0x1E << 25 | p << 31, 0);
        return 1;
    }
    return 0;
}

// ---- the effects ----
static u32 nameless_effect(Entry *e, u32 me, u32 z, u32 n) {
    u32 kind = e->who >> 10, r, c;
    switch (n) {
    case CAPTAIN:
        if (STEP == 0x80 && !me) { if (!can_call(me, 6)) return 0; ask("Special Summon a monster of Level 4 or lower from your hand?"); return 0x70; }
        if (STEP == 0x70) { if (!ANSWER) return 0; STEP = 0x80; }
        return call_forth(e, me, 6);
    case FLUTE:
        if (STEP == 0x80) { if (!lord_there()) return 0; nl->tunes = 0; }
        if (STEP == 0x71) { if (!can_call(me, 4)) return 0; if (!me) return ask("Special Summon another Dragon?"), 0x70; }
        if (STEP == 0x70 && !ANSWER) return 0;
        if (STEP < 0x72) STEP = 0x80;
        if ((r = call_forth(e, me, 4)) || STEP != 0x7D || nl->tunes) return r;
        nl->tunes = 1;
        return 0x71;
    case DARK_METAL:
        if (STEP == 0x80) { if (nl->called[me] == TURN + 1) return 0; nl->called[me] = TURN + 1; }
        return call_forth(e, me, 5);
    case WAR_MAGE:
        if (STEP == 0x60) return 0;
        if (STEP == 0x80) { if (!breaker_ready(me, z)) return 0; td->counters[me][z] = td->skilled[me][z] = 0; draw_zone(me, z); }
        return point(e, me, (me ? SPELLS_TRAPS : SPELLS_TRAPS << 16 | SPELLS_TRAPS) | MUST, 1, destroy_target, "Select a Spell or Trap Card to destroy.", 0);
    case ENVOY:
        if (STEP == 0x60) return 0;
        if (STEP == 0x80) nl->struck[me] = TURN + 1, gd->tired |= 1 << (5 * me + z);
        return point(e, me, (MONSTERS << 16 | MONSTERS) | MUST, 1, banish_target, "Select a monster to remove from play.", 0);
    case BOUNDER:
        if (STEP == 0x80) { damage(1 - me, nl->hits); return 0x7F; }
        if (stands(me, z, BOUNDER)) destroy_card(me, z);
        return 0;
    case REAPER: if (SIDE(!me, N_HAND, u8)) discard_random(!me, 1, 1); return 0;
    case LADY:
        if (STEP == 0x80 && !me) { ask("Remove both monsters of this battle from play?"); return 0x7F; }
        if (me || ANSWER) out_of_play(!me), out_of_play(me);
        return 0;
    case BEHEMOTH:
        for (u32 i = 0; i < SIDE(me, N_GRAVE, u8); i++) if (number_of(c = PILE(me, GRAVE)[i]) == BEHEMOTH) {
            if (kind != 0x1E || free_zones(me) <= 0) return 0;
            send(me, 0xD3, c); nl->rises = 1 + me; special_summon(me, &c, 1, 0x30);
            return 0;
        }
    }
    return 0;
}
static u32 nameless_condition(Entry *e) { return number_of(e->card) != FLUTE || (lord_there() && can_call(e->who & 1, 4)); }
static u32 nameless_actions(u32 r) {                                // the menu of what is under the cursor; the player's
    if (CURSOR[1] == HAND_ROW) {
        u32 n = number_of(card_here());
        if (n == ENVOY) return (r & ~0x30) | (envoy_comes(0) ? 0x801 : 0);
        if (n == DARK_METAL && metal_comes(0)) r |= 0x801;
    }
    if (phase_now() == 3 && !CURSOR[1] && (stuck(0, CURSOR[2]) || nobody_open(1))) r &= ~ATTACK;
    return r;
}

// Kycoo hits: the game asks the player which cards are removed, also when he is the computer's.
u32 kycoo(Entry *e, u32 x) {
    u32 best = 0; int most = -1;
    if (!(e->who & 1)) return ((u32 (*)(Entry *, u32))0x080454CD)(e, x);
    if (e->flags & 4 || STEP < 0x7F) return 0;
    for (u32 i = 0; i < SIDE(0, N_GRAVE, u8); i++) {
        u32 c = PILE(0, GRAVE)[i]; int v = (STATS[number_of(c)] >> 20 & 31) > REPTILE ? -1 : (int)original_atk(c);
        if (v > most) most = v, best = c;
    }
    if (best) send(0, 0xD4, best);
    return STEP - 1;
}
// Nobleman of Extermination: the same, for its target.
F(game_picks_set, 0x4BAD0, u32, Entry *);
F(aim_at, 0x47F78, void, Entry *, u32, u32);
u32 picks_set(Entry *e) {
    if (!(e->who & 1)) return game_picks_set(e);
    for (u32 z = 5; z < 10; z++) if (word_at(0, z) & 0xFFF && !face_up(0, z)) { e->count = e->count & ~7; aim_at(e, 0, z); break; }
    return 1;
}
// ---- the computer ----
static u32 zone_of(u32 number) { u32 z = 0; while (z < 5 && !nameless_acts(number, 1, z)) z++; return z; }
static u32 lord_first(void) {                                       // Lord of D. for the Flute that waits in the hand
    return holds(1, FLUTE) && holds(1, LORD_D) && !lord_there() && gather_called(1, 4) && free_zones(1) > 1 && !(SIDE(1, 8, u8) & 0x10) && (u16)game_summonable(1, PILE(1, IN_HAND)[holds(1, LORD_D) - 1]);
}
static u32 give_zone(void) {                                        // for Darkness Metal Dragon: its weakest Dragon, if he is better
    u32 best = 5; int low = 2500; Monster m;
    for (u32 z = 0; z < 5; z++) if (dragon_to_give(1, z)) { monster_with_bonus(1, z, &m); if (m.atk < low) low = m.atk, best = z; }
    return best;
}
static u32 nameless_plan(void) {                                    // -> what to do in `computer`
    if (zone_of(WAR_MAGE) < 5 && any_spell(0)) return 87;
    if (lord_first()) return 90;
    if (zone_of(DARK_METAL) < 5) return 88;
    if (metal_comes(1) && give_zone() < 5) return 83;
    if (envoy_comes(1)) return 86;
    return zone_of(ENVOY) < 5 && strongest(0) >= 3000 ? 89 : 0;
}
static u32 nameless_plays(u32 what) {                               // -> what is next
    u32 n = what == 87 ? WAR_MAGE : what == 88 ? DARK_METAL : ENVOY, z;
    switch (what) {
    case 83: nl->came[1] = TURN + 1; banish(1, give_zone(), 0); cv->card = DARK_METAL; return 84;
    case 86: envoy_pays(1, payer(1, LIGHT_CARD), payer(1, DARK_CARD)); cv->card = ENVOY; return 84;
    case 84: cv->entry = leaves_hand(1, cv->card); return 85;
    case 85: { u32 c = cv->entry; if (c) special_summon(1, &c, 1, 1); break; }
    case 90: summon_from_hand(1, holds(1, LORD_D) - 1, free_zone(1), 0, 1); SIDE(1, 8, u8) = SIDE(1, 8, u8) | 0x30; break;
    default: if ((z = zone_of(n)) < 5) queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0);
    }
    cv->phase = 0xFF;
    return 0;
}
static u32 nameless_spell(void) {                                   // two of the game's own cards it never played, from the rival's decks. -> played one
    int most = 0; Monster m; u32 there = 0;
    for (u32 z = 0; z < 5; z++) if (face_up(1, z)) { monster_with_bonus(1, z, &m); if (m.atk > most) most = m.atk; }
    for (u32 i = 0; i < SIDE(1, N_DECK, u8); i++) there |= number_of(PILE(1, DECK)[i]) - 789 < 3;      // one of the three Dark Magicians
    if (there && most < 2500 && SIDE(1, 0, u16) >= 3000 && free_zones(1) > 0 && game_try_spell(0x4BC)) return 1;        // Dark Magic Curtain
    for (u32 z = 5; z < 10; z++) if (word_at(0, z) && !face_up(0, z)) return game_try_spell(0x486);                    // Nobleman of Extermination
    return 0;
}

// Cards around The Winged Dragon of Ra, Yami Marik's prizes (../masters.toml): Reactor Slime, Guardian Slime, Ancient Chant, Soul Crossing, The True Sun God.
// Part of converge.c, behind toons.c. Where they differ from the real cards: ../../research/worldwide-edition.md.
enum { SUN_SPELL = 0x9A, SUN_CARD, SUN };                            // more for `wanted`: a Spell that names Ra; any card that does, or he himself; only he
#define SLIME_ZONE_ORDER 0xA3                                        // a token comes: zone | from << 8, 1 Kuriboh, 2 Sheep, 3 Slime
static u32 sun_wanted(u32 what, u32 card) {
    u32 n = number_of(card);
    return n == RA ? what != SUN_SPELL : n == CHANT ? what != SUN : n == TRUE_SUN ? what == SUN_SPELL : n == GUARDIAN && what == SUN_CARD;
}
static u32 stands_any(u32 p, u32 number) { for (u32 z = 5; z < 10; z++) if (stands(p, z, number)) return z; return 0; }
static int sun_worth(u32 word) {                                    // for the computer, when it searches
    u32 n = number_of(word), has = holds(1, RA) != 0;
    if (n == TRUE_SUN) return stands_any(1, TRUE_SUN) || holds(1, TRUE_SUN) ? 1 : has ? 5 : 300;
    if (n == CHANT) return has ? 200 : holds(1, CHANT) ? 10 : 400;      // it fetches him and lets him come in the same turn
    return n == RA ? 350 : 100;
}

// ---- the Tribute Summon of a God ----
u32 god_allowed(u32 p) {                                            // Reactor Slime forbids every other Summon
    u32 was = SIDE(p, 7, u8), r;
    if (ml->locked[p]) SIDE(p, 7, u8) = was & ~0x10;
    r = (u16)may_summon(p);
    SIDE(p, 7, u8) = was;
    return r;
}
static void offered(u32 p, u32 z) {                                 // before the Tribute: what the three are worth, for Ancient Chant
    u32 s = STATS[number_of(word_at(p, z))];
    ml->sum[0] += 10 * (s >> 9 & 511); ml->sum[1] += 10 * (s & 511);
}
static u32 chant_in_grave(u32 p) { for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == CHANT) return PILE(p, GRAVE)[i]; return 0; }
static u32 only_tributes(u32 p, u32 card) { return ml->only[p] && !tributes_for(card); }

// ---- Reactor Slime ----
static u32 reactor_ready(u32 p, u32 z) { return main_phase(p) && stands(p, z, REACTOR) && ml->slimed[p] != TURN + 1 && free_zones(p) >= 2 && (u16)may_summon(p); }
static void slime(u32 p, u32 from) { int z = free_zone(p); if (z >= 0) order(p << 15 | SLIME_ZONE_ORDER, z | from << 8, 3, 0); }
static u32 reactor(u32 me, u32 z) {
    if (STEP == 0x80) { if (free_zones(me) < 2) return 0; ml->slimed[me] = TURN + 1; slime(me, z); return 0x7F; }
    slime(me, z);
    ml->locked[me] = 1; SIDE(me, 7, u8) = SIDE(me, 7, u8) | 0x10;
    if (me) cv->phase = 0xFF;
    return 0;
}
static u32 reactor_zone(u32 p) { for (u32 z = 0; z < 5; z++) if (stands(p, z, REACTOR)) return z; return 5; }

// ---- Soul Crossing ----
static u32 gods_in_hand(u32 p, u32 c) { (void)p; return is_god(c); }
static u32 can_cross(u32 me) {
    return (phase_now() == 2 || phase_now() == 4) && can_tribute() && god_tributes(me) + god_tributes(!me) >= 3 && (free_zones(me) > 0 || god_tributes(me)) && god_allowed(me) && from_hand(me, gods_in_hand);
}
static u32 crossing(Entry *e, u32 me) {
    u32 c, k, n = 0;
    switch (STEP) {
    case 0x80:
        if (!can_cross(me)) return 0;
        e->target[3] = 0;
        c = LIST[0];
        for (k = 1; k < LIST_COUNT; k++) if (me && number_of(LIST[k]) == RA) c = LIST[k];
        if (me || LIST_COUNT == 1) goto chosen;
        list_top(); message("Select the God to Tribute Summon.");
        return 0x7F;
    case 0x7F: open_list(0, -1, 0, 0); from_hand(0, gods_in_hand); return 0x7E;
    case 0x7E:
        c = chosen_card();
    chosen:
        e->target[2] = number_of(c);
        if (!me) return message("Select 3 monsters of either side to Tribute."), 0x7D;
        for (; n < 3; n++) {                                        // the player's best, then its own weakest; one place has to be free
            u32 at = 10; int best = -1; Monster m;
            for (k = 0; k < 5; k++) if (!(e->target[3] >> k & 1) && god_takes(0, k)) {
                int atk = 1000;
                if (face_up(0, k)) monster_with_bonus(0, k, &m), atk = m.atk;
                if (atk > best) best = atk, at = k;
            }
            if (at > 9 || (n == 2 && free_zones(1) <= 0)) { u32 z = weakest(1, e->target[3] >> 5); if (z < 5) at = 5 + z; }
            if (at > 9) return 0;
            e->target[3] |= 1 << at;
        }
        goto given;
    case 0x7D:
        for (k = 0; k < 10; k++) if (e->target[3] >> k & 1) { u32 place = (k > 4) | (k % 5) << 8; mark_zone(place, place, 312); }
        if (!move_cursor(MONSTERS << 16 | MONSTERS)) return 0x7D;
        if (CURSOR[1] || !god_takes(CURSOR[0], CURSOR[2])) return sound(3), 0x7D;
        e->target[3] ^= 1 << (5 * CURSOR[0] + CURSOR[2]);
        sound(1);
        for (k = 0; k < 10; k++) n += e->target[3] >> k & 1;
        if (n < 3) return 0x7D;
        if (free_zones(0) <= 0 && !(e->target[3] & 31)) return e->target[3] = 0, message("One of them has to be yours: no zone is free."), 0x7D;
    given:
        ml->sum[0] = ml->sum[1] = 0;
        for (k = 0; k < 10; k++) if (e->target[3] >> k & 1) { offered(me ? k < 5 ? 0 : 1 : k > 4, k % 5); tribute(me ? k < 5 ? 0 : 1 : k > 4, k % 5); }
        if (e->target[3] & (me ? 31 : 31 << 5)) ml->crossed[me] = TURN + 1;
        return 0x7C;
    case 0x7C:
        e->target[1] = SIDE(me, 8, u8) & 0x30;
        god_comes(me, e->target[2]);
        return 0x7B;
    case 0x7B:
        SIDE(me, 8, u8) = (SIDE(me, 8, u8) & ~0x30) | e->target[1];       // the turn's own Normal Summon stays as it was
        ml->acts[me] = 0;
    }
    return 0;
}
// Having Tributed a monster of the opponent's: one card or effect a turn until the end of the next turn, apart from the Gods'.
static u32 spent(u32 p, u32 card) { return ml->crossed[p] && (u16)(TURN + 1 - ml->crossed[p]) <= 1 && ml->acts[p] && !is_god(card); }
static void counts_act(Entry *e) { if (STEP == 0x80 && !is_god(e->card)) { u32 p = e->who & 1; if (ml->acts[p] < 9) ml->acts[p] = ml->acts[p] + 1; } }

// ---- what happens around them ----
static u32 hurt_in_battle(u32 p) { return *(volatile u16 *)(BATTLE + 0x12 + 12 * p); }       // the damage of each side
static void sun_order(u32 what, u32 n) {                            // Life Points are lost: in battle, or by an effect of the opponent's?
    u32 p = what >> 15 & 1;
    if ((what & 0x7FFF) == 0x43 && n && (cv->acting == 2 - p || (!cv->acting && phase_now() == 3 && hurt_in_battle(p)))) ml->hurt[p] = 1;
}
static void sun_arrival(u32 p, u32 z, u32 word, u32 how) {
    if (z > 4) return;
    ml->metal &= ~(1 << (5 * p + z));
    if (ml->born_card == (word & 0x1FFF)) ml->born_card = 0;
    if (how == 7 && number_of(word) != RA && (stands_any(0, TRUE_SUN) || stands_any(1, TRUE_SUN))) gd->tired |= 1 << (5 * p + z);
    if (p && my_turn(1) && number_of(word) == REACTOR) cv->phase = 0xFF;                   // the computer thinks again
}
static u32 with_metal(u32 p, u32 z) { return ml->metal >> (5 * p + z) & 1 && number_of(word_at(p, z)) == SLIME_TOKEN; }
static void sun_bonus(u32 p, u32 z, Monster *m) {
    if (with_metal(p, z)) m->atk = 0, m->def += 2500;
    if (ml->born_card && ml->born_card == (word_at(p, z) & 0x1FFF)) m->atk += ml->born[0], m->def += ml->born[1];
}
static u32 count_in(u32 p, u32 number) { u32 n = 0; for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += number_of(PILE(p, GRAVE)[i]) == number; return n; }
static u32 last_in_grave(u32 p, u32 number) { u32 c = 0; for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (number_of(PILE(p, GRAVE)[i]) == number) c = PILE(p, GRAVE)[i] & 0xFFF; return c; }
static void sun_new_turn(void) {
    for (u32 p = 0; p < 2; p++) {
        if (ml->locked[p]) SIDE(p, 7, u8) = SIDE(p, 7, u8) & ~0x10;
        ml->stood[p] = 0; ml->locked[p] = ml->only[p] = ml->acts[p] = ml->hurt[p] = 0; ml->extra[p] = 0;
    }
    ml->turn = TURN; ml->doing = 0;
}
// A question of ours has been answered, or the computer has decided: one step each time nothing else is going on.
enum { NOTHING_, ASK_GUARDIAN, GUARDIAN_COMES, ASK_WALL, WALL_COMES, WALL_STANDS, ASK_RETURN };
static u32 sun_step(void) {
    u32 now = ml->doing, p = ml->who, c, i;
    ml->doing = NOTHING_;
    if ((now == ASK_GUARDIAN || now == ASK_WALL || now == ASK_RETURN) && !p && !ANSWER) return 0;
    switch (now) {
    case ASK_GUARDIAN:
        if (!(i = holds(p, GUARDIAN)) || free_zones(p) <= 0) return 0;
        c = PILE(p, IN_HAND)[i - 1]; ml->entry = c;
        ml->guarded[p] = TURN + 1;
        send(p, 0xC2, c);
        ml->doing = GUARDIAN_COMES;
        return 1;
    case GUARDIAN_COMES: c = ml->entry; if (p) ma->defends = 2; special_summon(p, &c, 1, 1); return 1;
    case ASK_WALL:
        if ((i = reactor_zone(p)) > 4) return 0;
        ml->guard_from = i;
        tribute(p, i);
        ml->doing = WALL_COMES;
        return 1;
    case WALL_COMES:
        if ((int)(i = free_zone(p)) < 0) return 0;
        ml->guard_zone = i;
        slime(p, ml->guard_from);
        ml->doing = WALL_STANDS;
        return 1;
    case WALL_STANDS:
        i = ml->guard_zone;
        if (number_of(word_at(p, i)) == SLIME_TOKEN) { ml->metal |= 1 << (5 * p + i); ZONE(p, i)[6] = ZONE(p, i)[6] | 3; gd->tired |= 1 << (5 * p + i); }
        return 0;
    case ASK_RETURN:
        if (!(i = stands_any(p, TRUE_SUN)) || !gather(p, TO_HAND, SUN)) return 0;
        queue_trigger((word_at(p, i) & 0xFFF) | i << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0);
        return 1;
    }
    return 0;
}
static u32 sun_asks(u32 p, u32 what, const char *text) { ml->doing = what; ml->who = p; if (!p) ask(text); return 1; }
static u32 marik_idle(void) {
    if (!TURN && ml->turn) for (u32 i = 0; i < sizeof *ml; i++) ((volatile u8 *)ml)[i] = 0;
    if (ml->turn != TURN) sun_new_turn();
    if (ml->doing && sun_step()) return 1;
    for (u32 p = 0; p < 2; p++) {
        u32 on = 0, in = count_in(p, GUARDIAN), suns = count_in(p, RA), owner;
        if (ml->extra[p] == TURN + 1 && main_phase(p) && SIDE(p, 8, u8) & 0x10) {           // Ancient Chant: one more, a Tribute Summon
            SIDE(p, 8, u8) = SIDE(p, 8, u8) & ~0x30;
            ml->only[p] = !ml->by_god; ml->extra[p] = 0;
            if (p) cv->phase = 0xFF;
        }
        ml->by_god = 0;
        for (owner = 0; owner < 2; owner++) for (u32 z = 0; z < 5; z++) on += number_of(word_at(owner, z)) == GUARDIAN && (word_at(owner, z) >> 12 & 1) == p;
        for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) on += number_of(PILE(p, IN_HAND)[i]) == GUARDIAN;
        u32 sent = in > ml->fallen[p] && ml->stood[p] > on, dead = suns > ml->suns[p];
        ml->suns[p] = suns;
        if (in != ml->fallen[p] || on > ml->stood[p]) ml->fallen[p] = in, ml->stood[p] = on;     // after a battle it has left the field some moments before it lies in the Graveyard
        if (sent && ml->called[p] != TURN + 1 && gather(p, SEARCH, SUN_SPELL)) {
            ml->called[p] = TURN + 1;
            queue_trigger(last_in_grave(p, GUARDIAN) | 3 << 21 | 0x1E << 25 | p << 31, 0);
            return 1;
        }
        if (dead && stands_any(p, TRUE_SUN)) return sun_asks(p, ASK_RETURN, "Send The True Sun God to the Graveyard to take Ra back to your hand?");
        if (ml->hurt[p]) {
            ml->hurt[p] = 0;
            if (holds(p, GUARDIAN) && free_zones(p) > 0 && (u16)may_summon(p) && ml->guarded[p] != TURN + 1 && SIDE(p, 0, u16)) return sun_asks(p, ASK_GUARDIAN, "Special Summon Guardian Slime from your hand?");
        }
        if (my_turn(!p) && phase_now() == 3 && ml->walled[p] != TURN + 1 && reactor_zone(p) < 5 && can_tribute() && strongest(!p) > 500) {
            ml->walled[p] = TURN + 1;
            return sun_asks(p, ASK_WALL, "Tribute Reactor Slime for a Slime Token with 0 ATK and 3000 DEF?");
        }
    }
    return 0;
}

// ---- together ----
static u32 marik_effect(Entry *e, u32 me, u32 z, u32 n) {
    u32 r;
    switch (n) {
    case REACTOR: return reactor(me, z);
    case CHANT:
        if (STEP != 0x7E) { r = fetch(me, SUN, "Take Ra from your Graveyard? (No: from your Deck)"); return r ? r : 0x7E; }
        if (holds(me, RA)) ml->extra[me] = TURN + 1;
        if (me) cv->phase = 0xFF;
        return 0;
    case CROSSING: return crossing(e, me);
    case TRUE_SUN:
        if (e->who >> 10 == 0x22) {
            if (STEP == 0x80) { destroy_card(me, z); return 0x7F; }
            return gather(me, TO_HAND, SUN) ? fetch(me, SUN, 0) : 0;
        }
        /* fall through */
    case GUARDIAN:
        ma->choosing = 3;
        r = choose(e, me, SEARCH, n == GUARDIAN ? SUN_SPELL : SUN_CARD, 1, "Select a card to add to your hand.", 0);
        ma->choosing = 0;
        return r;
    }
    return 0;
}
static u32 marik_condition(Entry *e) {
    u32 me = e->who & 1;
    switch (number_of(e->card)) {
    case REACTOR: return reactor_ready(me, e->who >> 4 & 63);
    case CHANT: return possible(me, SEARCH, SUN) || possible(me, TO_HAND, SUN);
    case CROSSING: return can_cross(me);
    }
    return 1;
}

// ---- the computer ----
static u32 ra_affordable(void) { return SIDE(1, 0, u16) >= 4000 || (int)SIDE(1, 0, u16) - 100 >= (int)SIDE(0, 0, u16); }
static u32 marik_spell(void) {
    u32 n = bakura_spell();
    if (n) return n;
    if (holds(1, TRUE_SUN) && !stands_any(1, TRUE_SUN) && spell_zone(1) >= 0 && possible(1, SEARCH, SUN_CARD)) return TRUE_SUN;
    if (holds(1, CHANT) && !holds(1, RA) && (possible(1, SEARCH, SUN) || possible(1, TO_HAND, SUN))) return CHANT;
    for (u32 z = 0; z < 5; z++) n += god_takes(0, z) != 0;
    if (holds(1, CROSSING) && can_cross(1) && (n > 1 || (n && strongest(0) >= 1900 && strongest(0) > strongest(1))) && (holds(1, RA) ? ra_affordable() : 1)) return CROSSING;
    return 0;
}
static u32 marik_plan(void) {                                       // -> what to do in `computer`
    u32 z = reactor_zone(1), i = holds(1, REACTOR), god = from_hand(1, gods_in_hand), n = bakura_plan();
    if (n) return n;
    if (z < 5 && reactor_ready(1, z) && (SIDE(1, 8, u8) & 0x10 || god)) return 75;
    if (i && god && z > 4 && !(SIDE(1, 8, u8) & 0x10) && !ml->only[1] && (u16)may_summon(1) && free_zones(1) >= 3 && god_tributes(1) < 3) return 76;
    return 0;
}
static void marik_plays(u32 what) {
    u32 z = reactor_zone(1), i = holds(1, REACTOR); int to = free_zone(1);
    if (what == 75 && z < 5) queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0);
    if (what == 76 && i && to >= 0) { summon_from_hand(1, i - 1, to, 0, 1); SIDE(1, 8, u8) = SIDE(1, 8, u8) | 0x30; }
}

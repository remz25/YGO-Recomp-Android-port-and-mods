// Koyo's Elemental HEROes (../vagabonds.toml). Part of converge.c, behind nameless.c. Polymerization takes their materials from the field and the hand, a Convergence Summon from the
// field alone, Miracle Fusion from the field and the Graveyard. Where they differ from the real cards: ../../research/worldwide-edition.md.
enum { HERO_CARD = 0xA2, SMALL_HERO, POLY_CARD, USED_MATERIAL };     // more for `wanted`
enum { TORRENTIAL_ID = 0x475 };
F(to_grave_from_field, 0x21938, void, u32, u32);                    // as a Fusion Material
static u32 is_hero_fusion(u32 word) { return number_of(word) - H_FLAME < 10; }
static u32 is_hero(u32 word) { return number_of(word) - H_AVIAN <= H_SHADE - H_AVIAN || is_hero_fusion(word); }
static u32 is_poly(u32 word) { return number_of(word) - 1007 < 2; }
static const u16 RECIPE[10][4] = {{H_AVIAN, H_BURST}, {H_SPARK, H_CLAY}, {H_BURST, H_BUBBLE}, {H_CLAY, H_BURST}, {H_WILD, H_AVIAN}, {H_WILD, H_BLADE},
                                  {H_AVIAN, H_SPARK, H_BUBBLE}, {H_AVIAN, H_BURST, H_CLAY, H_BUBBLE}, {H_FLAME, H_SPARK}, {H_WILD, H_SHADE}};
static u32 heroes_on(u32 p, u32 but) { u32 n = 0; for (u32 z = 0; z < 5; z++) n += z != but && face_up(p, z) && is_hero(word_at(p, z)); return n; }

// ---- Fusion ----
#define AT_FIELD 0x4000
#define AT_GRAVE 0x6000
#define AT_HAND 0x8000
// The places of what this Fusion Monster needs, in rising order; 0: something is missing. from: 1 the field, 2 the hand, 4 the Graveyard, which is asked first.
static u32 hero_materials(u32 p, u32 card, u32 from, u16 *to) {
    const u16 *r = RECIPE[number_of(card) - H_FLAME];
    u32 n = 0, on_field = 0;
    for (; n < 4 && r[n]; n++) {
        u32 at = 0;
        #define NEW_PLACE(x) ({ u32 t = 0; for (u32 k = 0; k < n; k++) t |= to[k] == (x); !t; })
        if (from & 4) for (u32 i = 0; i < SIDE(p, N_GRAVE, u8) && !at; i++) if (number_of(PILE(p, GRAVE)[i]) == r[n] && NEW_PLACE(AT_GRAVE | i)) at = AT_GRAVE | i;
        if (from & 1) for (u32 z = 0; z < 5 && !at; z++) if ((from != 1 || face_up(p, z)) && word_at(p, z) & 0xFFF && number_of(word_at(p, z)) == r[n]) at = AT_FIELD | z, on_field = 1;
        if (from & 2) for (u32 i = 0; i < SIDE(p, N_HAND, u8) && !at; i++) if (number_of(PILE(p, IN_HAND)[i]) == r[n]) at = AT_HAND | i;
        if (!at) return 0;
        to[n] = at;
    }
    if (!on_field && free_zones(p) <= 0) return 0;
    for (u32 i = 1; i < n; i++) for (u32 k = i; k && to[k] < to[k - 1]; k--) { u32 t = to[k]; to[k] = to[k - 1]; to[k - 1] = t; }
    return n;
}
static void remember(u32 p, u32 word) { if (hr->useds[p] < 10) { hr->used[p][hr->useds[p]] = number_of(word); hr->useds[p] = hr->useds[p] + 1; } }          // for Fusion Recovery
static u32 at_place(u32 p, u32 at) { return at & AT_HAND ? PILE(p, IN_HAND)[at & 255] : word_at(p, at & 255); }
// Polymerization is carried out: the game takes up to three, the last first. Electrum's fourth goes ahead of them.
static u32 hero_begins(u32 p, u32 card, u16 *to) {
    u16 at[4];
    u32 n = hero_materials(p, card, 3, at);
    if (!n) return 0;
    for (u32 i = 0; i < n; i++) remember(p, at_place(p, at[i]));
    if (n == 4) { if (at[3] & AT_HAND) order(p << 15 | 0xCC, at[3] & 255, 0, 0); else to_grave_from_field(p, at[3] & 255); n = 3; }
    for (u32 i = 0; i < n; i++) to[i] = at[i];
    MATERIALS = (MATERIALS & ~3) | n;
    return 1;
}
// Convergence Summon: exactly these, face-up on the own field.
static u32 hero_pays(u32 p, u32 card, u32 z) { const u16 *r = RECIPE[number_of(card) - H_FLAME]; if (!kind_now(p, z)) return 0; for (u32 i = 0; i < 4; i++) if (r[i] && r[i] == number_of(word_at(p, z))) return 1; return 0; }
static u32 hero_matches(u32 p, u32 card, u32 chosen) {
    const u16 *r = RECIPE[number_of(card) - H_FLAME];
    u32 need = 0, n = 0, got = 0;
    for (; need < 4 && r[need]; need++) ;
    for (u32 z = 0; z < 5; z++) if (chosen >> z & 1) {
        n++;
        if (kind_now(p, z)) for (u32 i = 0; i < need; i++) if (r[i] == number_of(word_at(p, z))) got |= 1 << i;
    }
    return n == need && got == (1u << need) - 1;
}
static const char *hero_text(u32 card) {
    static const char t[10][66] = {"Tribute your Avian and Burstinatrix. (B: stop)", "Tribute your Sparkman and Clayman. (B: stop)", "Tribute your Burstinatrix and Bubbleman. (B: stop)",
        "Tribute your Clayman and Burstinatrix. (B: stop)", "Tribute your Wildheart and Avian. (B: stop)", "Tribute your Wildheart and Bladedge. (B: stop)", "Tribute your Avian, Sparkman and Bubbleman. (B: stop)",
        "Tribute your Avian, Burstinatrix, Clayman, Bubbleman. (B: stop)", "Tribute your Flame Wingman and Sparkman. (B: stop)", "Tribute your Wildheart and Necroshade. (B: stop)"};
    return t[number_of(card) - H_FLAME];
}

// ---- Miracle Fusion ----
static u32 miracles(u32 p) {                                        // -> how many can come, in the list; the computer's best is the first
    u32 n = 0; u16 at[4];
    if (guards_graves(!p) || !(u16)may_summon(p)) return LIST_COUNT = 0;
    for (u32 i = 0; i < SIDE(p, N_FUSION, u8); i++) {
        u32 c = PILE(p, FUSION)[i], k;
        if (!is_hero_fusion(c) || !hero_materials(p, c, 5, at)) continue;
        k = n++;
        if (p) for (; k && original_atk(LIST[k - 1]) < original_atk(c); k--) LIST[k] = LIST[k - 1];
        LIST[k] = c; LIST_KIND[n - 1] = 8;
    }
    return LIST_COUNT = n;
}
static u32 miracle(Entry *e, u32 me) {
    u32 c = e->target[0] | e->target[1] << 16; u16 at[4]; u32 n;
    switch (STEP) {
    case 0x80:
        list_top();
        if (!miracles(me)) return 0;
        if (me) goto take;
        message("Select an \"Elemental HERO\" to Fusion Summon.");
        return 0x7F;
    case 0x7F: open_list(0, -1, 0, 0); miracles(0); return 0x7E;
    case 0x7E:
    take:
        c = chosen_card();
        if (!(n = hero_materials(me, c, 5, at))) return 0;
        for (u32 i = n; i--;) if (at[i] & 0x2000) send(me, 0xD4, PILE(me, GRAVE)[at[i] & 255]); else banish(me, at[i] & 255, 0);
        e->target[0] = c; e->target[1] = c >> 16;
        return 0x7D;
    case 0x7D: send(me, 0xDC, c); return 0x7C;
    case 0x7C: if (!me) count(C_FUSIONS); special_summon(me, &c, 1, 1);
    }
    return 0;
}

// ---- what is asked in more than one place ----
static u32 hero_wanted(u32 me, u32 what, u32 card) {
    u32 n = number_of(card);
    if (what == HERO_CARD) return n - H_AVIAN <= H_SHADE - H_AVIAN;
    if (what == SMALL_HERO) return n - H_AVIAN <= H_SHADE - H_AVIAN && level_of(card) <= 4;
    if (what == POLY_CARD) return is_poly(card);
    if ((STATS[n] >> 20 & 31) > REPTILE || (STATS[n] >> 18 & 3) == 2) return 0;
    for (u32 i = 0; i < hr->useds[me]; i++) if (hr->used[me][i] == n) return 1;
    return 0;
}
static u32 grave_has(u32 p, u32 what) { for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) if (hero_wanted(p, what, PILE(p, GRAVE)[i])) return 1; return 0; }
static u32 backs_but(u32 p, u32 z) { u32 n = backs(0) + backs(1); return n - (z >= 5 && z < 11 && word_at(p, z) & 0xFFF ? 1 : 0); }       // Spells and Traps, without this one
static int hero_worth(u32 word) {                                   // the computer searches: what a Fusion lacks, then Stratos, then the strongest it can Summon
    u32 n = number_of(word), poly = holds(1, 1007) || holds(1, 1008); int best = 0;
    for (u32 i = 0; i < SIDE(1, N_FUSION, u8); i++) {
        u32 c = PILE(1, FUSION)[i], lacks = 0, it = 0;
        if (!is_hero_fusion(c)) continue;
        const u16 *r = RECIPE[number_of(c) - H_FLAME];
        for (u32 k = 0; k < 4 && r[k]; k++) {
            u32 there = holds(1, r[k]) != 0;
            for (u32 z = 0; z < 5; z++) there |= stands(1, z, r[k]);
            lacks += !there; it |= !there && r[k] == n;
        }
        if (it && lacks == 1 && (int)original_atk(c) > best) best = original_atk(c);
    }
    if (best && poly) return 2000 + best;
    if (n == H_STRATOS && !holds(1, H_STRATOS)) return 1900;
    if (best) return 1000 + best / 10;
    return holds(1, n) ? 1 : level_of(word) > 4 ? 2 : (int)original_atk(word) / 10;
}
static u32 choose_hero(Entry *e, u32 me, u32 how, u32 what, const char *text) {
    ma->choosing = 4;
    u32 r = choose(e, me, how, what, 1, text, 0);
    ma->choosing = 0;
    return r;
}
#define AGAIN_ 0x5E                                                 // a step of ours: the next part begins, as `choose` and `point` begin
static u32 take_poly(u32 me) {                                      // out of the Graveyard
    if (!gather(me, TO_HAND, POLY_CARD)) return 0;
    u32 c = LIST[0];
    show_grave_card(me, card_id(number_of(c))); grave_to_hand(me, c & 0xFFF);
    return 1;
}
static u32 break_backs(Entry *e, u32 me, u32 most) {                // up to so many Spell and Trap Cards
    if (STEP == 0x80) e->target[3] = most;
    if (STEP == AGAIN_) STEP = 0x80;
    if (!me && STEP == 0x7F && KEYS_NEW & B) return sound(2), 0;
    u32 r = point(e, me, me ? SPELLS_TRAPS : SPELLS_TRAPS << 16 | SPELLS_TRAPS, 1, destroy_target, "Select a Spell or Trap Card to destroy. (B: no more)", 0);
    if (r != 0x60) return r;
    e->target[3] = e->target[3] - 1;
    return e->target[3] ? AGAIN_ : 0;
}
// One card of either field. ok: which; the computer takes the best by `ok`.
static u32 aim(Entry *e, u32 me, u32 places, u32 (*ok)(u32, u32, u32), const char *text) {      // -> 0 none, 1 chosen (target[0], [1]), else the next step
    u32 best = 0, at = 0, step = STEP;
    if (step == 0x80) {
        for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 11; z++) { u32 v = word_at(p, z) & 0xFFF ? ok(me, p, z) : 0; if (v > best) best = v, at = p | z << 8; }
        if (!best) return 0;
        if (!me) return message(text), 0x7F;
    } else {
        if (!move_cursor(places)) return step;
        u32 p = CURSOR[0], z = CURSOR[1] + CURSOR[2];
        if (z > 10 || !(word_at(p, z) & 0xFFF) || !ok(me, p, z)) return sound(3), step;
        at = p | z << 8;
    }
    e->target[0] = at; e->target[1] = word_at(at & 1, at >> 8) & 0xFFF; e->count = (e->count & ~7) | 1;
    return 1;
}
static u32 discards(u32 me) {                                       // the cost: one card of the hand
    if (!SIDE(me, N_HAND, u8)) return 0;
    if (!me) { discard(0, 1, 0, 0); return 1; }
    u32 at = 0; int low = 9999;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) {
        u32 c = PILE(1, IN_HAND)[i], n = number_of(c); int v = n == H_SHADE ? 0 : (STATS[n] >> 20 & 31) > REPTILE ? 2500 : (int)original_atk(c);
        if (v < low) low = v, at = i;
    }
    throw_away(1, at, 0, 1);
    return 1;
}

// ---- once per turn, in the menu of the field ----
static u32 thunder_hits(u32 me, u32 p, u32 z) {                     // weaker by its original ATK
    Monster m;
    if (z > 4 || !face_up(p, z) || no_target(p, z) || message_at(p, z) || is_god(word_at(p, z)) || (me && p)) return 0;
    monster_with_bonus(me, hr->acting, &m);
    if ((int)original_atk(word_at(p, z)) >= m.atk) return 0;
    monster_with_bonus(p, z, &m);
    return 1 + (m.atk > 0 ? m.atk : 0);
}
static u32 own_other(u32 me, u32 p, u32 z) { return p == me && z != hr->acting ? z > 4 ? 2 : 1 : 0; }
static u32 own_monster(u32 me, u32 p, u32 z) { return p == me && z < 5 && !message_at(p, z) ? 1 + (word_at(p, z) & 0xFFF) : 0; }
static u32 hero_acts(u32 n, u32 p, u32 z) {
    if (z > 4 || !main_phase(p) || !stands(p, z, n)) return 0;
    hr->acting = z;
    switch (n) {
    case H_THUNDER: if (hr->once[p][z] == TURN + 1 || !SIDE(p, N_HAND, u8)) return 0; for (u32 i = 0; i < 10; i++) if (word_at(i / 5, i % 5) & 0xFFF && thunder_hits(p, i / 5, i % 5)) return 1; return 0;
    case H_WILD_WING: return SIDE(p, N_HAND, u8) && backs(0) + backs(1);
    case H_RAMPART: return hr->once[p][z] != TURN + 1 && ZONE(p, z)[6] & 1;
    case H_TEMPEST: if (hr->once[p][z] == TURN + 1) return 0; for (u32 i = 0; i < 11; i++) if (i != z && word_at(p, i) & 0xFFF) return 1;
    }
    return 0;
}
static u32 acts_now(u32 n) { return n == H_THUNDER || n == H_WILD_WING || n == H_RAMPART || n == H_TEMPEST; }

// ---- out of the hand ----
static u32 shades(u32 p) { u32 n = 0; for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += number_of(PILE(p, GRAVE)[i]) == H_SHADE; return n; }
static u32 shade_ready(u32 p, u32 word) {                           // Necroshade pays for this one
    return is_hero(word) && level_of(word) > 4 && shades(p) > hr->shaded[p] && main_phase(p) && !(SIDE(p, 8, u8) & 0x10) && (u16)may_summon(p) && !ml->locked[p] && free_zones(p) > 0;
}
static u32 shade_summons(u32 p, u32 word) {
    u32 i = hand_place(p, number_of(word));
    if (!i || !shade_ready(p, word)) return 0;
    hr->shaded[p] = hr->shaded[p] + 1;
    summon_from_hand(p, i - 1, free_zone(p), 0, 1);
    SIDE(p, 8, u8) = SIDE(p, 8, u8) | 0x30;
    return 1;
}
static u32 bubble_ready(u32 p) { return main_phase(p) && SIDE(p, N_HAND, u8) == 1 && hand_place(p, H_BUBBLE) && (u16)may_summon(p) && free_zones(p) > 0; }
static u32 bubble_action(void) {                                    // Special Summon in the menu. -> 0: done
    u32 c;
    switch (MENU_STEP >> 2 & 0xFF) {
    case 0: if (!bubble_ready(0) || !(c = leaves_hand(0, H_BUBBLE))) return 0; cv->entry = c; cv->paid = 1; break;
    case 1: c = cv->entry; special_summon(0, &c, 1, 1); break;
    default: return 0;
    }
    MENU_STEP = MENU_STEP + 4;
    return 1;
}
static u32 edge_left(u32 p) { u32 cut = hr->cut_turn == TURN + 1 ? hr->cut : 0; for (u32 z = 0; z < 5; z++) if (word_at(!p, z) & 0xFFF && !(cut >> z & 1)) return 1; return !cut; }
static u32 hero_actions(u32 r) {                                    // the menu of what is under the cursor; the player's
    if (CURSOR[1] == HAND_ROW) {
        u32 c = card_here();
        if (number_of(c) == H_BUBBLE && bubble_ready(0)) r |= 0x801;
        if (!(r & 0x20) && shade_ready(0, c)) r |= 0x21;
    }
    if (phase_now() == 3 && !CURSOR[1] && stands(0, CURSOR[2], H_WILDEDGE) && !edge_left(0)) r &= ~ATTACK;
    return r;
}

// ---- around a battle ----
static void hero_order(u32 what, u32 a) {                           // every command of the duel
    u32 p = what >> 15 & 1;
    switch (what & 0x7FFF) {
    case 0xD4: if (hr->outs < OUTS) { hr->out[hr->outs] = a & 0x1FFF; hr->outs = hr->outs + 1; } break;                   // removed from play, out of a Graveyard
    case 0x7A: case 0x7B: if (a < 11 && word_at(p, a) & 0xFFF && hr->outs < OUTS) { hr->out[hr->outs] = word_at(p, a) & 0x1FFF; hr->outs = hr->outs + 1; } break;        // or of the field
    }
}
static u32 rises_by(u32 p, u32 z, u32 d) {                          // during its attack: Skyscraper, and Electrum's own
    Monster m, k; u32 r = 0;
    if (z > 4 || d > 4 || !face_up(p, z) || !(word_at(!p, d) & 0xFFF)) return 0;
    if (field_on(SKYSCRAPER) && is_hero(word_at(p, z))) {
        monster_with_bonus(p, z, &m);
        if (face_up(!p, d)) monster_with_bonus(!p, d, &k); else k.atk = original_atk(word_at(!p, d));
        if (m.atk < k.atk) r = 1000;
    }
    if (stands(p, z, H_ELECTRUM) && attribute_of(word_at(!p, d)) != A_DARK && attribute_of(word_at(!p, d)) != 7) r += 300;
    return r;
}
static void hero_battle(void) {                                     // the result is worked out
    u32 on = my_turn(1), at = battle_zone(on);
    hr->fell[0] = hr->fell[1] = 0;
    if (at < 5 && stands(on, at, H_WILDEDGE)) {                     // one after the other: hero_idle lets him go on
        if (hr->cut_turn != TURN + 1) hr->cut_turn = TURN + 1, hr->cut = 0;
        hr->cut |= BATTLE[0] & 2 ? 0x80 : 1 << battle_zone(!on);
        hr->edge = 1 + at;
    }
    for (u32 p = 0; p < 2; p++) {
        volatile u8 *f = BATTLE + 8 + 12 * p; u32 z = battle_zone(p), there = 0;
        if (hr->safe[p] == TURN + 1) F_HURT(p) = 0;                 // Winged Kuriboh
        if (!(f[0] & 8) || z > 4 || !(hr->storm[p] >> z & 1)) continue;
        for (u32 i = 0; i < 5; i++) there |= stands(p, i, H_TEMPEST);
        if (there) f[0] &= ~8;
    }
}
static void hero_wins(u32 me, u32 card, u32 z) {                    // from won_battle: a monster of the other side fell
    u32 n = number_of(card);
    if (n != H_FLAME && n != H_STEAM && n != H_SHINING) return;
    if (BATTLE[0x20 + 0x94 * me + 0x91] & 8) return;
    hr->prize = original_atk(F_CARD(!me));
    if (hr->prize) queue_trigger(card | z << 16 | (BATTLE[8 + 12 * me] & 8 ? 3 : 2) << 21 | 0x17 << 25 | me << 31, 0);
}
static void hero_falls(u32 word, u32 in_battle) {                   // destroyed, on its way to the Graveyard
    u32 p = word >> 12 & 1, n = number_of(word);
    if (in_battle) hr->fell[p] = TURN + 1;
    if (n == WINGED) hr->safe[p] = TURN + 1;
    if (n == WROUGHT && in_battle) hr->howls = 1 + p;
}
static u32 hero_bonus(u32 p, u32 z) {
    u32 n = 0;
    if (stands(p, z, H_SHINING)) for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += is_hero(PILE(p, GRAVE)[i]);
    return 300 * n + (hr->rising == 1 + p + 2 * z ? hr->rise : 0);
}
// Wildheart is not there for the opponent's Traps, nor for Torrential Tribute.
static u32 wild_hides(Entry *e, u32 *kept) {
    u32 which = 0, me = e->who & 1;
    if ((STATS[number_of(e->card)] >> 20 & 31) != TRAP) return 0;
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) if ((p != me || card_id(number_of(e->card)) == TORRENTIAL_ID) && stands(p, z, H_WILD)) {
        kept[5 * p + z] = word_at(p, z); which |= 1 << (5 * p + z);
        *(volatile u32 *)ZONE(p, z) = kept[5 * p + z] & ~0xFFF;
    }
    return which;
}

// ---- arrivals, and when nothing is being carried out ----
static void hero_arrival(u32 p, u32 z, u32 word, u32 how) {
    u32 n = number_of(word), comes = how == 7 && (n == H_ELECTRUM || n == H_SHAMAN);
    hr->once[p][z] = n == H_WOODSMAN ? TURN + 1 : 0; hr->storm[p] = hr->storm[p] & ~(1 << z);
    comes |= (how == 5 || how == 7) && n == H_STRATOS;
    comes |= how >= 5 && how <= 7 && n == H_BUBBLE;
    if (comes) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word;
    if (is_hero(word)) rethink(p);
}
static u32 signal_zone(u32 p) {                                     // the computer's Hero Signal, Set before this turn
    for (u32 z = 5; z < 10; z++) if (number_of(word_at(p, z)) == SIGNAL && !face_up(p, z) && ZONE(p, z)[0x91] & 4 && !jinzo()) return z;
    return 0;
}
static u32 can_signal(u32 p) { return (u16)may_summon(p) && free_zones(p) > 0 && gather_called(p, 7); }
static u32 hero_idle(void) {
    u32 p, z;
    for (p = 0; p < 2; p++) if (shades(p) < hr->shaded[p]) hr->shaded[p] = shades(p);
    if (damage_step()) return 0;
    if (hr->howls) {
        p = hr->howls - 1; hr->howls = 0;
        for (u32 i = SIDE(p, N_GRAVE, u8); i--;) if (number_of(PILE(p, GRAVE)[i]) == WROUGHT) {
            if (!grave_has(p, HERO_CARD) || !grave_has(p, POLY_CARD)) break;
            queue_trigger((PILE(p, GRAVE)[i] & 0xFFF) | 3 << 21 | 0x22 << 25 | p << 31, 0);
            return 1;
        }
    }
    if (hr->fell[1] == TURN + 1) {
        hr->fell[1] = 0;
        if ((z = signal_zone(1)) && can_signal(1)) { order(0x8007, 0, 0, 0); turn_up(1, z, 0); queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0); return 1; }
    }
    if (hr->edge && phase_now() == 3) {                             // Wildedge: on to the next
        p = my_turn(1); z = hr->edge - 1; hr->edge = 0;
        if (stands(p, z, H_WILDEDGE) && edge_left(p)) ATTACKED(p) = ATTACKED(p) & ~(1 << z);
    }
    if (phase_now() == 1 || phase_now() == 2) for (p = my_turn(1), z = 0; z < 5; z++) if (stands(p, z, H_WOODSMAN) && hr->once[p][z] != TURN + 1 && (possible(p, SEARCH, POLY_CARD) || possible(p, TO_HAND, POLY_CARD))) {
        hr->once[p][z] = TURN + 1;
        queue_trigger((word_at(p, z) & 0xFFF) | z << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0);
        return 1;
    }
    return 0;
}

// ---- the effects ----
static u32 stratos(Entry *e, u32 me, u32 z) {                       // target[2]: 1 destroys, 2 searches
    if (STEP == 0x80) {
        u32 most = heroes_on(me, z), breaks = most && (me ? backs(0) : backs(0) + backs(1)), finds = possible(me, SEARCH, HERO_CARD);
        if (!breaks && !finds) return 0;
        if (!me && breaks && finds) return ask("Destroy Spell or Trap Cards? (No: add a HERO from your Deck to your hand)"), 0x71;
        e->target[2] = breaks && (!finds || backs(0) > 1) ? 1 : 2;
    }
    if (STEP == 0x71) e->target[2] = ANSWER ? 1 : 2, STEP = 0x80;
    if (e->target[2] == 1) return break_backs(e, me, heroes_on(me, z));
    return choose_hero(e, me, SEARCH, HERO_CARD, "Select an \"Elemental HERO\" to add to your hand.");
}
static void all_return(void) {                                      // Electrum
    for (u32 i = 0; i < hr->outs; i++) {
        u32 c = hr->out[i], p = c >> 12 & 1, fusion = (STATS[number_of(c)] >> 18 & 3) == 2 && (STATS[number_of(c)] >> 20 & 31) <= REPTILE, k = fusion ? N_FUSION : N_DECK, n = SIDE(p, k, u8);
        if ((c & 0x7FF) == SLIME_TOKEN || n >= (fusion ? 20 : 79)) continue;
        PILE(p, fusion ? FUSION : DECK)[n] = c; SIDE(p, k, u8) = n + 1;
    }
    hr->outs = 0;
    send(0, 0x60, 0); send(1, 0x60, 0);
}
static u32 weakest_dead(u32 of) {                                   // -> how many of this Graveyard may come back, in the list; for the computer the weakest first
    u32 n = 0;
    for (u32 i = 0; i < SIDE(of, N_GRAVE, u8); i++) {
        u32 c = PILE(of, GRAVE)[i];
        if ((STATS[number_of(c)] >> 20 & 31) > REPTILE || !(u16)may_revive(of, i) || (u16)not_special(c)) continue;
        LIST_KIND[n] = 4; LIST[n++] = c;
        if (!of && original_atk(c) < original_atk(LIST[0])) LIST[n - 1] = LIST[0], LIST[0] = c;
    }
    return LIST_COUNT = n;
}
static u32 shaman(Entry *e, u32 me) {
    u32 other = !me, c;
    switch (STEP) {
    case 0x60:
        list_top();
        if (!(u16)may_summon(other) || free_zones(other) <= 0 || !weakest_dead(other)) return 0;
        if (me) goto take;
        message("Select a monster to Special Summon to your opponent's field.");
        return 0x5F;
    case 0x5F: open_list(0, -1, 0, 0); weakest_dead(other); return 0x5D;
    case 0x5D:
    take:
        c = chosen_card();
        send(other, 0xD3, c); special_summon(other, &c, 1, 0x30);
        return 0;
    }
    return point(e, me, theirs(me, MONSTERS), 1, destroy_target, "Select a monster to destroy.", 0);
}
static u32 hero_effect(Entry *e, u32 me, u32 z, u32 n) {
    u32 kind = e->who >> 10, r;
    switch (n) {
    case H_BUBBLE: if (stands(me, z, n) && !SIDE(me, N_HAND, u8) && monsters_of(me) == 1 && !backs(me)) draw_cards(me, 2); return 0;
    case H_WOODSMAN: return fetch(me, POLY_CARD, "Take \"Polymerization\" from your Graveyard? (No: from your Deck)");
    case H_STRATOS: return stratos(e, me, z);
    case WROUGHT:
        if (STEP == 0x80) return take_poly(me) ? AGAIN_ : 0;
        if (STEP == AGAIN_) STEP = 0x80;
        return choose_hero(e, me, TO_HAND, HERO_CARD, "Select an \"Elemental HERO\" to add to your hand.");
    case RECOVERY:
        if (STEP == 0x80) return take_poly(me) ? AGAIN_ : 0;
        if (STEP == AGAIN_) STEP = 0x80;
        return choose_hero(e, me, TO_HAND, USED_MATERIAL, "Select a Fusion Material to add to your hand.");
    case EMERGENCY: return choose_hero(e, me, SEARCH, HERO_CARD, "Select an \"Elemental HERO\" to add to your hand.");
    case REINFORCE: return choose_hero(e, me, SEARCH, WARRIOR, "Select a Warrior to add to your hand.");
    case MIRACLE: return miracle(e, me);
    case SKYSCRAPER: return GAME_FIELD(e, 0);
    case JUSTICE: return STEP == 0x80 && !heroes_on(me, 5) ? 0 : break_backs(e, me, heroes_on(me, 5));
    case SIGNAL: if (STEP == 0x80) hr->fell[me] = 0; return call_forth(e, me, 7);
    case H_FLAME: case H_SHINING: if (kind == 0x17) damage(!me, hr->prize); return 0;
    case H_STEAM: if (kind == 0x17) gain(me, hr->prize); return 0;
    case H_ELECTRUM: all_return(); return 0;
    case H_SHAMAN: return shaman(e, me);
    case H_RAMPART: {
        Monster m;
        if (!stands(me, z, n)) return 0;
        hr->once[me][z] = TURN + 1; monster_with_bonus(me, z, &m); damage(!me, m.atk / 2);
        return 0;
    }
    case H_THUNDER: case H_WILD_WING:
        if (STEP == 0x80) { if (!hero_acts(n, me, z) || !discards(me)) return 0; hr->once[me][z] = TURN + 1; return AGAIN_; }
        if (STEP == AGAIN_) STEP = 0x80;
        hr->acting = z;
        if (STEP == 0x60) return 0;
        if (n == H_WILD_WING) return point(e, me, me ? SPELLS_TRAPS : SPELLS_TRAPS << 16 | SPELLS_TRAPS, 1, destroy_target, "Select a Spell or Trap Card to destroy.", 0);
        r = aim(e, me, FACE_UP_MONSTERS << 16 | FACE_UP_MONSTERS, thunder_hits, "Select a face-up monster to destroy.");
        if (r == 1) destroy_target(e, 0);
        return r == 1 ? 0 : r;
    case H_TEMPEST:
        if (STEP == 0x80) { if (!hero_acts(n, me, z)) return 0; hr->once[me][z] = TURN + 1; }
        hr->acting = z;
        if (STEP == AGAIN_ || STEP == 0x5D) {
            STEP = STEP == AGAIN_ ? 0x80 : 0x7F;
            r = aim(e, me, MONSTERS, own_monster, "Select a monster to protect in battle.");
            if (r == 1) hr->storm[me] |= 1 << (e->target[0] >> 8);
            return r < 2 ? 0 : 0x5D;
        }
        r = aim(e, me, MONSTERS | SPELLS_TRAPS, own_other, "Select a card to send to the Graveyard.");
        if (r == 1) { if (e->target[0] >> 8 < 5) to_grave_from_field(me, e->target[0] >> 8); else order(me << 15 | 0x79, e->target[0] >> 8, 0, 0); }
        return r == 1 ? AGAIN_ : r;
    }
    return 0;
}
static u32 hero_condition(Entry *e) {
    u32 me = e->who & 1, z = e->who >> 4 & 63;
    switch (number_of(e->card)) {
    case EMERGENCY: return possible(me, SEARCH, HERO_CARD) != 0;
    case REINFORCE: return possible(me, SEARCH, WARRIOR) != 0;
    case RECOVERY: return grave_has(me, POLY_CARD) && grave_has(me, USED_MATERIAL);
    case MIRACLE: return miracles(me) != 0;
    case JUSTICE: return heroes_on(me, 5) && backs_but(me, z);
    case SIGNAL: return hr->fell[me] == TURN + 1 && e->who >> 10 == 0x13 && can_signal(me);
    }
    return !acts_now(number_of(e->card)) || hero_acts(number_of(e->card), me, z);
}

// ---- the computer ----
static u32 hero_converges(void) {                                   // the best Fusion that stands ready on its field, if it is stronger than each it is made of
    int best = 0;
    if (!allowed(1)) return 0;
    for (u32 i = 0; i < SIDE(1, N_FUSION, u8); i++) {
        u32 c = PILE(1, FUSION)[i], mask = 0, n; u16 at[4]; int high = 0, atk = original_atk(c);
        if (!is_hero_fusion(c) || !(n = hero_materials(1, c, 1, at))) continue;
        for (u32 k = 0; k < n; k++) { u32 z = at[k] & 255; mask |= 1 << z; if ((int)original_atk(word_at(1, z)) > high) high = original_atk(word_at(1, z)); }
        if (atk > high && atk - 200 * (int)n > best) best = atk - 200 * n, cv->entry = c, cv->card = number_of(c), cv->chosen = mask;
    }
    return best > 0;
}
static u32 hero_actor(void) {                                       // the zone of a HERO with something to do, 5: none
    for (u32 z = 0; z < 5; z++) {
        u32 n = number_of(word_at(1, z)), use = 0;
        if (n == H_RAMPART) use = 1;
        if (n == H_WILD_WING) use = backs(0) && SIDE(1, N_HAND, u8) > 1;
        if (n == H_THUNDER) use = strongest(0) >= 1500 && SIDE(1, N_HAND, u8) > 1;
        if (use && acts_now(n) && hero_acts(n, 1, z)) return z;
    }
    return 5;
}
static u32 shade_card(void) { for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) if (shade_ready(1, PILE(1, IN_HAND)[i])) return PILE(1, IN_HAND)[i]; return 0; }
static u32 hero_plan(void) {                                        // -> what to do in `computer`
    if (hero_actor() < 5) return 94;
    if (hero_converges()) return 91;
    if (shade_card()) return 93;
    return bubble_ready(1) ? 95 : 0;
}
static u32 hero_plays(u32 what) {                                   // -> what is next
    u32 c, z;
    switch (what) {
    case 91:
        for (z = 0; z < 5; z++) if (cv->chosen >> z & 1) { cv->chosen &= ~(1 << z); tribute(1, z); return 91; }
        send(1, 0xDC, cv->entry);
        return 92;
    case 92: c = cv->entry; cv->used |= 2; cv->coming = 2; special_summon(1, &c, 1, 1); break;
    case 93: shade_summons(1, shade_card()); break;
    case 94: if ((z = hero_actor()) < 5) queue_trigger((word_at(1, z) & 0xFFF) | z << 16 | 2 << 21 | 1u << 31, 0); break;
    case 95: cv->entry = leaves_hand(1, H_BUBBLE); return 96;
    case 96: c = cv->entry; if (c) special_summon(1, &c, 1, 1);
    }
    cv->phase = 0xFF;
    return 0;
}
static u32 hero_fuses(void) {                                       // by Polymerization: something stronger than all it is made of
    if (!holds(1, 1007) && !holds(1, 1008)) return 0;
    for (u32 i = 0; i < SIDE(1, N_FUSION, u8); i++) {
        u32 c = PILE(1, FUSION)[i], high = 0; u16 at[4];
        if (!is_hero_fusion(c)) continue;
        for (u32 n = hero_materials(1, c, 3, at); n--;) { u32 k = original_atk(at_place(1, at[n])); if (k > high) high = k; }
        if (high && original_atk(c) > high) return 1;
    }
    return 0;
}
static u32 hero_spell(void) {                                       // what it plays before all else. -> its number
    u32 on = heroes_on(1, 5), small = 0;
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) small += hero_wanted(1, SMALL_HERO, PILE(1, IN_HAND)[i]);
    if (holds(1, JUSTICE) && on && backs(0)) return JUSTICE;
    if (holds(1, EMERGENCY) && possible(1, SEARCH, HERO_CARD)) return EMERGENCY;
    if (holds(1, REINFORCE) && possible(1, SEARCH, WARRIOR)) return REINFORCE;
    if (holds(1, RECOVERY) && grave_has(1, POLY_CARD) && grave_has(1, USED_MATERIAL)) return RECOVERY;
    if (holds(1, MIRACLE) && miracles(1) && (int)original_atk(LIST[0]) >= 2000) return MIRACLE;
    if (hero_fuses()) return holds(1, 1007) ? 1007 : 1008;
    if (holds(1, SKYSCRAPER) && !field_on(SKYSCRAPER) && (on || small)) return SKYSCRAPER;
    return 0;
}
static u32 hero_target(u32 r, u32 z, u16 *to) {                     // Skyscraper counts; and Wildedge goes on to one he has not fought in this turn
    Monster m, k; u32 best = 5, edge = stands(1, z, H_WILDEDGE) && hr->cut_turn == TURN + 1 && hr->cut && my_turn(1), high = field_on(SKYSCRAPER) && is_hero(word_at(1, z)); int worth = -1;
    if (!my_turn(1) || (!edge && !high)) return r;
    if (edge && !edge_left(1)) return 0;
    if ((u16)r && (to[0] & 2 ? !edge : !(edge && hr->cut >> (to[0] >> 7 & 7) & 1))) return r;
    monster_with_bonus(1, z, &m);
    for (u32 i = 0; i < 5; i++) if (word_at(0, i) & 0xFFF && !(edge && hr->cut >> i & 1) && !message_at(0, i) && !behind_captain(0, i)) {
        int v = 1400, own = m.atk;                                  // face-down: nobody knows
        if (face_up(0, i)) { monster_with_bonus(0, i, &k), v = ZONE(0, i)[6] & 1 ? k.def : k.atk; own += rises_by(1, z, i); }
        if (v < own && v > worth) worth = v, best = i;
    }
    if (best > 4) return edge ? 0 : r;
    to[0] = (to[0] & ~(7 << 7 | 2)) | best << 7;
    return 1;
}

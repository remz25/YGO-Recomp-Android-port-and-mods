// The themed cards: Cyber Dragon and his Fusions, Power Bond, Ancient Gear Golem, the six Monarchs. Part of converge.c. Where their effects differ from the real cards: ../../research/worldwide-edition.md.
F(game_materials, 0x47158, u32, u32, u32, u16 *);                   // player, Fusion Monster, -> places: 0x4000 | zone, 0x8000 | place in the hand
F(game_fusion, 0x475EC, u32, Entry *, u32);                         // what Polymerization does
F(is_substitute, 0x46B98, u32, u32);                                // by ID
F(monsters_of, 0x11D90, int, u32);
F(to_deck, 0x222F4, void, u32, u32);                                // a card of the field on top of its owner's Deck
F(banish, 0x220B4, void, u32, u32, u32);
F(discard_random, 0x2A4D4, void, u32, u32, u32);
F(game_no_special, 0x10D64, u32, u32);
enum { SET_CARDS = 0x12, ALL_CARDS = MONSTERS | SPELLS_TRAPS };
#define MATERIALS (*(volatile u8 *)(0x02017740 + 0x502))            // bits 0-1: how many
#define FUSION_CARD (*(volatile u16 *)(0x02017740 + 0x500))

_Static_assert(sizeof(Gods) <= 0x80 && sizeof(Themed) <= 0x80, "size");

static u32 is_monarch(u32 word) { return number_of(word) - ZABORG <= CAIUS - ZABORG; }
static u32 original_atk(u32 word) { return (STATS[number_of(word)] >> 9 & 511) * 10; }

// ---- Fusion ----
// Only real Cyber Dragons, those of the field first. A full field needs one from there.
u32 fusion_materials(u32 p, u32 card, u16 *to) {
    u32 want = number_of(card) == CYBER_TWIN ? 2 : number_of(card) == CYBER_END ? 3 : 0, n = 0;
    if (is_hero_fusion(card)) { u16 at[4]; n = hero_materials(p, card, 3, at); for (u32 i = 0; i < n && i < 3; i++) to[i] = at[i]; return n != 0; }
    if (!want) return game_materials(p, card, to);
    for (u32 z = 0; z < 5 && n < want; z++) if (word_at(p, z) & 0xFFF && number_of(word_at(p, z)) == CYBER_DRAGON) to[n++] = 0x4000 | z;
    if (!n && monsters_of(p) >= 5) return 0;
    for (u32 i = 0; i < SIDE(p, N_HAND, u8) && n < want; i++) if (number_of(PILE(p, IN_HAND)[i]) == CYBER_DRAGON) to[n++] = 0x8000 | i;
    return n == want;
}
static void remember(u32 p, u32 word);
static u32 at_place(u32 p, u32 at);
u32 fusion_begins(u32 p, u32 card, u16 *to) {                       // the same, asked by the routine that carries the Fusion out: it wants to know how many
    if (is_hero_fusion(card)) return hero_begins(p, card, to);
    u32 r = fusion_materials(p, card, to), n = number_of(card);
    if (r) for (u32 i = 0; i < 2; i++) remember(p, at_place(p, to[i]));
    if (r && (n == CYBER_TWIN || n == CYBER_END)) MATERIALS = (MATERIALS & ~3) | (n - CYBER_TWIN + 2);
    return r;
}
u32 substitute(u32 id) { u32 n = number_of(FUSION_CARD); return is_hero_fusion(n) || n == CYBER_TWIN || n == CYBER_END ? 0 : is_substitute(id); }

// Power Bond: the Machines of the Fusion Deck whose materials are there; for the computer the one with the most ATK is the first.
static int bond_list(u32 p) {
    u32 n = 0;
    u16 to[4];
    for (u32 i = 0; i < SIDE(p, N_FUSION, u8); i++) {
        u32 c = PILE(p, FUSION)[i];
        if ((STATS[number_of(c)] >> 20 & 31) != MACHINE || is_ours(c) || !fusion_materials(p, c, to)) continue;
        u32 at = n++;
        if (p) for (; at && original_atk(LIST[at - 1]) < original_atk(c); at--) LIST[at] = LIST[at - 1];
        LIST[at] = c; LIST_KIND[n - 1] = 8;
    }
    return LIST_COUNT = n;
}
static u32 can_bond(u32 p) { return (u16)may_summon(p) && bond_list(p) > 0; }
static u32 bond(Entry *e, u32 me) {
    td->bonding = 1 + me;
    u32 r = game_fusion(e, 0);
    td->bonding = 0;
    return r;
}
static void themed_tributes(u32 p, u32 tributes) { td->tributed = tributes ? 1 + p : 0; }                   // from summon_from_hand
static void themed_fusion(u32 p) { td->coming = td->bonding == 1 + p ? 1 + p : 0; }          // from fusion_summon

// ---- a monster has arrived ----
static void themed_arrival(u32 p, u32 z, u32 how) {
    u32 word = word_at(p, z) & 0xFFF, tributed = td->tributed == 1 + p, power = td->coming == 1 + p;
    td->coming = td->tributed = 0;
    if (z > 4) return;
    td->power[p][z] = 0; magician_arrival(p, z, word, how); kaiba_arrival(p, z, word, how); mai_arrival(p, z, word, how); nameless_arrival(p, z, word, how); hero_arrival(p, z, word, how);
    if (how == 7 && power && p) ZONE(p, z)[6] = ZONE(p, z)[6] & ~1;  // the computer chose by the printed ATK; it paid for an attack
    if (how == 7 && power) { td->power[p][z] = word | 0x8000; td->owed[p] = td->owed[p] + original_atk(word); }
    if (how == 5 && tributed && is_monarch(word)) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word;
}
static u32 themed_idle(void) {                                      // -> 1: something begins
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++)
        if (td->power[p][z] && (!face_up(p, z) || (td->power[p][z] & 0xFFF) != (word_at(p, z) & 0xFFF))) td->power[p][z] = 0;
    if (td->fought || phase_now() != 3) td->golem = td->fought = 0;
    if (phase_now() == 5) for (u32 p = 0; p < 2; p++) if (td->owed[p]) { damage(p, td->owed[p]); td->owed[p] = 0; return 1; }
    return 0;
}
static u32 themed_bonus(u32 p, u32 z) { u32 w = word_at(p, z) & 0xFFF; return td->power[p][z] == (w | 0x8000) ? original_atk(w) : 0; }

// ---- Ancient Gear Golem ----
// Every command of the duel, from seen_order. 0x33: an attack at a monster, 0x34 directly, 0x31: the battle is fought.
static u32 battle_zone(u32 p);
static void themed_order(u32 what, u32 a) {
    magician_order(what, a); joey_order(what); nameless_order(what); hero_order(what, a);
    u32 p = what >> 15 & 1, z;
    switch (what & 0x7FFF) {
    case 0x33: case 0x34: z = battle_zone(p); td->golem = z < 5 && stands(p, z, GEAR_GOLEM) ? 1 + p : 0; td->golem_zone = z; td->fought = 0; break;
    case 0x31: td->fought = 1; break;
    }
}
static u32 held_back(Entry *e) {                                    // no Spell or Trap Card of the other side while the Golem attacks
    u32 p = e->who & 1;
    return td->golem == 2 - p && phase_now() == 3 && (STATS[number_of(e->card)] >> 20 & 31) > REPTILE && stands(!p, td->golem_zone, GEAR_GOLEM);
}
u32 not_special(u32 card) { return number_of(card) == GEAR_GOLEM || number_of(card) == RA || number_of(card) == DARKNESS || number_of(card) == ENVOY || is_hero_fusion(card) ? 1 : game_no_special(card); }

// ---- Cyber Dragon: out of the hand, if only the opponent has a monster ----
static u32 cyber_ready(u32 p) {
    return my_turn(p) && (phase_now() == 2 || phase_now() == 4) && (u16)may_summon(p) && monsters_of(!p) > 0 && !monsters_of(p) && hand_place(p, CYBER_DRAGON);
}
static u32 cyber_leaves(u32 p) {                                    // the card itself, out of the hand
    u32 i = hand_place(p, CYBER_DRAGON), c = i ? PILE(p, IN_HAND)[i - 1] : 0;
    if (c) send(p, 0xC2, c);
    return c;
}
static u32 cyber_action(void) {                                     // Special Summon in the menu; the game asks for the position. -> 0: done
    u32 c;
    switch (MENU_STEP >> 2 & 0xFF) {
    case 0:
        if (!cyber_ready(0) || !(c = cyber_leaves(0))) return 0;
        cv->entry = c; cv->paid = 1;
        break;
    case 1: c = cv->entry; special_summon(0, &c, 1, 1); break;
    default: return 0;
    }
    MENU_STEP = MENU_STEP + 4;
    return 1;
}

// ---- the Monarchs ----
static u32 target_there(Entry *e, u32 *p, u32 *z) { *p = e->target[0] & 1; *z = e->target[0] >> 8; return (word_at(*p, *z) & 0xFFF) == e->target[1] && e->target[1]; }
static u32 to_deck_target(Entry *e, u32 x) { u32 p, z; if (target_there(e, &p, &z)) to_deck(p, z); return x; }
static u32 banish_target(Entry *e, u32 x) { u32 p, z; if (target_there(e, &p, &z)) banish(p, z, 0); return x; }
static u32 monarch(Entry *e, u32 me, u32 n) {
    u32 other = 1 - me, step = STEP;
    if (step == 0x60) return 0;                                     // `point` is done
    switch (n) {
    case ZABORG:   return point(e, me, (MONSTERS << 16 | MONSTERS) | MUST, 1, destroy_target, "Select a monster to destroy.", 0);
    case GRANMARG: return point(e, me, (SET_CARDS << 16 | SET_CARDS) | MUST, 1, destroy_target, "Select a Set card to destroy.", 0);
    case MOBIUS:   return point(e, me, SPELLS_TRAPS << 16 | SPELLS_TRAPS, 2, destroy_target, "Select a Spell or Trap Card. (B: none)", "Select another Spell or Trap Card. (B: no more)");
    case RAIZA:    return point(e, me, (ALL_CARDS << 16 | ALL_CARDS) | MUST, 1, to_deck_target, "Select a card for the top of its owner's Deck.", 0);
    case CAIUS: {
        u32 r = point(e, me, (ALL_CARDS << 16 | ALL_CARDS) | MUST, 1, banish_target, "Select a card to remove from play.", 0);
        if (r == 0x60) { u32 s = STATS[number_of(e->target[1])]; if (s >> 29 == A_DARK && (s >> 20 & 31) <= REPTILE) damage(other, 1000); }
        return r;
    }
    case THESTALOS:
        if (step == 0x80) {
            if (!SIDE(other, N_HAND, u8)) return 0;
            e->target[2] = SIDE(other, N_GRAVE, u8);
            discard_random(other, 1, 1);
            return 0x7F;
        }
        if (SIDE(other, N_GRAVE, u8) > e->target[2]) {
            u32 s = STATS[number_of(PILE(other, GRAVE)[NEWEST_IN_GRAVE(other)])];
            if ((s >> 20 & 31) <= REPTILE) damage(other, 100 * (s >> 25 & 15));
        }
    }
    return 0;
}

// ---- the computer ----
static u32 bond_worth(void) {                                       // Power Bond, if the cost does not kill it and the blow is worth it
    if (!holds(1, POWER_BOND) || !can_bond(1)) return 0;
    u32 atk = original_atk(LIST[0]), mine = SIDE(1, 0, u16), his = SIDE(0, 0, u16);
    int foe = strongest(0);
    if (phase_now() != 2) return 0;
    if (!monsters_of(0)) return 2 * atk >= his || mine > atk + 1000;
    return (int)(2 * atk) > foe && (mine > atk + 1000 || 2 * atk - foe >= his);
}
// Its Normal Summon: a Monarch whose effect would hit only its own side stays in the hand.
static u32 wasted(u32 card) {
    u32 any = 0, set = 0, own_set = 0;
    if (!is_monarch(card)) return 0;
    for (u32 z = 0; z < 10; z++) {
        if (word_at(0, z) & 0xFFF) { any |= 1 << (z > 4); if (!face_up(0, z)) set = 1; }
        if (word_at(1, z) & 0xFFF && !face_up(1, z)) own_set = 1;
    }
    switch (number_of(card)) {
    case ZABORG: return !(any & 1);
    case RAIZA: case CAIUS: return !any;
    case GRANMARG: return !set && own_set;
    }
    return 0;
}

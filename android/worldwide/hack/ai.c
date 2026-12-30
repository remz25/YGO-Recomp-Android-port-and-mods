// What the computer does beyond the game's own routines. Part of converge.c; who plays how: ../styles.toml.
// The game tries every Summon in its head: it keeps a copy of the duel, changes the field, lets its monsters fight and adds up the damage
// (0x66790, 0x667F8, 0x668F4, 0x667C4). The same is asked here about Spells and Monarchs, only with what lies face up.
F(sim_begin, 0x66790, void, void);
F(sim_ready, 0x667F8, void, void);                                  // its monsters stand up and have not attacked
F(game_fight, 0x668F4, int, void);
F(sim_attacker, 0x6661C, u32, void);                                // the next attack -> FOUND: bits 4-6 who, 7-9 whom, 10 lost, 11 destroyed, then the difference
F(sim_can, 0x5823C, u32, u32);                                       // may it fight at all?
F(sim_phase, 0x58158, void, u32, u32, u32, u32);
F(sim_end, 0x667C4, void, void);
F(sim_attack, 0x66308, void, u32, u32, u16 *);                      // one attacker, one target: what would come of it
enum { PLANS = 1, AGGRESSIVE = 2, DEFENSIVE = 4, CONTROL = 8, TRIBUTES_ = 16, FUSES = 32 };
enum { CHANGE_OF_HEART = 296, RAIGEKI = 339, REBORN = 353, POLYMERIZATION = 1007 };
#define WAY (*(volatile u16 *)0x02015BEE)                           // the upper half of the game's own word; the game never looks there
#define AI_STEP (*(volatile u8 *)0x02015BFA)                         // of its own routine for a Main Phase (0x6D710): 0 attack possible? then to battle at once, 4 the Spells of the hand
#define ZONE_CARD(p, z) (*(volatile u32 *)ZONE(p, z))

static void sim_take(u32 p, u32 z) { ZONE_CARD(p, z) = ZONE_CARD(p, z) & ~0xFFF; }
static void sim_put(u32 z, u32 card) { ZONE_CARD(1, z) = (ZONE_CARD(1, z) & ~0xFFF) | (card & 0xFFF); ZONE(1, z)[6] = (ZONE(1, z)[6] | 2) & ~1; }
// The game's own sum of a Battle Phase takes the monster of the SECOND zone away after every blow, whoever fell (0x6696E: one bit of the result
// taken for the zone). With more than one monster it counts wrongly. For who plans it is counted right.
int ai_fight(void) {
    volatile u16 *found = (volatile u16 *)0x02015C0C, *tired = (volatile u16 *)0x02019D6E; volatile u8 *fallen = (volatile u8 *)0x02017720;
    int sum = 0;
    if (!(WAY & PLANS)) return game_fight();
    *fallen = *fallen & ~63;                                        // bits 0-2 its own, 3-5 the player's
    if (!(u16)sim_can(1)) return 0;
    sim_phase(0x02018FE4, 1, 0, 0);
    for (u32 n = 0; n < 10 && (u16)sim_attacker(); n++) {
        u32 a = found[0]; int by = (short)found[2];
        *tired = *tired | 1 << (a >> 4 & 7);
        if (a & 1 << 10) sim_take(1, a >> 4 & 7), *fallen = *fallen + 1;
        if (a & 1 << 11) sim_take(0, a >> 7 & 7), *fallen = *fallen + 8;
        sum += by;
    }
    return sum;
}
static int sim_result(void) { sim_ready(); int r = ai_fight(); sim_end(); return r; }

static u32 strongest_at(u32 p) {                                    // the zone of the strongest face-up monster, 5: none
    int best = -1; u32 at = 5; Monster m;
    for (u32 z = 0; z < 5; z++) if (face_up(p, z)) { monster_with_bonus(p, z, &m); if (m.atk > best) best = m.atk, at = z; }
    return at;
}
static u32 best_dead(void) {                                        // the strongest monster in either Graveyard that may come back
    u32 best = 0; int high = 0;
    for (u32 p = 0; p < 2; p++) for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) {
        u32 c = PILE(p, GRAVE)[i], s = STATS[number_of(c)];
        if ((s >> 20 & 31) <= REPTILE && !(u16)not_special(c) && (int)original_atk(c) > high) high = original_atk(c), best = c;
    }
    return best;
}
// A Spell that wins the duel in this Battle Phase, or, for Change of Heart and the `control` way, one that turns it. -> its number
static u32 plan_spell(void) {
    int now, then, his = SIDE(0, 0, u16);
    u32 t = strongest_at(0), dead; int z = free_zone(1);
    sim_begin(); now = sim_result();
    if (now >= his) return 0;
    if (holds(1, RAIGEKI) && monsters_of(0) > 0) {
        sim_begin(); for (u32 i = 0; i < 5; i++) sim_take(0, i);
        then = sim_result(); if (then >= his || (WAY & CONTROL && then - now >= 1500)) return RAIGEKI;
    }
    if (holds(1, CHANGE_OF_HEART) && t < 5 && z >= 0) {
        u32 c = word_at(0, t);
        sim_begin(); sim_take(0, t); sim_put(z, c);
        then = sim_result(); if (then >= his || then - now >= 2000) return CHANGE_OF_HEART;
    }
    if (holds(1, REBORN) && z >= 0 && (dead = best_dead())) {
        sim_begin(); sim_put(z, dead);
        then = sim_result(); if (then >= his) return REBORN;
    }
    return 0;
}
// The Tribute Summon of a Monarch for the sake of its effect. The game itself sees only the 2400 ATK.
static u32 plan_monarch(void) {
    int now, best = 0;
    if (SIDE(1, 8, u8) & 0x10 || !(u16)may_summon(1)) return 0;     // Normal Summoned already
    u32 give = weakest(1, 0), t = strongest_at(0), backs = 0, set = 0, any = 0;
    if (give > 4 || is_ours(word_at(1, give)) || is_god(word_at(1, give)) || keeps_dragon(give)) return 0;
    int cost = face_up(1, give) ? (int)original_atk(word_at(1, give)) - 1500 : 0;
    for (u32 z = 0; z < 10; z++) if (word_at(0, z) & 0xFFF) any = 1, backs += z > 4, set += !face_up(0, z);
    if (!any && !SIDE(0, N_HAND, u8)) return 0;
    sim_begin(); now = sim_result();
    for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) {
        u32 c = PILE(1, IN_HAND)[i], n = number_of(c), removes = n == ZABORG || n == RAIZA || n == CAIUS; int more = 0;
        if (!is_monarch(c) || !(u16)summonable(1, c)) continue;
        switch (n) {
        case ZABORG: more = t < 5 ? 0 : 500; break;                 // a Set monster: nobody knows what it is
        case RAIZA: case CAIUS: more = t < 5 ? 0 : 600; break;
        case MOBIUS: more = 800 * (backs > 2 ? 2 : backs); break;
        case GRANMARG: more = set ? 800 : 0; break;
        case THESTALOS: more = SIDE(0, N_HAND, u8) ? 800 : 0; break;
        }
        sim_begin(); sim_take(1, give); sim_put(give, c);
        if (removes && t < 5) sim_take(0, t);
        int danger = strongest(0) > 2400;                           // still as the copy stands
        int gain = sim_result() + more - now;
        if (danger && more < 1600) continue;
        if (gain >= (WAY & TRIBUTES_ ? 400 : 700) + (cost > 0 ? cost : 0) && gain > best) best = gain, cv->entry = i, cv->zone[0] = give;
    }
    return best > 0;
}
#define AI_CHOICE (*(volatile u8 *)0x02015BF6)                      // 200: the card of the hand in 0x02015BFB is played next
static u32 ai_waits(void) { return (WAY & PLANS || (td->plans && td->plan_turn == TURN)) && AI_CHOICE == 200; }
static u32 play_spell(u32 number) {                                 // the choice, and the step that carries it out; the routine begins anew after it
    if (!game_try_spell(card_id(number))) return 0;
    AI_STEP = 4;
    return 2;
}
// At the start of Main Phase 1, before the game's own plans. -> 1: something begins; 2: a Spell is chosen, and the game's own routine plays it (AI_CHOICE)
static u32 ai_plans(void) {
    u32 n;
    if (phase_now() != 2) return 0;
    if (td->plan_turn != TURN) td->plan_turn = TURN, td->plans = 0;
    if (td->plans >= 6) return 0;                                   // whatever goes wrong: no endless loop
    if ((n = hero_spell()) || (n = magician_spell())) { td->plans++; if (play_spell(n)) return 2; }        // whoever has them, plans or not
    if (!(WAY & PLANS)) return 0;
    td->plans++;
    if (bond_worth() && play_spell(POWER_BOND)) return 2;
    n = plan_spell();
    if (n && play_spell(n)) return 2;
    if (WAY & FUSES) for (n = POLYMERIZATION; n <= POLYMERIZATION + 1; n++) if (holds(1, n) && play_spell(n)) return 2;
    if (plan_monarch()) { u32 z = cv->zone[0]; summon_from_hand(1, cv->entry, z, 0x90 | z, 1); return 1; }
    return 0;
}
// Cyber Dragons are not given as Tributes while Power Bond waits for them.
static u32 keeps_dragon(u32 z) { return number_of(word_at(1, z)) == CYBER_DRAGON && WAY & PLANS && holds(1, POWER_BOND) && SIDE(1, N_FUSION, u8); }
static u32 only_dragons(u32 card) {
    u32 any = 0, level = STATS[number_of(card)] >> 25 & 15;
    if (level < 5 || level > 10 || !(WAY & PLANS)) return 0;
    for (u32 z = 0; z < 5; z++) if (word_at(1, z) & 0xFFF) { if (!keeps_dragon(z)) return 0; any = 1; }
    return any;
}
// An attack the game has found (r = 1) or not.
static u32 way_of_attack(u32 r, u32 z, u16 *to) {
    Monster m, k; u32 t = to[0] >> 7 & 7;
    if (!face_up(1, z)) return r;
    monster_with_bonus(1, z, &m);
    if ((u16)r && WAY & DEFENSIVE && !(to[0] & 2) && (short)to[2] < (int)SIDE(0, 0, u16)) {
        for (u32 i = 0; i < 5; i++) if (i != t && face_up(0, i)) { monster_with_bonus(0, i, &k); if (k.atk > m.atk) return 0; }
    }
    if (!(u16)r && WAY & AGGRESSIVE && m.atk > 0 && monsters_of(1) > monsters_of(0))
        for (u32 i = 0; i < 5; i++) if (face_up(0, i) && !(ZONE(0, i)[6] & 1)) {
            monster_with_bonus(0, i, &k);
            if (k.atk == m.atk) { sim_attack(z, i, to); to[0] |= 8; return 1; }
        }
    return r;
}

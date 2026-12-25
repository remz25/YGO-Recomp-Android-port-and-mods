// The Egyptian Gods. Part of converge.c. The game knows one or two Tributes only, so a God has a Normal Summon of its own, which ends in the game's routine for one.
// Type and Attribute: the cards carry Attribute 7 and an ordinary Type (Reptile), because the game takes Type 24, its own unused "Divine-Beast", for no monster in 94
// places. On the field and in the card view they are DIVINE and Divine-Beast (make_wwe.py, stubs.s).
enum { DIVINE = 24 | 7 << 5 };
F(tributable, 0x11F9C, u32, u32, u32);
F(free_zone, 0x11F74, int, u32);
F(card_here, 0x710C8, u32, void);                                   // under the cursor
F(normal_summon, 0x642F8, void, u32, u32, u32, u32, u32);           // player, place in the hand, zone, zones to Tribute, 1 = face-up in Attack Position
F(game_summon, 0x53CE8, void, u32, u32);                            // the actions Summon and Set
F(game_summonable, 0x62ADC, u32, u32, u32);

typedef struct {
    u16 lost[2][5];                                                 // Slifer: the monster there lost 2000 ATK: the card | 0x8000
    struct { u16 card; u8 p, z; } due[4], hit;                      // summoned before the opponent's Slifer; hit: the one its effect is about
    u8 dues, chosen, summoning, zone[3];                            // summoning: 1 + player, until the God is there
    u16 doomed;                                                     // Special Summoned Gods, one bit a zone: to the Graveyard in the End Phase
} Gods;
#define gd ((volatile Gods *)0x0202DF00)

static u32 is_god(u32 word) { return number_of(word) - SLIFER < GODS; }
static u32 god_tributes(u32 p) { u32 n = 0; for (u32 z = 0; z < 5; z++) n += (u16)tributable(p, z) != 0; return n; }
static u32 god_ready(u32 p) {
    return my_turn(p) && (phase_now() == 2 || phase_now() == 4) && !(SIDE(p, 8, u8) & 0x10) && (u16)may_summon(p) && god_tributes(p) >= 3;      // bit 4: Normal Summoned this turn
}
static u32 hand_place(u32 p, u32 number) {                          // + 1
    for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) if (number_of(PILE(p, IN_HAND)[i]) == number) return i + 1;
    return 0;
}
static void god_comes(u32 p, u32 number) {
    u32 i = hand_place(p, number);
    int z = free_zone(p);
    if (!i || z < 0) return;
    gd->summoning = 1 + p;
    normal_summon(p, i - 1, z, 0, 1);
    SIDE(p, 8, u8) = SIDE(p, 8, u8) | 0x30;                         // the turn's Normal Summon is used, as the game's own path marks it
}
// "Can it be Summoned or Set", for the menu and the computer: never by the game's rules.
u32 summonable(u32 p, u32 card) { return is_god(card) ? 0 : game_summonable(p, card); }

// The action Summon of the menu, called every frame until bit 1 of MENU is gone.
void summon_action(u32 up, u32 special) {
    u32 card = number_of(DUEL(0x1B28, u16)), n = 0;
    if (!is_god(card)) { game_summon(up, special); return; }
    switch (MENU_STEP >> 2 & 0xFF) {
    case 0:
        if (!up || !god_ready(0)) goto finish;
        gd->chosen = 0;
        message("Select 3 monsters to Tribute. (B: stop)");
        break;
    case 1: {
        for (u32 z = 0; z < 5; z++) if (gd->chosen >> z & 1) mark_zone(z << 8, z << 8, 312);
        if (KEYS_NEW & B) { sound(2); goto finish; }
        if (!move_cursor(0xF0)) return;
        u32 z = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || !(u16)tributable(0, z)) { sound(3); return; }
        gd->chosen ^= 1 << z;
        sound(1);
        for (z = 0; z < 5; z++) n += gd->chosen >> z & 1;
        if (n < 3) return;
        ask("Tribute these 3 monsters and Normal Summon the God?");
        break;
    }
    case 2:
        if (!ANSWER || !god_ready(0)) { gd->chosen = 0; MENU_STEP = MENU_STEP - 4; return; }
        for (u32 z = 0; z < 5; z++) if (gd->chosen >> z & 1) tribute(0, z);
        break;
    case 3: god_comes(0, card); break;
    default:
    finish:
        MENU = MENU & ~2;
        return;
    }
    MENU_STEP = MENU_STEP + 4;
}

// A monster of player p has arrived in zone z; how: 5 Normal, 6 Flip, 7 Special Summon, 8 Set. -> 1: nobody may answer
static u32 god_arrived(u32 p, u32 z, u32 how) {
    u32 word = word_at(p, z) & 0xFFF, mine = gd->summoning == 1 + p && is_god(word);
    gd->summoning = 0;
    if (z > 4) return 0;
    gd->lost[p][z] = 0;
    gd->doomed &= ~(1 << (5 * p + z));
    if (how == 7 && is_god(word)) gd->doomed |= 1 << (5 * p + z);
    if ((how == 5 || how == 7) && face_up(p, z) && !(ZONE(p, z)[6] & 1) && gd->dues < 4)
        for (u32 i = 0; i < 5; i++)
            if (stands(!p, i, SLIFER)) { u32 n = gd->dues++; gd->due[n].card = word; gd->due[n].p = p; gd->due[n].z = z; break; }
    return mine;
}
// Nothing is being carried out. -> 1: something begins
static u32 god_idle(void) {
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) {
        if (gd->lost[p][z] && (!face_up(p, z) || (gd->lost[p][z] & 0xFFF) != (word_at(p, z) & 0xFFF))) gd->lost[p][z] = 0;
        u32 bit = 1 << (5 * p + z);
        if (!(gd->doomed & bit)) continue;
        if (!is_god(word_at(p, z))) gd->doomed &= ~bit;
        else if (phase_now() == 5) { gd->doomed &= ~bit; tribute(p, z); return 1; }
    }
    while (gd->dues) {
        gd->hit.card = gd->due[0].card; gd->hit.p = gd->due[0].p; gd->hit.z = gd->due[0].z;
        gd->dues--;
        for (u32 i = 0; i < gd->dues; i++) gd->due[i].card = gd->due[i + 1].card, gd->due[i].p = gd->due[i + 1].p, gd->due[i].z = gd->due[i + 1].z;
        u32 p = gd->hit.p, z = gd->hit.z, me = !p;
        if (!face_up(p, z) || (word_at(p, z) & 0xFFF) != gd->hit.card) continue;
        for (u32 i = 0; i < 5; i++) if (stands(me, i, SLIFER)) { queue_trigger((word_at(me, i) & 0xFFF) | i << 16 | 2 << 21 | 0x22 << 25 | me << 31, 0); return 1; }
    }
    return 0;
}
void monster_with_bonus(u32 p, u32 z, Monster *m);
static u32 god_effect(u32 me) {                                     // Slifer: 2000 ATK less, and destroyed if nothing is left
    u32 p = gd->hit.p, z = gd->hit.z;
    Monster m;
    if (p == me || z > 4 || !face_up(p, z) || (word_at(p, z) & 0xFFF) != gd->hit.card) return 0;
    monster_with_bonus(p, z, &m);
    if (m.atk > 0 && m.atk <= 2000) { destroy_card(p, z); after_destroy(me, p, z); }
    else if (m.atk) gd->lost[p][z] = gd->hit.card | 0x8000;
    return 0;
}
static void god_worth(u32 p, u32 z, Monster *m) {                   // p, z: a face-up monster
    u32 word = word_at(p, z);
    if (is_god(word)) {
        m->kind = DIVINE;
        if (number_of(word) == SLIFER && !switched_off(p, z)) { u32 n = 1000 * SIDE(p, N_HAND, u8); m->atk += n; m->def += n; }
    }
    if (gd->lost[p][z] == ((word & 0xFFF) | 0x8000)) m->atk = m->atk > 2000 ? m->atk - 2000 : 0;
}

// ---- the computer: its three weakest monsters, if the God is stronger than each of them and worth the trouble ----
static u32 god_plan(void) {
    u32 left = 0, place = 0;
    int high = 0, foe = 0, worth;
    Monster m;
    if (!god_ready(1)) return 0;
    for (u32 n = SLIFER; n < SLIFER + GODS && !place; n++) place = hand_place(1, n);
    if (!place) return 0;
    for (u32 z = 0; z < 5; z++) {
        if ((u16)tributable(1, z)) left |= 1 << z;
        if (face_up(0, z)) { monster_with_bonus(0, z, &m); if (m.atk > foe) foe = m.atk; }
    }
    for (u32 k = 0; k < 3; k++) {
        int best = 99999; u32 at = 0;
        for (u32 z = 0; z < 5; z++) if (left >> z & 1) {
            int atk = (STATS[number_of(word_at(1, z))] >> 9 & 511) * 10;
            if (face_up(1, z)) monster_with_bonus(1, z, &m), atk = m.atk;
            if (atk < best) best = atk, at = z;
        }
        left &= ~(1 << at); gd->zone[k] = at;
        if (best > high) high = best;
    }
    worth = 1000 * (SIDE(1, N_HAND, u8) - 1);
    cv->card = number_of(PILE(1, IN_HAND)[place - 1]);
    return worth > high && worth >= 2000 && worth > foe;
}

// ---- the icons in the lists of trunk and deck ----
F(list_icon, 0x78338, void, u32, u32, volatile u16 *, u32, u32, u32, u32);
#define FREE_TILE 0x1E0                                             // behind the game's own icons
// The Attribute's icon at x, y of a map of 32 x 32: the lists have none for 7, though the game owns a picture. The tiles are taken only if nothing is in them.
void attribute_icon(u32 row, u32 what, volatile u16 *map, u32 x, u32 y, u32 palette, u32 tile) {
    const u16 *from = (const u16 *)0x08976E08, *colour = (const u16 *)0x089769E8;
    volatile u16 *to = (volatile u16 *)(0x06000000 + 32 * FREE_TILE);
    u32 empty = 1, there = 1;
    if (what != 7) { list_icon(row, what, map, x, y, palette, tile); return; }
    for (u32 i = 0; i < 64; i++) { if (to[i]) empty = 0; if (to[i] != from[i]) there = 0; }
    if (empty) for (u32 i = 0; i < 64; i++) to[i] = from[i];
    if (empty || there) for (u32 i = 0; i < 16; i++) ((volatile u16 *)0x05000000)[16 * palette + i] = colour[i];
    for (u32 i = 0; i < 4; i++) {
        u32 at = ((y + (i >> 1)) & 31) * 32;
        map[at + ((x + (i & 1)) & 31)] = empty || there ? (FREE_TILE + i) | palette << 12 : 0;
        map[at + ((x + 2 + (i & 1)) & 31)] = 0;                     // where the Type's would stand
    }
}

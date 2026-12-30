// The Egyptian Gods. Part of converge.c. The game knows one or two Tributes only, so a God has a Normal Summon of its own, which ends in the game's routine for one.
// Type and Attribute: the cards carry Attribute 7 and an ordinary Type (Reptile), because the game takes Type 24, its own unused "Divine-Beast", for no monster in 94
// places. On the field and in the card view they are DIVINE and Divine-Beast (make_wwe.py, stubs.s).
enum { DIVINE = 24 | 7 << 5, MASK_OF_WEAKNESS = 381, ENCHANTED_JAVELIN = 831, MAGIC_CYLINDER = 879 };
F(game_tributable, 0x11F9C, u32, u32, u32);
u32 tributable(u32 p, u32 z) { return message_at(p & 1, z) ? 0 : game_tributable(p, z); }              // no Spirit Message
F(free_zone, 0x11F74, int, u32);
F(card_here, 0x710C8, u32, void);                                   // under the cursor
F(game_summon, 0x53CE8, void, u32, u32);                            // the actions Summon and Set
F(effect_of, 0x53B5C, int, u32);                                    // the place of a card in the effect table
F(game_summonable, 0x62ADC, u32, u32, u32);

typedef struct {
    u16 lost[2][5];                                                 // Slifer: the monster there lost 2000 ATK: the card | 0x8000
    struct { u16 card; u8 p, z; } due[4], hit;                      // summoned before the opponent's Slifer; hit: the one its effect is about
    u8 dues, chosen, summoning, zone[3];                            // summoning: 1 + player, until the God is there
    u16 doomed;                                                     // Special Summoned Gods, one bit a zone: to the Graveyard in the End Phase
    u16 tired;                                                      // Obelisk used his effect in this turn, one bit a zone: no attack
    u16 striking, sun[2][5], sun_card[2][5];                                  // Ra: ATK and DEF for the Life Points that were paid, and the card they belong to
} Gods;
#define gd ((volatile Gods *)0x0202DF00)

static u32 darkness_action(void);                                    // joey.c
static u32 double_action(u32 up, u32 special);                       // kaiba.c
static u32 toon_safe(u32 p, u32 z);                                 // toons.c
static u32 is_god(u32 word) { u32 n = number_of(word); return n - SLIFER <= OBELISK - SLIFER || n == RA; }
static u32 can_tribute(void);
static u32 god_takes(u32 p, u32 z) { return (u16)tributable(p, z) || (number_of(word_at(p, z)) == SLIME_TOKEN && can_tribute()); }      // the game lets no token be Tributed
static u32 god_tributes(u32 p) { u32 n = 0; for (u32 z = 0; z < 5; z++) n += god_takes(p, z) != 0; return n; }
static u32 god_ready(u32 p) {
    return my_turn(p) && (phase_now() == 2 || phase_now() == 4) && !(SIDE(p, 8, u8) & 0x10) && god_allowed(p) && god_tributes(p) >= 3;      // bit 4: Normal Summoned this turn
}
static u32 hand_place(u32 p, u32 number) {                          // + 1
    for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) if (number_of(PILE(p, IN_HAND)[i]) == number) return i + 1;
    return 0;
}
static void god_comes(u32 p, u32 number) {
    u32 i = hand_place(p, number);
    int z = free_zone(p);
    if (!i || z < 0) return;
    gd->summoning = 1 + p; ml->by_god = 1;
    summon_from_hand(p, i - 1, z, 7, 1);
    SIDE(p, 8, u8) = SIDE(p, 8, u8) | 0x30;                         // the turn's Normal Summon is used, as the game's own path marks it
}
// "Can it be Summoned or Set", for the menu and the computer: never by the game's rules.
static u32 wasted(u32 card), only_dragons(u32 card);
static u32 cyber_action(void);
u32 summonable(u32 p, u32 card) { return is_god(card) || number_of(card) == DARKNESS || number_of(card) == CURSE || no_summon(p, card) || only_tributes(p, card) || (p && (ml->locked[p] || wasted(card) || only_dragons(card))) ? 0 : game_summonable(p, card); }

// The action Summon of the menu, called every frame until bit 1 of MENU is gone.
void summon_action(u32 up, u32 special) {
    u32 card = number_of(DUEL(0x1B28, u16)), n = 0;
    if (card == CYBER_DRAGON && special) { if (!cyber_action()) MENU = MENU & ~2; return; }
    if (card == DARKNESS && special) { if (!darkness_action()) MENU = MENU & ~2; return; }
    if ((card == DARK_METAL || card == ENVOY) && special) { if (!nameless_action(card)) MENU = MENU & ~2; return; }
    if (card == H_BUBBLE && special) { if (!bubble_action()) MENU = MENU & ~2; return; }
    if (up && !special && !(MENU_STEP >> 2 & 0xFF) && shade_summons(0, card)) { MENU = MENU & ~2; return; }
    if (card == CURSE && special) { curse_action(); MENU = MENU & ~2; return; }
    if (!is_god(card)) { if (!double_action(up, special)) game_summon(up, special); return; }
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
        if (CURSOR[0] || CURSOR[1] || !god_takes(0, z)) { sound(3); return; }
        gd->chosen ^= 1 << z;
        sound(1);
        for (z = 0; z < 5; z++) n += gd->chosen >> z & 1;
        if (n < 3) return;
        ask("Tribute these 3 monsters and Normal Summon the God?");
        break;
    }
    case 2:
        if (!ANSWER || !god_ready(0)) { gd->chosen = 0; MENU_STEP = MENU_STEP - 4; return; }
        ml->sum[0] = ml->sum[1] = 0;
        cv->paid = 1;
        for (u32 z = 0; z < 5; z++) if (gd->chosen >> z & 1) offered(0, z), tribute(0, z);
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
    gd->lost[p][z] = 0; gd->sun_card[p][z] = 0;
    if (how == 5 && mine && number_of(word) == RA) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word;
    gd->doomed &= ~(1 << (5 * p + z)); gd->tired &= ~(1 << (5 * p + z));
    sun_arrival(p, z, word, how);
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
        u32 c = gd->sun_card[p][z];
        if (c && (word_at(p, z) & 0xFFF) != c) {                     // he is gone, or he has changed sides
            u32 to = 5;
            for (u32 i = 0; i < 5; i++) if (face_up(!p, i) && (word_at(!p, i) & 0xFFF) == c) to = i;
            if (to < 5) gd->sun_card[!p][to] = c, gd->sun[!p][to] = gd->sun[p][z];
            gd->sun_card[p][z] = 0;
        } else if (c && !face_up(p, z)) gd->sun_card[p][z] = 0;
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
static u32 weakest(u32 p, u32 but) {                                // the monster of p that is worth least, of those not in `but` that can be Tributed; 5: none
    int best = 99999; u32 at = 5;
    Monster m;
    for (u32 z = 0; z < 5; z++) if (!(but >> z & 1) && god_takes(p, z)) {
        int atk = (STATS[number_of(word_at(p, z))] >> 9 & 511) * 10;
        if (face_up(p, z)) monster_with_bonus(p, z, &m), atk = m.atk;
        if (atk < best) best = atk, at = z;
    }
    return at;
}
// Obelisk: Tribute two others, then every monster of the opponent is destroyed. Player: 0x80, 0x7F the cursor; both: from 0x50 on one monster after the other.
static u32 obelisk_effect(Entry *e, u32 me, u32 me_at) {
    u32 step = STEP, other = 1 - me, z = 0x50 - step, cost = 0;
    if (step == 0x80) {
        if (!stands(me, me_at, OBELISK)) return 0;
        e->target[2] = 0;
        if (!me) { message("Select 2 monsters to Tribute. (B: stop)"); return 0x7F; }
        u32 a = weakest(me, 1 << me_at), b = a < 5 ? weakest(me, 1 << me_at | 1 << a) : 5;
        if (b > 4) return 0;
        cost = 1 << a | 1 << b;
    } else if (step == 0x7F) {
        for (u32 i = 0; i < 5; i++) if (e->target[2] >> i & 1) mark_zone(i << 8, i << 8, 312);
        if (KEYS_NEW & B) { sound(2); return 0; }
        if (!move_cursor(0xF0)) return step;
        z = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || z == me_at || !god_takes(me, z)) { sound(3); return step; }
        sound(1);
        e->target[2] ^= 1 << z;
        u32 n = 0;
        for (u32 i = 0; i < 5; i++) n += e->target[2] >> i & 1;
        if (n < 2) return step;
        cost = e->target[2];
    }
    if (cost) {
        for (u32 i = 0; i < 5; i++) if (cost >> i & 1) tribute(me, i);
        gd->tired |= 1 << (5 * me + me_at);
        e->target[3] = 0;
        for (u32 i = 0; i < 5; i++) if (word_at(other, i) & 0xFFF) e->target[3] |= 1 << i;
        return 0x50;
    }
    for (; z < 5; z++) if (e->target[3] >> z & 1) { destroy_card(other, z); after_destroy(me, other, z); return 0x4F - z; }
    return 0;
}
static u32 god_may_act(u32 p, u32 z) {                              // Obelisk's effect in the menu of the player
    u32 n = 0, foe = 0;
    if (!p && number_of(word_at(p, z)) == RA) return stands(p, z, RA) && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && SIDE(p, 0, u16) > 1000;
    if (p || !stands(p, z, OBELISK) || !my_turn(p) || (phase_now() != 2 && phase_now() != 4) || active(0, 0x58A) > 0 || active(1, 0x58A) > 0) return 0;     // Mask of Restrict
    for (u32 i = 0; i < 5; i++) n += i != z && god_takes(p, i), foe += (word_at(!p, i) & 0xFFF) != 0;
    return n >= 2 && foe;
}

// ---- Obelisk cannot be chosen as a target: he is not there while a card looks for one ----
// Every card that targets has a routine for it in the sixth column of the game's effect table. It runs, and so does the check whether the card can be activated, with
// his zone empty. The exceptions choose no target: 0x483E0, 0x4C710, 0x4CD68 what is Tributed, 0x48084 a card in the Graveyard.
typedef u32 Chooser(Entry *, void *);
static u32 sees_him(u32 chooser) { chooser &= ~1; return !chooser || chooser == 0x080483E0 || chooser == 0x0804C710 || chooser == 0x0804CD68 || chooser == 0x08048084; }
static u32 hide(u32 me, u32 chooser, u32 *kept) {                   // -> which zones
    u32 which = 0;
    for (u32 p = 0; p < 2; p++) for (u32 z = 0; z < 5; z++) {
        if (!no_target(p, z) && !message_at(p, z) && (p == me || !toon_safe(p, z))) continue;
        if (p == me && ((chooser & ~1) == 0x08049C9C || (chooser & ~1) == 0x0804A810)) continue;     // take control: they need a free zone, and his is none
        kept[5 * p + z] = word_at(p, z); which |= 1 << (5 * p + z);
        *(volatile u32 *)ZONE(p, z) = kept[5 * p + z] & ~0xFFF;
    }
    return which;
}
static void show(u32 which, const u32 *kept) { for (u32 i = 0; i < 10; i++) if (which >> i & 1) *(volatile u32 *)ZONE(i >= 5, i % 5) = kept[i]; }
u32 choose_target(Entry *e, void *x, Chooser *chooser) {
    u32 kept[10], which = sees_him((u32)chooser) ? 0 : hide(e->who & 1, (u32)chooser, kept), r = chooser(e, x);
    show(which, kept);
    return r;
}
static u32 battle_zone(u32 p);
static u32 can_activate(Entry *e, u32 a, u32 b) {
    u32 n = number_of(e->card), kept[10], chooser = 0;
    int i = effect_of(n);
    if (spent(e->who & 1, n)) return 0;                             // marik.c
    if (n == TOON_KINGDOM && !((e->who >> 4 & 63) == 10 && face_up(e->who & 1, 10)) && SIDE(e->who & 1, N_DECK, u8) < 3) return 0;       // a condition in the effect table would keep the Field Spell from being carried out
    if (n == MAGIC_CYLINDER || n == ENCHANTED_JAVELIN || n == MASK_OF_WEAKNESS)            // they target the monster that attacks, and look only at the battle
        if (phase_now() == 3) { u32 p = PHASE >> 1 & 1, z = battle_zone(p); if (z < 5 && (no_target(p, z) || (p != (e->who & 1) && toon_safe(p, z)))) return 0; }
    if (i >= 0) chooser = (*(const u32 **)0x08053B90)[6 * i + 5];
    u32 which = sees_him(chooser) ? 0 : hide(e->who & 1, chooser, kept), r = game_activable(e, a, b);
    show(which, kept);
    return r;
}

static u32 slifer_effect(u32 me) {                                     // Slifer: 2000 ATK less, and destroyed if nothing is left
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
        if (gd->sun_card[p][z] == (word & 0xFFF)) { m->atk += gd->sun[p][z]; m->def += gd->sun[p][z]; }
    }
    sun_bonus(p, z, m);
    if (gd->lost[p][z] == ((word & 0xFFF) | 0x8000)) m->atk = m->atk > 2000 ? m->atk - 2000 : 0;
}


// Ra. Kind 0x22: he was Normal Summoned; else his effect in the menu, which for the computer is `striking`.
#define LIFE(p) SIDE(p, 0, u16)
static void pay(u32 p, u32 n) { order(p << 15 | 0x43, n, 1, 0); }     // a cost, no damage
static u32 ra_strikes(Entry *e, u32 x) {                             // the monster is chosen: only now the cost
    u32 me = e->who & 1, p = e->target[0] & 1, z = e->target[0] >> 8;
    pay(me, 1000);
    if ((word_at(p, z) & 0xFFF) == e->target[1] && e->target[1]) { destroy_card(p, z); after_destroy(me, p, z); }
    return x;
}
static u32 ra_effect(Entry *e, u32 me, u32 z) {
    u32 step = STEP, n = LIFE(me) - 100;
    if (step == 0x60) return 0;
    if (step == 0x80) { e->target[3] = e->who >> 10 != 0x22 || gd->striking; gd->striking = 0; }
    if (e->target[3]) {
        if (LIFE(me) <= 1000 || (step == 0x7F && KEYS_NEW & B)) { if (step == 0x7F) sound(2); return 0; }
        return point(e, me, (MONSTERS << 16 | MONSTERS) | MUST, 1, ra_strikes, "Select a monster to destroy. (B: stop)", 0);
    }
    if (!stands(me, z, RA)) return 0;
    if ((step == 0x80 || step == 0x7E) && chant_in_grave(me) && ml->sum[0] + ml->sum[1]) {
        if (!me && step == 0x80) { ask("Remove Ancient Chant in your Graveyard: ATK and DEF of the Tributes for Ra?"); return 0x7E; }
        if (me || ANSWER) { send(me, 0xD3, chant_in_grave(me)); ml->born[0] = ml->sum[0]; ml->born[1] = ml->sum[1]; ml->born_card = word_at(me, z) & 0x1FFF; }
        ml->sum[0] = ml->sum[1] = 0;
        return 0x7D;
    }
    if (LIFE(me) <= 100) return 0;
    if (!me && (step == 0x80 || step == 0x7D)) { ask("Pay all but 100 Life Points for ATK and DEF?"); return 0x7F; }
    if (!me && !ANSWER) return 0;
    pay(me, n);
    gd->sun[me][z] = n; gd->sun_card[me][z] = word_at(me, z) & 0xFFF;
    return 0;
}
static u32 god_effect(Entry *e, u32 me, u32 z) { u32 n = number_of(e->card); return n == OBELISK ? obelisk_effect(e, me, z) : n == RA ? ra_effect(e, me, z) : slifer_effect(me); }

// ---- the computer: its three weakest monsters, if the God is stronger than each of them and worth the trouble ----
static int strongest(u32 p) {
    int foe = 0; Monster m;
    for (u32 z = 0; z < 5; z++) if (face_up(p, z)) { monster_with_bonus(p, z, &m); if (m.atk > foe) foe = m.atk; }
    return foe;
}
static u32 god_plan(void) {
    u32 left = 0, which = 0;
    int high = 0, worth = 0;
    Monster m;
    if (!god_ready(1)) return 0;
    if (hand_place(1, SLIFER)) which = SLIFER, worth = 1000 * (SIDE(1, N_HAND, u8) - 1);
    u32 mine = SIDE(1, 0, u16), his = SIDE(0, 0, u16);
    if (hand_place(1, RA) && mine > 100) {                          // he costs all but 100: only for a blow that ends the duel, or with much behind it
        int sun = mine - 100, blow = sun - strongest(0);
        if (sun > worth && phase_now() == 2 && (blow >= (int)his || mine >= 4000)) which = RA, worth = sun;
    }
    if (hand_place(1, OBELISK) && worth <= 4000) which = OBELISK, worth = 4000;
    if (!which) return 0;
    for (u32 k = 0; k < 3; k++) {
        u32 at = weakest(1, left);
        int atk = (STATS[number_of(word_at(1, at))] >> 9 & 511) * 10;
        if (face_up(1, at)) monster_with_bonus(1, at, &m), atk = m.atk;
        left |= 1 << at; gd->zone[k] = at;
        if (atk > high) high = atk;
    }
    cv->card = which;
    return worth > high && worth >= 2000 && worth > strongest(0);
}
static u32 ra_plan(void) {                                          // 1000 Life Points for a monster nothing here can beat
    if (SIDE(1, 0, u16) <= 2500 || strongest(0) <= strongest(1)) return 0;
    for (u32 z = 0; z < 5; z++) if (stands(1, z, RA)) { gd->hit.z = z; gd->striking = 1; return 1; }
    return 0;
}
// His effect costs his attack: only against something he cannot beat, or three monsters and more.
static u32 obelisk_plan(void) {
    u32 foes = 0;
    for (u32 z = 0; z < 5; z++) foes += (word_at(0, z) & 0xFFF) != 0;
    if (active(0, 0x58A) > 0 || active(1, 0x58A) > 0 || !(foes >= 3 || strongest(0) >= 4000)) return 0;
    for (u32 z = 0; z < 5; z++) if (stands(1, z, OBELISK) && !(gd->tired >> (5 + z) & 1)) {
        u32 a = weakest(1, 1 << z), b = a < 5 ? weakest(1, 1 << z | 1 << a) : 5;
        if (b < 5) { gd->hit.z = z; return 1; }
    }
    return 0;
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

// The Type Convergence bosses: one Level 10 monster for each Type, summoned with 2 monsters of that Type.
// The game calls `resolve` every frame while one of their effects is carried out; it returns the number of its next step,
// 0 when done. Arrival Effects are queued by systems/convergence.s once nobody can answer the summon any more.
// There are no variables here: what must be remembered is in the chain entry, the zone or the game's own lists.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;

enum { DRAGON = 1, ZOMBIE, FIEND, PYRO, SEA_SERPENT, ROCK, MACHINE, FISH, DINOSAUR, INSECT, BEAST, BEAST_WARRIOR, PLANT,
       AQUA, WARRIOR, WINGED_BEAST, FAIRY, SPELLCASTER, THUNDER, REPTILE, TRAP, SPELL };
enum { WATER = 3 };

typedef struct { u16 card, who; u8 flags, _5; u16 p6, p8; u8 count, _B; u16 target[4]; } Entry;     // of the chain
typedef struct { u32 a, b; } Card;                                                                 // in a pile
typedef struct { u8 b[0x98]; } Zone;

extern const u16 boss_ids[22];
#define KONAMI ((const u16 *)0x08099A64)
#define STATS ((const u32 *)0x08663A00)
#define PLAYER(p) ((u8 *)0x0201BFB4 + 0x13C4 * (p))
#define ZONES(p) ((Zone *)(0x0201BFD0 + 0x13C4 * (p)))
#define STEP (*(volatile u8 *)0x0201AA44)
#define TURN (*(volatile u16 *)0x0201E780)
#define TURN_FLAGS (*(volatile u8 *)0x0201E782)                 // bit 1 player, bits 2-4 phase
#define LIST ((Card *)0x02023030)
#define LIST_KIND ((u8 *)0x02023430)
#define LIST_COUNT (*(volatile u16 *)0x020234B0)
#define LIST_CURSOR ((volatile u16 *)0x020234B4)
#define CURSOR ((volatile u32 *)0x03006594)                     // player, row, zone
#define KEYS_NEW (*(volatile u16 *)0x03000046)
#define ANSWER (*(volatile u16 *)0x0201E80C)

void queue_trigger(u32 what, u32 data), command(u32 number, u32 a, u32 b, u32 c), special_summon(u32 p, const Card *c, u32 up, u32 how);
u32 may_summon(u32 p); int free_zone(u32 p); u32 may_revive(u32 p, u32 place);
u32 no_special(u32 konami), no_special2(u32 card);
u32 move_cursor(u32 places), game_may_point(u32 p, u32 row, u32 zone, u32 places);
void open_list(u32 p, int pile, u32 card, u32 x), show_message(u32 a, u32 b, u32 c, const char *text), question(const char *text), sound(u32 which);
void show_grave_card(u32 p, u32 konami), grave_to_hand(u32 p, u32 card), gain(u32 p, u32 amount), damage(u32 p, u32 amount);
u32 destroy_target(Entry *e, u32 x), return_target(Entry *e, u32 x);
u32 is_hit(Entry *e, u32 p, u32 zone), destroy(u32 p, u32 zone, u32 x), after_destroy(u32 by, u32 p, u32 zone);
u32 active_field(void), is_toon(u32 konami);
#define KONAMI_IDS ((const u16 *)0x08099A64)
#define TOON_KINGDOM 0x150E
#define TOON_ALLIGATOR 0x1123                                   // an ordinary monster: the game's own list of Toons leaves it out
u32 atk_now(u32 p, u32 zone), type_now(u32 p, u32 zone); int active(u32 p, u32 konami);

static u32 number(const void *card) { return *(const u16 *)card & 0x7FFF; }
static u32 stats(const void *card) { return STATS[number(card)]; }
static u32 type_of(u32 word) { return word >> 20 & 31; }
static void say(const char *text) { show_message(0x206, 0x712, 0xB, text); }

// The Type whose boss this card is, or 0.
static u32 boss(const void *card) {
    u32 n = number(card), type = type_of(STATS[n]);
    return n && type <= REPTILE && KONAMI[n] == boss_ids[type] ? type : 0;
}
static u32 face_up(u32 p, u32 zone) { const u8 *z = ZONES(p)[zone].b; return number(z) && z[0xA] & 2; }
static u32 switched_off(const u8 *zone) { return zone[0x95] & 8; }
// Face-up monsters of a Type the player controls, without the one in zone `but`.
static u32 others(u32 p, u32 type, u32 but) {
    u32 n = 0;
    for (u32 z = 0; z < 5; z++) n += z != but && face_up(p, z) && type_now(p, z) == type;
    return n;
}
static u32 in_grave(u32 p, u32 type, u32 attribute) {
    const Card *c = (const Card *)(PLAYER(p) + 0xBA4);
    u32 n = 0;
    for (u32 left = PLAYER(p)[4]; left; left--, c++) {
        u32 s = stats(c);
        n += attribute ? s >> 29 == attribute && type_of(s) <= REPTILE : type_of(s) == type;
    }
    return n;
}

// ---------------------------------------------------------------- Arrival Effects

// The other player's cards the game's own cursor may stand on.
static u32 may_point(u32 p, u32 row, u32 zone, u32 places) { return (u16)game_may_point(p, row, zone, places) != 0; }
static int first_place(u32 p, u32 places) {
    for (u32 z = 0; z < 11; z++)
        if (may_point(p, z < 5 ? 0 : z < 10 ? 5 : 10, z < 5 ? z : z < 10 ? z - 5 : 0, places)) return p | z << 8;
    return -1;
}
enum { MONSTERS = 0xF0, SPELLS_TRAPS = 0x0E, FACE_UP_MONSTERS = 0xE0 };

// Choose up to `most` of the opponent's cards, one after the other. Steps 0x80 and 0x7D say what to do, 0x7F and 0x7C move the cursor.
static u32 point(Entry *e, u32 me, u32 places, u32 most, u32 (*act)(Entry *, u32), const char *first, const char *second) {
    u32 step = STEP, other = 1 - me, second_one = step == 0x7D || step == 0x7C;
    int place;
    places <<= 16 * other;
    if (step == 0x80 || step == 0x7D) {
        place = first_place(other, places);
        if (place < 0) return 0;
        if (!me) return say(second_one ? second : first), step - 1;
    } else {
        if (most > 1 && KEYS_NEW & 2) return sound(2), 0;
        if (!move_cursor(places)) return step;
        u32 p = CURSOR[0], row = CURSOR[1], zone = CURSOR[2];
        if (p != other || !may_point(p, row, zone, places)) return sound(3), step;
        place = p | (row + zone) << 8;
    }
    e->target[0] = place;
    e->target[1] = number(&ZONES(other)[place >> 8]);
    e->count = (e->count & ~7) | 1;
    act(e, 0);
    return most > 1 && !second_one ? 0x7D : 0x60;
}

// Destroy all face-up monsters of the opponent with at most this ATK. Which ones is settled at the start.
static u32 sweep(Entry *e, u32 me, u32 limit) {
    u32 step = STEP, other = 1 - me, zone = step == 0x80 ? 0 : 0x7F - step;
    if (step == 0x80) {
        e->target[3] = 0;
        for (u32 z = 0; z < 5; z++)
            if (face_up(other, z) && atk_now(other, z) <= limit) e->target[3] |= 1 << z;
    }
    for (; zone < 5; zone++)
        if (e->target[3] >> zone & 1 && is_hit(e, other, zone)) {
            destroy(other, zone, 1);
            after_destroy(me, other, zone);
            return 0x7E - zone;
        }
    return 0;
}

enum { FROM_DECK, FROM_GRAVE, TO_HAND };
static u32 fits(u32 me, u32 how, u32 type, u32 place, const Card *c) {
    u32 s = stats(c);
    if (type_of(s) != type) return 0;
    if (how == TO_HAND) return 1;
    if (how == FROM_GRAVE) return (type != BEAST || (s >> 25 & 15) <= 4) && (u16)may_revive(me, place);
    return (s >> 25 & 15) <= 4 && (s >> 18 & 3) < 2 && !no_special(KONAMI[number(c)]) && !no_special2(number(c));
}
static u32 fill(u32 me, u32 how, u32 type) {
    const Card *c = (const Card *)(PLAYER(me) + (how == FROM_DECK ? 0x924 : 0xBA4));
    u32 all = PLAYER(me)[how == FROM_DECK ? 3 : 4], n = 0;
    for (u32 i = 0; i < all; i++)
        if (fits(me, how, type, i, c + i)) {
            LIST_KIND[n] = how == FROM_DECK ? 2 : 4;
            LIST[n++] = c[i];
        }
    return LIST_COUNT = n;
}
static const Card *chosen(void) { return LIST + (short)LIST_CURSOR[0] + (LIST_CURSOR[1] & 1); }
static u32 possible(u32 me, u32 how, u32 type) {
    return (how == TO_HAND || (may_summon(me) && free_zone(me) >= 0)) && fill(me, how, type);
}
// Choose up to `most` cards of a pile; each is Special Summoned or added to the hand before the next is chosen.
static u32 choose(Entry *e, u32 me, u32 how, u32 type, u32 most, const char *text, const char *more) {
    u32 side = me << 15;
    switch (STEP) {
    case 0x80:
        LIST_CURSOR[0] = 0; *(volatile u8 *)&LIST_CURSOR[1] = 0;
        e->target[3] = 0;
        if (!possible(me, how, type)) return 0;
        if (me) goto take;                                      // the computer takes the first
        say(text);
        return 0x7F;
    case 0x7F:
        open_list(me, -1, 0, 0);
        fill(me, how, type);
        return 0x7E;
    case 0x7E:
    take: {
        const Card *c = chosen();
        Card copy = *c;
        if (how == TO_HAND) {
            show_grave_card(me, KONAMI[number(c)]);
            grave_to_hand(me, number(&copy));
            return 0x7C;
        }
        command(side | (how == FROM_DECK ? 0x44 : 0xA0), copy.a & 0xFFFF, copy.a >> 16, 0);
        if (how == FROM_DECK) return 0x7D;
        special_summon(me, &copy, 1, 0x30);                     // like Monster Reborn
        return 0x7C;
    }
    case 0x7D: {
        Card copy = *chosen();
        special_summon(me, &copy, 1, 0);
        return 0x7C;
    }
    case 0x7C:
        LIST_CURSOR[0] = 0; *(volatile u8 *)&LIST_CURSOR[1] = 0;
        if (++e->target[3] >= most || !possible(me, how, type)) break;
        if (me) goto take;
        question(more);
        return 0x7B;
    case 0x7B:
        if (!ANSWER) break;
        say(text);
        return 0x7F;
    }
    if (how == FROM_DECK) command(side | 0x3F, 0, 0, 0);        // shuffle
    return 0;
}

static u32 arrival(Entry *e, u32 me, u32 type) {
    static const char destroy_one[] = "Select an opponent's monster to destroy.",
        spell_trap[] = "Select an opponent's Spell or Trap Card. (B: none)", spell_trap_2[] = "Select another Spell or Trap Card. (B: no more)",
        back[] = "Select a monster to return to the hand. (B: none)", back_2[] = "Select another monster. (B: no more)",
        card[] = "Select a card to return to the hand. (B: none)", card_2[] = "Select another card. (B: no more)",
        summon[] = "Select a monster to Special Summon.", again[] = "Special Summon another one?";
    u32 other = 1 - me;
    if (STEP == 0x60 && type != FIEND) return 0;                // `point` is done
    switch (type) {
    case AQUA:          return point(e, me, MONSTERS, 2, return_target, back, back_2);
    case FISH:          return point(e, me, MONSTERS | SPELLS_TRAPS, 2, return_target, card, card_2);
    case REPTILE:       return point(e, me, MONSTERS, 1, return_target, "Select a monster to return to the hand.", 0);
    case WINGED_BEAST:  return point(e, me, SPELLS_TRAPS, 2, return_target, spell_trap, spell_trap_2);
    case MACHINE:       return point(e, me, SPELLS_TRAPS, 2, destroy_target, spell_trap, spell_trap_2);
    case BEAST_WARRIOR: case ROCK:
                        return point(e, me, MONSTERS, 1, destroy_target, destroy_one, 0);
    case THUNDER:       return point(e, me, FACE_UP_MONSTERS, 1, destroy_target, "Select a face-up monster to destroy.", 0);
    case FIEND:
        if (STEP != 0x60) return point(e, me, MONSTERS, 1, destroy_target, destroy_one, 0);
        if (number(&ZONES(other)[e->target[0] >> 8]) != e->target[1]) {         // it is gone: half its original ATK
            u32 half = (STATS[e->target[1]] >> 9 & 511) * 5;
            if (half) damage(other, half);
        }
        return 0;
    case DINOSAUR:      return sweep(e, me, 1500);
    case SEA_SERPENT:   return sweep(e, me, 2000);
    case PYRO:          return damage(other, 1000), 0;
    case FAIRY:         return gain(me, 1500), 0;
    case BEAST: case DRAGON: case PLANT: case WARRIOR:
                        return choose(e, me, FROM_GRAVE, type, 1, summon, 0);
    case ZOMBIE:        return choose(e, me, FROM_GRAVE, ZOMBIE, 2, summon, again);
    case INSECT:        return choose(e, me, FROM_DECK, INSECT, 2, summon, again);
    case SPELLCASTER:   return choose(e, me, TO_HAND, SPELL, 2, "Select a Spell Card to add to your hand.", "Add another Spell Card to your hand?");
    }
    return 0;
}

u32 resolve(Entry *e) {
    u32 me = e->who & 1, zone = e->who >> 4 & 63, type = boss(&e->card);
    if (e->flags & 4) return 0;                                 // negated
    switch (e->who >> 10) {
    case 0x22: return arrival(e, me, type);
    case 0x17: return damage(1 - me, 500), 0;                   // won_battle
    case 0:                                                     // may_act; the command marks it as used
        command(me << 15 | 0x6F, zone, 0, 0);
        if (type == PLANT) {
            u32 n = others(me, PLANT, zone);
            if (n) gain(me, 500 * n);
        }
    }
    return 0;
}

// ---------------------------------------------------------------- what they do on the field

// Zone byte +0x0B bit 5 is the game's own mark "once per turn, not used yet" (Karate Man, Hayabusa Knight).
static u32 my_turn(u32 p) { return (TURN_FLAGS >> 1 & 1) == p; }
u32 may_act(u32 card, u32 p, u32 zone) {                        // 0 no, 1 yes, 2 not one of these
    u32 type = boss(&card);
    const u8 *z = ZONES(p)[zone].b;
    if (type != BEAST_WARRIOR && type != PLANT) return 2;
    return !p && my_turn(p) && !switched_off(z) && z[0xB] & 0x20 && (type != PLANT || others(p, PLANT, zone));
}

// Serpent King, zone byte +0x97: bits 2-5 monsters destroyed this turn, bit 6 which turn. Bit 7 belongs to convergence.s.
static u32 bites(u8 *zone) {
    u8 *b = zone + 0x97;
    if ((*b >> 6 & 1) != (TURN & 1)) *b = (*b & 0x83) | (TURN & 1) << 6;
    return *b >> 2 & 15;
}
void monster_destroyed(u32 p) {                                 // a monster of player p, by battle or an effect
    for (u32 z = 0; z < 5; z++) {
        u8 *zone = ZONES(1 - p)[z].b;
        if (face_up(1 - p, z) && boss(zone) == REPTILE && !switched_off(zone) && bites(zone) < 15) zone[0x97] += 4;
    }
}

static u32 own_bonus(u32 type, u32 p, u32 zone, u8 *z) {
    switch (type) {
    case AQUA:          return 300 * in_grave(p, 0, WATER);
    case PYRO: case ZOMBIE:
                        return 300 * in_grave(p, type, 0);
    case FISH:          return 400 * in_grave(p, FISH, 0);
    case SPELLCASTER:   return 300 * in_grave(p, SPELL, 0);
    case DRAGON:        return 300 * others(p, type, zone);
    case BEAST: case SEA_SERPENT:
                        return 400 * others(p, type, zone);
    case MACHINE:       return others(p, type, zone) ? 500 : 0;
    case BEAST_WARRIOR: return my_turn(p) && !(z[0xB] & 0x20) ? 500 : 0;
    case WINGED_BEAST:  return (TURN_FLAGS & 0x1E) == (3 << 2 | p << 1) ? 500 : 0;      // as Spirit of Flames
    case REPTILE:       return 500 * bites(z);
    }
    return 0;
}
u32 atk_bonus(const u8 *monster, u32 p, u32 zone) {             // +0 card number, +2 bits 0-4 its Type now
    u8 *z = ZONES(p)[zone].b;
    u32 type = boss(monster), now = monster[2] & 31, bonus = 0;
    if (type && !switched_off(z)) bonus = own_bonus(type, p, zone, z);
    if (now == FAIRY || now == INSECT) {
        int n = active(p, boss_ids[now]) - (type == now && !switched_off(z));
        if (n > 0) bonus += (now == FAIRY ? 500 : 300) * n;
    }
    return bonus;
}

// Player `loser` lost a monster by battle; as in crimson_avenger.s for Extinction Dragon Tyrant and Raijin.
void won_battle(u32 loser) {
    const u8 *battle = (const u8 *)0x0201AC00;
    u32 me = 1 - loser;
    const u8 *z = (const u8 *)0x0201AC20 + 0x98 * me;           // copy of the zone
    u32 type = boss(z), place = 2;
    monster_destroyed(loser);
    if ((type != DINOSAUR && type != THUNDER) || switched_off(z)) return;
    if (battle[8 + 12 * me] & 8) {                              // destroyed as well
        place = 3;
        if ((*(const u16 *)(battle + 8 + 12 * loser) >> 7 & 31) == FIEND && active(loser, 0x14B5) > 0) return;  // Dark Ruler Ha Des
    }
    u32 zone = my_turn(me) ? battle[1] >> 2 & 7 : battle[1] >> 5;
    queue_trigger(number(z) | zone << 16 | place << 21 | 0x17 << 25 | me << 31, 0);
}

// Titan of the Shattered World: the result of a battle is worked out, bit 3 = destroyed.
// Toon Kingdom, a Field Spell: for every Toon monster on both sides, ATK as well as DEF.
u32 field_bonus(const u8 *monster) {
    u32 card = number(monster);
    if (active_field() != TOON_KINGDOM) return 0;
    return KONAMI_IDS[card] == TOON_ALLIGATOR || is_toon(KONAMI_IDS[card]) ? 500 : 0;
}

void protect(u8 *battle) {
    for (u32 p = 0; p < 2; p++) {
        u8 *f = battle + 8 + 12 * p;
        u32 zone = my_turn(p) ? battle[1] >> 2 & 7 : battle[1] >> 5;
        if (f[0] & 8 && zone < 5 && boss(f + 2) == ROCK && !switched_off(ZONES(p)[zone].b) && others(p, ROCK, zone)) f[0] &= ~8;
    }
}

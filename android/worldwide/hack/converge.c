// Convergence Summoning for Worldwide Edition: 26 monsters and the 15 of the Two-Material Collection, summoned from the Fusion Deck by Tributing two face-up monsters of one Attribute or one Type.
// Included by wwe.c. The rules are those of the 2004 project (cards/systems/convergence.s, arrival.s, bosses/bosses.c); everything here was
// written anew for this game's routines and memory. Menu, list, cursor, Tribute, Special Summon and chain are the game's own.

enum { DRAGON = 1, ZOMBIE, FIEND, PYRO, SEA_SERPENT, ROCK, MACHINE, FISH, DINOSAUR, INSECT, BEAST, BEAST_WARRIOR, PLANT,
       AQUA, WARRIOR, WINGED_BEAST, FAIRY, SPELLCASTER, THUNDER, REPTILE, TRAP, SPELL };
enum { A_LIGHT = 1, A_DARK, A_WATER, A_FIRE, A_EARTH, A_WIND };
#define FIRST_CARD 1087                                             // card numbers 1087-1112, checked by make_wwe.py
#define CARDS 26
#define COLLECTION 1114                                             // 1114-1128, the Two-Material Collection: two monsters of its Attribute
#define COLLECTED 15
// The other added cards and three of the game's own; make_wwe.py checks the numbers.
enum { ARCANE_SUPPRESSION = 1129, CRIMSON_AVENGER, ABYSSAL_COLLECTOR, LAST_LIGHT, SERVANT_LORD, RITUAL_CALLING, SACRIFICIAL_OFFERING, RITUAL_RECOVERY, THOUSAND_EYES, GRAVEYARD_REBIRTH,
       CHAOS_MAGICIAN = 1160, DEDICATION, MAGICIANS_CIRCLE, SKILLED, DARK_CIRCLE,     // magician.c
       DRAGON_SPIRIT, ANCIENT_RULES, WHITE_STONE, KAISER, KAIBAMAN,                                 // kaiba.c
       BLACK_METAL, WYVERN, RED_SPIRIT, INFERNO, DARKNESS,                                          // joey.c
       QUEEN, HUNTING, ICARUS, CHANNELER, SIGN, DANCER, FEATHERS, FEATHER_REST,                                // mai.c
       TOON_MAGICIAN, CONTENTS, COMIC_HAND,                          // toons.c
       REACTOR, GUARDIAN, CHANT, CROSSING, TRUE_SUN,                                           // marik.c
       MASTERY, SENTENCE, SANCTUARY, CURSE, BANISHMENT, MALICE,                               // bakura.c
       DARK_METAL, CAPTAIN, BOUNDER, LUSTER, LUSTER_2, LORD_D, CAVE, BEHEMOTH, SPEAR, FLUTE, WAR_MAGE, COMMANDER, ENVOY, LADY, REAPER,            // nameless.c
       H_AVIAN, H_BURST, H_CLAY, H_SPARK, H_BUBBLE, H_WILD, H_BLADE, H_WOODSMAN, H_STRATOS, H_SHADE, WINGED, WROUGHT, EMERGENCY, RECOVERY, MIRACLE, REINFORCE, SKYSCRAPER, JUSTICE, SIGNAL,
       H_FLAME, H_THUNDER, H_STEAM, H_RAMPART, H_WILD_WING, H_WILDEDGE, H_TEMPEST, H_ELECTRUM, H_SHINING, H_SHAMAN,        // heroes.c
       BOARD = 68, LETTER_I = 364, LETTER_L, LETTER_N, LETTER_A, NECROFEAR = 503,
       SLIME_TOKEN = 1086,
       BONE_MOUSE = 840, CLOWN_ZOMBIE = 859, SKULL_SERVANT = 1075 };

typedef struct { u16 card, who; u8 flags, _5; u16 p6, p8; u8 count, _B; u16 target[4]; } Entry;     // of the chain; who: bit 0 player, 4-9 zone, 10-15 kind
typedef struct { u16 card; u8 kind, _3; int atk, def; } Monster;    // as it is now; kind: bits 0-4 Type, 5-7 Attribute

#define STATS ((const u32 *)0x08C00000)                             // where added_cards.py lays the stats; checked by make_wwe.py
#define ZONE(p, z) ((volatile u8 *)(0x0201900C + 0xD64 * (p) + 0x94 * (z)))
#define PILE(p, o) ((volatile u32 *)(0x02018FE4 + 0xD64 * (p) + (o)))
enum { IN_HAND = 0x684, DECK = 0x7C4, GRAVE = 0x904, FUSION = 0xA44 }; // piles, 4 bytes a card
enum { N_HAND = 2, N_DECK = 3, N_GRAVE = 4, N_FUSION = 5 };         // their counts
#define DUEL(o, t) (*(volatile t *)(0x02018FE0 + (o)))
#define TURN DUEL(0x1B10, u16)
#define PHASE DUEL(0x1B12, u8)                                      // bit 1 player, bits 2-4: 2 Main 1, 3 Battle, 4 Main 2
#define MENU DUEL(0x1B2C, u8)                                       // bit 0 open, bit 1 an action is running
#define MENU_STEP DUEL(0x1B30, u16)                                 // bits 2-9
#define LIST ((volatile u32 *)0x0201D51C)
#define LIST_AT (*(volatile u16 *)0x0201D516)                       // + bits 0-1 of the byte before
#define LIST_LINE (*(volatile u8 *)0x0201D515)
#define LIST_KIND ((volatile u16 *)0x0201D71C)
#define LIST_COUNT (*(volatile u16 *)0x0201D81C)
#define CURSOR ((volatile u32 *)0x0201D4D4)                         // player, row, zone
#define ANSWER (*(volatile u16 *)0x0201AB74)
#define STEP (*(volatile u8 *)0x02017B20)                           // of the effect being carried out, 0x80 at first
#define BATTLE ((volatile u8 *)0x02018150)
#define COMMAND (*(volatile u16 *)0x020182C0)

F(field_spell_now, 0x12A14, u32, void);                              // its ID, 0 without one
F(monster_now, 0x140F8, void, u32, u32, Monster *);
F(may_summon, 0x53C70, u32, u32);
F(free_zones, 0x11F4C, int, u32);
F(active, 0x11A54, int, u32, u32);
F(no_special, 0x10D64, u32, u32);                                   // a card that cannot be Special Summoned by such effects
F(may_revive, 0x50B90, u32, u32, u32);                              // player, place in the Graveyard
F(open_list, 0x3334C, void, u32, int, u32, u32);
F(show_message, 0x72FF4, void, u32, u32, u32, const char *);
F(with_answer, 0x7305C, void, u32, u32, u32);
F(move_cursor, 0x6164C, u32, u32);
F(may_point_at, 0x6101C, u32, u32, u32, u32, u32);
F(mark_zone, 0x73F60, void, u32, u32, u32);
F(tribute, 0x216AC, void, u32, u32);
F(queue_trigger, 0x272BC, void, u32, u32);
F(show_grave_card, 0x22C0C, u32, u32, u32);
F(grave_to_hand, 0x22ED8, void, u32, u32);
F(show_deck_card, 0x22DC4, u32, u32, u32);
F(draw_cards, 0x23098, void, u32, u32);
F(discard, 0x2A47C, void, u32, u32, u32, u32);                      // the player chooses, the computer too
F(game_target, 0x6640C, u32, u32, u16 *);
F(game_activable, 0x3539C, u32, Entry *, u32, u32);
F(game_try_spell, 0x6B6DC, u32, u32);
F(gain, 0x23038, void, u32, u32);
F(damage, 0x22F18, void, u32, u32);
F(destroy, 0x385A8, u32, u32, u32);
F(after_destroy, 0x537B4, void, u32, u32, u32);
F(destroy_target, 0x3A5A0, u32, Entry *, u32);
F(return_target, 0x3A6BC, u32, Entry *, u32);
F(game_idle, 0x4F3D8, u32, void);
F(game_arrived, 0x4F328, u32, u32, u32, u32, u32);
F(game_actions, 0x578FC, u32, void);
F(game_fusion_gate, 0x56CD8, void, void);
F(game_new_turn, 0x16898, void, void);
F(game_battle, 0x249E8, void, u32, u32);
F(game_destroyed, 0x53724, void, u32, u32);
F(game_may_act, 0x57108, u32, u32, u32, u32);
F(game_list_for, 0x50C88, int, u32, u32, u32, u32);

typedef struct {
    u32 entry, arrived_card;                                        // the card taken out of the Fusion Deck; the monster whose Arrival Effect is due
    u16 turn, card; u8 used, chosen, coming, arrived, phase, computer, zone[2];  // used: one bit a player; arrived: 1 + player + 2 * zone
    u8 bites[2][5];
    u16 guard_turn[2], guard_card[2];                               // Radiant Aegis Knight: until the end of the next turn only it can be attacked
    u8 guard_zone[2];
    u16 collected;                                                  // Abyssal Collector: one bit a zone, used this turn
    u8 acting, ritual;                                              // 1 + the player whose effect is being carried out; whose Ritual Summon is under way
    u8 paid;                                                        // the cost of a summon out of the menu is paid, the monster still to come
} Convergence;
#define cv ((volatile Convergence *)0x0202E0C0)
_Static_assert(sizeof(Room) <= 0xC0 && sizeof(Convergence) <= 0x40, "size");

static u32 number_of(u32 word) { return word & 0x7FF; }
static u32 word_at(u32 p, u32 z) { return *(volatile u32 *)ZONE(p, z); }
static u32 face_up(u32 p, u32 z) { return word_at(p, z) & 0xFFF && ZONE(p, z)[6] & 2; }
static u32 switched_off(u32 p, u32 z) { return ZONE(p, z)[0x91] & 8; }
static u32 is_collected(u32 word) { return number_of(word) - COLLECTION < COLLECTED; }
static u32 is_ours(u32 word) { return number_of(word) - FIRST_CARD < CARDS || is_collected(word); }
static u32 attribute_of(u32 word) { return STATS[number_of(word)] >> 29; }
static u32 stands(u32 p, u32 z, u32 number) { return face_up(p, z) && number_of(word_at(p, z)) == number && !switched_off(p, z); }
static u32 boss_of(u32 word) { u32 i = number_of(word) - FIRST_CARD; return i >= 6 && i < CARDS ? i - 5 : 0; }     // the Type it is the boss of, or 0: the first six cards and the Collection go by Attribute
static u32 my_turn(u32 p) { return (PHASE >> 1 & 1) == p; }
static u32 phase_now(void) { return PHASE >> 2 & 7; }
static void message(const char *text) { show_message(0x206, 0x712, 0xB, text); }
static void ask(const char *text) { message(text); with_answer(1, 0, 0); }
static void send(u32 p, u32 what, u32 card) { order(p << 15 | what, card & 0xFFFF, card >> 16, 0); }
u32 destroy_card(u32 p, u32 z);
// Places the game's own cursor may stand on: one bit per kind of card, << 16 for player 1.
#define TOP_OF_DECK(p, i) (PILE(p, DECK)[i])
enum { MONSTERS = 0xF0, SPELLS_TRAPS = 0x0E, FACE_UP_MONSTERS = 0xE0, FACE_UP_CARDS = 0xEC };
#define MUST 0x80000000                                             // the effect is not optional: the computer hits its own side if there is nothing else; and it chooses well
static u32 point(Entry *e, u32 me, u32 places, u32 most, u32 (*act)(Entry *, u32), const char *first, const char *second);
// ---- marik.c, further below ----
typedef struct {
    u32 entry;
    u16 turn, sum[2], born[2], born_card, metal;                    // sum: original ATK and DEF of what was Tributed for the God; born: what Ra has from it (Ancient Chant); metal: Slime Tokens with 3000 DEF, one bit a zone
    u16 extra[2], slimed[2], crossed[2], guarded[2], called[2], walled[2];                         // the turn + 1 of each effect
    u8 locked[2], only[2], acts[2], hurt[2], fallen[2], stood[2], suns[2], by_god, doing, who, guard_from, guard_zone;       // only: what is left is a Tribute Summon; doing: a step of sun_step
} Marik;
#define ml ((volatile Marik *)0x0202DEA0)                          // behind toons.c's
_Static_assert(sizeof(Marik) <= 0x60, "gods.c begins there");
u32 god_allowed(u32 p);
static u32 only_tributes(u32 p, u32 card), spent(u32 p, u32 card), chant_in_grave(u32 p), sun_wanted(u32 what, u32 card), reactor_ready(u32 p, u32 z), marik_idle(void), marik_plan(void), marik_spell(void);
static void offered(u32 p, u32 z), sun_bonus(u32 p, u32 z, Monster *m), sun_order(u32 what, u32 n), sun_arrival(u32 p, u32 z, u32 word, u32 how), counts_act(Entry *e), marik_plays(u32 what);
static int sun_worth(u32 word);
// ---- bakura.c, further below ----
typedef struct {
    u32 entry;
    u16 turn, mastered[2], below[2], doomed[2], cursed[2], avenged[2], used[2][2], returned[2][2];        // the turn + 1 of each effect
    u16 fallen[2], came, spared;                                    // Curse Necrofear, destroyed by the opponent in this turn; the Fiend a Dark Spirit has brought; messages an effect would have destroyed, one bit a zone
    u8 spelled[2], eights[2], there[2][2], masteries[2], sent[2], heard[2], back, passing;                 // what lay there at the last look; sent: Masteries of this turn; passing: cards on their way through the Graveyard
    u8 due, letter, doing, who, stage, heads;                       // due: 1 + player whose message comes; letter: which, + 1; stage: of attack_declared
} Bakura;
#define bk ((volatile Bakura *)0x0202D500)                          // free: events.h's More ends before it, recipes.c begins at 0x0202D600
_Static_assert(sizeof(Bakura) <= 0x100, "recipes.c begins there");
u32 message_at(u32 p, u32 z);
// ---- nameless.c, further below ----
typedef struct {
    u32 paid;                                                       // the LIGHT monster for the Envoy, until the DARK one is chosen
    u16 came[2], called[2], struck[2], heads[2];                    // the turn + 1: Darkness Metal Dragon for a Dragon, his effect; the Envoy's effect or second attack; a Twin-Headed Behemoth fell
    u16 small[2][5], fought[2], bounce, bouncer, hits, reaped;      // small: the Behemoth there came back; fought: the two of the last battle; bounce: Reflect Bounder's damage to come; reaped: Spirit Reapers that were a target
    u8 risen[2], ring[2], owner, at, drains, duel, rises, tunes; u16 outlived[2][5];    // outlived: the turn + 1 in which the Spirit Reaper there outlived a battle; risen: once per duel; ring: the zones of `fought`; drains, duel, rises: 1 + player
} Nameless;
#define nl ((volatile Nameless *)0x0202D5A0)                        // behind bakura.c's
u32 no_target(u32 p, u32 z);
static u32 called_nameless(u32 me, u32 word, u32 what, u32 from_grave, u32 i), no_summon(u32 p, u32 word), nameless_action(u32 card), nameless_acts(u32 n, u32 p, u32 z), nameless_plan(void), nameless_plays(u32 what), envoy_wanted(u32 what, u32 card);
static u32 nameless_idle(void), nameless_spell(void), lord_there(void), nameless_actions(u32 r), aimed(Entry *e), aims_at(Entry *e, u32 number), head_loses(u32 p, u32 z), behind_captain(u32 p, u32 z), other_target(u32 r, u32 z, u16 *to);
static void nameless_arrival(u32 p, u32 z, u32 word, u32 how), nameless_order(u32 what), nameless_fights(void), envoy_wins(u32 me, u32 card, u32 z), head_falls(u32 word);
static u32 bakura_wanted(u32 me, u32 what, u32 place, u32 card), bakura_idle(void), bakura_plan(void), bakura_spell(void), bakura_actions(u32 r), curse_action(void), letters_hide(u32 p, u32 *kept);
static u32 any_of_hand(u32 p, u32 c), board_worth(u32 word), hand_worth(u32 word), banishment_worth(void), letters_as_monsters(void);
static void bakura_plays(u32 what), curse_falls(u32 p, u32 word), heard(Entry *e), below_begins(u32 p);
u32 grave_menu(void);
// ---- heroes.c, further below ----
#define OUTS 30
typedef struct {
    u16 used[2][10], once[2][5], safe[2], fell[2], out[OUTS];       // used: Fusion Materials of this duel, by number; the turn + 1: a HERO's own effect; Winged Kuriboh fell; a monster fell in battle; out: removed from play, bit 12: whose
    u16 cut_turn, prize, rise; u8 useds[2], shaded[2], storm[2], outs, cut, edge, rising, howls, acting;     // cut: whom Wildedge attacked in this turn; prize: ATK of what fell; shaded: Necroshades of each Graveyard that have paid; storm: zones that Tempest protects
} Heroes;                                                           // rising: 1 + player + 2 * zone, `rise` more ATK in this battle; howls: 1 + player whose Wroughtweiler fell; acting: the zone of the one that acts
#define hr ((volatile Heroes *)0x0202DD50)                          // free: Held of progress.h ends before it, mai.c begins at 0x0202DE00
_Static_assert(sizeof(Heroes) <= 0xB0, "mai.c begins there");
static u32 is_hero(u32 word), is_hero_fusion(u32 word), hero_materials(u32 p, u32 card, u32 from, u16 *to), hero_begins(u32 p, u32 card, u16 *to), hero_pays(u32 p, u32 card, u32 z), hero_matches(u32 p, u32 card, u32 chosen), hero_wanted(u32 me, u32 what, u32 card);
static u32 hero_acts(u32 n, u32 p, u32 z), acts_now(u32 n), hero_actions(u32 r), rises_by(u32 p, u32 z, u32 d), hero_bonus(u32 p, u32 z), wild_hides(Entry *e, u32 *kept), hero_idle(void), hero_plan(void), hero_plays(u32 what), hero_spell(void), hero_target(u32 r, u32 z, u16 *to);
static u32 shade_ready(u32 p, u32 word), shade_summons(u32 p, u32 word), bubble_action(void);
static void hero_order(u32 what, u32 a), hero_battle(void), hero_wins(u32 me, u32 card, u32 z), hero_falls(u32 word, u32 in_battle), hero_arrival(u32 p, u32 z, u32 word, u32 how);
static int hero_worth(u32 word);
static const char *hero_text(u32 card);
#include "gods.c"
static u32 kind_now(u32 p, u32 z) { Monster m; if (!face_up(p, z) || message_at(p, z)) return 0; if (is_god(word_at(p, z))) return DIVINE; monster_now(p, z, &m); return m.kind; }

// ---- themed.c, further below ----
typedef struct {
    u16 power[2][5];                                                // Power Bond: the monster there has its original ATK twice: the card | 0x8000
    u16 owed[2];                                                    // and what it costs in the End Phase
    u8 bonding, coming, tributed, golem;                            // each 1 + player; golem: attacks, until its battle is over
    u8 golem_zone, fought;
    u16 plan_turn; u8 plans;                                        // ai.c
    u8 counters[2][5], pending[2][5];                               // magician.c: Spell Counters; those to come when the chain is over. pictures.c reads the first
    u16 skilled[2][5], fresh[2][5];                                 // the card the counters lie on; Dark Magician of Chaos, summoned in this turn
    u16 fresh_turn, looked[2], banished[2];                         // Dark Magical Circle: the turn of each effect + 1
    u16 omen; u8 stones[2], sea, calling;                           // kaiba.c: the Battle Phase looked at; White Stones in each Graveyard; Kaiser Sea Horse in the menu; the Spirit calls the dragon
    u16 scorched[2], struck[2], wyvern; u8 metal_grave[2], metals;  // joey.c: the turn + 1 of Inferno Fire Blast, of the Dragon's attack, of the Wyvern; Black Metal Dragons in each Graveyard and on the field
} Themed;
#define td ((volatile Themed *)0x0202DF80)
static void magician_arrival(u32 p, u32 z, u32 word, u32 how), magician_order(u32 what, u32 a);
static u32 magician_idle(void), magician_spell(void), skilled_ready(u32 p, u32 z), skilled_plan(void), is_mage(u32 word), any_card(u32 p);
static u32 kaiba_idle(void), kaiba_plan(void), double_for(u32 p, u32 word), calls_dragon(u32 p, u32 z);
static void kaiba_arrival(u32 p, u32 z, u32 word, u32 how), double_summon(u32 p, u32 i), summon_kaibaman(void);
static u32 joey_idle(void), joey_plan(void), joey_actions(u32 r), metal_acts(u32 p), metal_bonus(u32 p, u32 z), darkness_bonus(u32 p, u32 z), darkness_leaves(u32 p), dragon_zone(u32 p), scorched(u32 p, u32 z);
static u32 red_wanted(u32 me, u32 what, u32 place, u32 card), darkness_action(void), blast_wanted(void);
static void play_spirit(void), joey_order(u32 what);
static u32 mai_idle(void), mai_plan(void), mai_spell(void), mai_answers(Entry *e), mai_actions(u32 r), mai_acts(u32 n, u32 p, u32 z), mai_wanted(u32 me, u32 what, u32 place, u32 card), icarus_worth(void);
static u32 heavy(u32 p, u32 z), shield_bonus(u32 p, u32 z), silenced(Entry *e), field_on(u32 number), searching(void);
static int harpie_worth(u32 word);
enum { MERMAID = 611 };
u32 toon_world(u32 p);
static u32 toon_wanted(u32 me, u32 what, u32 card), toon_at(u32 p, u32 z), toon_stays(u32 p, u32 z), toon_ready(u32 p, u32 z), toons_spell(void), toons_plan(void), toons_idle(void), toons_hide(u32 *kept);
static int toon_worth(u32 word);
static void toon_fights(void);
static void mai_plays(u32 what), mai_arrival(u32 p, u32 z, u32 word, u32 how);
static u32 cyber_ready(u32 p);
static u32 cyber_leaves(u32 p);
static u32 cyber_action(void);
static void themed_arrival(u32 p, u32 z, u32 how);
static u32 themed_idle(void);
static u32 themed_bonus(u32 p, u32 z);
static int bond_list(u32 p);
static u32 wasted(u32 card);
static u32 ai_waits(void), ai_plans(void), way_of_attack(u32 r, u32 z, u16 *to), only_dragons(u32 card), keeps_dragon(u32 z);
static int strongest(u32 p);
#define NEWEST_IN_GRAVE(p) (SIDE(p, N_GRAVE, u8) - 1)
// ---------------------------------------------------------------- the summon

static u32 fits(u32 card, u32 kind) {                               // may a monster of this kind be Tributed for it?
    u32 type = boss_of(card);
    return kind && (type ? (kind & 31) == type : kind >> 5 == attribute_of(card));
}
static u32 allowed(u32 p) {
    return !(cv->used >> p & 1) && (u16)may_summon(p) && active(0, 0x58A) <= 0 && active(1, 0x58A) <= 0;     // Mask of Restrict: no Tributes
}
static u32 converges(u32 word) { return is_ours(word) || is_hero_fusion(word); }
static u32 in_fusion_deck(u32 p) {
    for (u32 i = 0; i < SIDE(p, N_FUSION, u8); i++) if (converges(PILE(p, FUSION)[i])) return 1;
    return 0;
}
static u32 fill_with_ours(u32 p) {
    u32 n = 0;
    for (u32 i = 0; i < SIDE(p, N_FUSION, u8); i++) {
        u32 c = PILE(p, FUSION)[i];
        if (converges(c)) LIST_KIND[n] = 8, LIST[n++] = c;
    }
    return LIST_COUNT = n;
}
static u32 chosen_card(void) { return LIST[LIST_AT + (LIST_LINE & 3)]; }

// Which actions the menu of the place under the cursor has. Bit 10: Fusion.
#define HAND_ROW 11
#define ATTACK 0x80
#define FUSION_ROW 12
u32 menu_actions(void) {
    u32 r = game_actions();
    if (CURSOR[1] == FUSION_ROW && !CURSOR[0] && my_turn(0) && (phase_now() == 2 || phase_now() == 4) && in_fusion_deck(0)) r |= 1 << 10 | 1;
    if (CURSOR[1] == HAND_ROW && !CURSOR[0] && number_of(card_here()) == CYBER_DRAGON && cyber_ready(0)) r |= 0x801;       // Special Summon
    if (CURSOR[1] == HAND_ROW && !CURSOR[0] && is_god(card_here())) r = (r & ~0x30) | (god_ready(0) ? 0x21 : 0);        // Summon, never Set
    if (CURSOR[1] == HAND_ROW && !CURSOR[0] && !(r & 0x20) && double_for(0, card_here())) r |= 0x21;       // Kaiser Sea Horse is enough
    if (CURSOR[1] == HAND_ROW && !CURSOR[0] && ml->locked[0] && !is_god(card_here())) r &= ~0x20;                       // Reactor Slime: it can still be Set
    if (phase_now() == 3 && !CURSOR[0] && !CURSOR[1] && gd->tired >> CURSOR[2] & 1) r &= ~ATTACK;
    return CURSOR[0] ? r : hero_actions(nameless_actions(bakura_actions(mai_actions(joey_actions(r)))));
}
static u32 matches(u32 p) {                                         // exactly two, still face-up, both of what the card asks for
    u32 n = 0;
    if (is_hero_fusion(cv->card)) return hero_matches(p, cv->card, cv->chosen);
    for (u32 z = 0; z < 5; z++)
        if (cv->chosen >> z & 1) { if (!fits(cv->card, kind_now(p, z))) return 0; n++; }
    return n == 2;
}
static void take_out(u32 p) { send(p, 0xDC, cv->entry); }
static void summon(u32 p) {
    u32 c = cv->entry;
    cv->used |= 1 << p; cv->coming = 1 + p;
    if (!p) count(C_CONVERGED);
    special_summon(p, &c, 1, 1);
}
// The action Fusion of the menu, called every frame until bit 1 of MENU is gone. Nothing in the duel changes before the answer in step 4.
void fusion_action(void) {
    u32 row = DUEL(0x1B33, u8) >> 2 | (DUEL(0x1B34, u8) & 1) << 6;
    if (row == 14) { if (!(MENU_STEP >> 2 & 0xFF) && grave_menu()) below_begins(0); MENU = MENU & ~2; return; }         // Activate, on the Graveyard: Dark Spirit's Mastery
    if (row != FUSION_ROW) { game_fusion_gate(); return; }
    switch (MENU_STEP >> 2 & 0xFF) {
    case 0:
        if (cv->used & 1) message("You have already Convergence Summoned this turn.");
        else if (!allowed(0)) message("You cannot Convergence Summon now.");
        else { message("Select a Convergence Monster to Special Summon."); break; }
        sound(3);
        goto finish;
    case 1:
        open_list(0, -1, 0, 0);
        fill_with_ours(0);
        break;
    case 2: {
        u32 c = chosen_card();
        static const char one[6][44] = {"Tribute 2 face-up LIGHT monsters.", "Tribute 2 face-up DARK monsters.", "Tribute 2 face-up WATER monsters.",
                                        "Tribute 2 face-up FIRE monsters.", "Tribute 2 face-up EARTH monsters.", "Tribute 2 face-up WIND monsters."};
        if (!converges(c)) goto finish;
        cv->entry = c; cv->card = number_of(c); cv->chosen = 0;
        message(is_hero_fusion(c) ? hero_text(c) : boss_of(c) ? "Tribute 2 face-up monsters of its Type. (B: stop)" : one[attribute_of(cv->card) - 1]);
        break;
    }
    case 3: {
        for (u32 z = 0; z < 5; z++) if (cv->chosen >> z & 1) mark_zone(z << 8, z << 8, 312);
        if (KEYS_NEW & B) { sound(2); goto finish; }
        if (!move_cursor(0xF0)) return;
        u32 z = CURSOR[2];
        if (CURSOR[0] || CURSOR[1] || !(is_hero_fusion(cv->card) ? hero_pays(0, cv->card, z) : fits(cv->card, kind_now(0, z)))) { sound(3); return; }
        cv->chosen ^= 1 << z;
        sound(1);
        if (!matches(0)) return;
        ask("Tribute these monsters and Convergence Summon?");
        break;
    }
    case 4:
        if (!ANSWER || !matches(0)) { cv->chosen = 0; MENU_STEP = MENU_STEP - 4; return; }
        cv->paid = 1;
        for (u32 z = 0; z < 5; z++) if (cv->chosen >> z & 1) tribute(0, z);
        break;
    case 5: take_out(0); break;
    case 6: summon(0); break;
    default:
    finish:
        MENU = MENU & ~2;
        return;
    }
    MENU_STEP = MENU_STEP + 4;
}

// Every summon in the game, when the monster is there and before anybody may answer it.
static void counted_arrival(u32 p, u32 how, u32 card);
u32 arrived(u32 a, u32 b, u32 where, u32 d) {
    u32 p = *(volatile u8 *)0x0201CC90 & 1, z = *(volatile u8 *)0x0201CC90 >> 1 & 31;
    if (cv->coming == 1 + p && z < 5 && is_ours(word_at(p, z))) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word_at(p, z) & 0xFFF;
    if (!cv->coming && z < 5 && number_of(word_at(p, z)) == CLOWN_ZOMBIE && b == 5) cv->arrived = 1 + p + 2 * z, cv->arrived_card = word_at(p, z) & 0xFFF;     // Normal Summoned
    counted_arrival(p, b, z < 5 ? number_of(word_at(p, z)) : 0);
    if (cv->ritual) {                                               // Thousand-Eyes Offering
        if (z < 5 && cv->ritual == 1 + p && (STATS[number_of(word_at(p, z))] >> 18 & 3) == 3)
            for (u32 i = 5; i < 10; i++) if (stands(p, i, THOUSAND_EYES)) queue_trigger((word_at(p, i) & 0xFFF) | i << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0);
        cv->ritual = 0;
    }
    cv->coming = 0;
    themed_arrival(p, z, b);
    if (god_arrived(p, z, b)) return 0;                             // the Normal Summon of a God: nothing can be activated, nothing negates it
    return game_arrived(a, b, where, d);
}

// ---- the computer ----

// At the start of its Main Phases, before it does anything itself: is there a summon that makes its side stronger?
static u32 computer_plans(void) {
    int best = 0;
    Monster m[5];
    if (!allowed(1)) return 0;
    for (u32 z = 0; z < 5; z++) if (face_up(1, z)) monster_now(1, z, &m[z]); else m[z].kind = 0;
    for (u32 i = 0; i < SIDE(1, N_FUSION, u8); i++) {
        u32 c = PILE(1, FUSION)[i];
        if (!is_ours(c)) continue;
        int atk = (STATS[number_of(c)] >> 9 & 511) * 10;
        for (u32 x = 0; x < 5; x++) for (u32 y = x + 1; y < 5; y++) {
            if (!fits(c, m[x].kind) || !fits(c, m[y].kind) || is_ours(m[x].card) || is_ours(m[y].card)) continue;
            int high = m[x].atk > m[y].atk ? m[x].atk : m[y].atk, low = m[x].atk + m[y].atk - high, worth = atk - low / 2;
            if (high < atk && worth > best) best = worth, cv->entry = c, cv->card = number_of(c), cv->zone[0] = x, cv->zone[1] = y;
        }
    }
    return best > 0;
}
static u32 holds(u32 p, u32 number);
static u32 computer(void) {                                         // -> 1 while it is at it
    if (!cv->computer) {
        u32 phase = PHASE & 0x1E, changed = phase != cv->phase;
        cv->phase = phase;
        if (changed && my_turn(1) && phase_now() == 2 && ai_waits()) { cv->phase = 0xFF; return 0; }
        if (!changed || !my_turn(1) || (phase_now() != 2 && phase_now() != 4)) return 0;
        { u32 a = ai_plans(); if (a) { cv->phase = 0xFF; return a & 1; } }     // and then once more
        if (cyber_ready(1)) cv->computer = 30;
        else if (obelisk_plan() || ra_plan()) cv->computer = 20;
        else if (god_plan()) cv->computer = 10;
        else if (skilled_plan()) cv->computer = 40;
        else if ((cv->computer = kaiba_plan())) ;
        else if ((cv->computer = joey_plan())) ;
        else if ((cv->computer = mai_plan())) ;
        else if ((cv->computer = nameless_plan())) ;
        else if ((cv->computer = hero_plan())) ;
        else if (in_fusion_deck(1) && computer_plans()) cv->computer = 1;
        else return 0;
    }
    switch (cv->computer++) {
    case 1: tribute(1, cv->zone[0]); return 1;
    case 2: tribute(1, cv->zone[1]); return 1;
    case 3: take_out(1); return 1;
    case 4: summon(1); return 1;
    case 10: ml->sum[0] = ml->sum[1] = 0;                           // fall through
    case 11: case 12: offered(1, gd->zone[cv->computer - 11]); tribute(1, gd->zone[cv->computer - 11]); return 1;
    case 13: god_comes(1, cv->card); return 1;
    case 30: cv->entry = cyber_leaves(1); return 1;
    case 31: { u32 c = cv->entry; if (c) special_summon(1, &c, 1, 1); cv->computer = 0; cv->phase = 0xFF; return 1; }      // then the phase's other plans
    case 40: tribute(1, cv->zone[0]); return 1;
    case 41: queue_trigger(cv->entry | cv->zone[0] << 16 | 3 << 21 | 0x22 << 25 | 1u << 31, 0); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 45: td->calling = 3; queue_trigger(cv->entry | cv->zone[0] << 16 | 2 << 21 | 0x22 << 25 | 1u << 31, 0); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 60: tribute(1, dragon_zone(1)); return 1;
    case 61: cv->entry = darkness_leaves(1); return 1;
    case 62: { u32 c = cv->entry; if (c) special_summon(1, &c, 1, 1); cv->computer = 0; cv->phase = 0xFF; return 1; }
    case 65: play_spirit(); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 66: queue_trigger((PILE(1, IN_HAND)[holds(1, BLACK_METAL) - 1] & 0xFFF) | 3 << 21 | 0x22 << 25 | 1u << 31, 0); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 70: case 71: case 72: case 82: mai_plays(cv->computer - 1); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 75: case 76: marik_plays(cv->computer - 1); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 77: case 78: case 79: case 80: case 81: bakura_plays(cv->computer - 1); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 83: case 84: case 85: case 86: case 87: case 88: case 89: case 90: cv->computer = nameless_plays(cv->computer - 1); return 1;
    case 91: case 92: case 93: case 94: case 95: case 96: cv->computer = hero_plays(cv->computer - 1); return 1;
    case 73: { u32 i = holds(1, MERMAID), c = i ? PILE(1, IN_HAND)[i - 1] : 0; if (c) send(1, 0xC2, c); cv->entry = c; return 1; }
    case 74: { u32 c = cv->entry; if (c) special_summon(1, &c, 1, 1); cv->computer = 0; cv->phase = 0xFF; return 1; }
    case 51: summon_kaibaman(); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 50: double_summon(1, cv->entry); cv->computer = 0; cv->phase = 0xFF; return 1;
    case 20: queue_trigger((word_at(1, gd->hit.z) & 0xFFF) | gd->hit.z << 16 | 2 << 21 | 0x22 << 25 | 1u << 31, 0); return 1;
    }
    return cv->computer = 0;
}

// The duel's main loop: nothing is being carried out and nobody has an answer left. An Arrival Effect is queued only now, so that the
// opponent could answer the summon itself first. -> 1 = busy
F(game_triggers, 0x28CF4, u32, void);
static u32 half_done(void) {                                        // the cost of a summon is paid and the monster still to come. Whatever the game began now would take back the menu's action, and the monster would never come
    if (cv->paid && !(MENU & 2)) cv->paid = 0;
    return cv->paid || cv->computer;                                // the computer's cost and its monster: the same
}
u32 triggers(void) { return half_done() ? 0 : game_triggers(); }    // the effect of a Tribute, Sangan's perhaps, waits as well
u32 idle(void) {
    if (half_done()) return MENU & 2 ? 0 : computer();                                      // no answer to the Tribute; the game asks when the monster is there
    u32 r = game_idle();
    if ((u16)r) return r;
    if (cv->turn != TURN) {
        if (!TURN) { for (u32 i = 0; i < 0x80 + sizeof *td; i++) ((volatile u8 *)gd)[i] = 0; for (u32 i = 0; i < sizeof *nl; i++) ((volatile u8 *)nl)[i] = 0; for (u32 i = 0; i < sizeof *hr; i++) ((volatile u8 *)hr)[i] = 0; }
        gd->tired = 0; cv->turn = TURN; cv->used = cv->coming = cv->arrived = cv->computer = cv->ritual = 0; cv->collected = 0; cv->phase = 0xFF;
        for (u32 i = 0; i < 10; i++) cv->bites[0][i] = 0;
        for (u32 i = 0; i < 2; i++) if ((u16)(TURN - cv->guard_turn[i]) > 1) cv->guard_card[i] = 0;
    }
    if (MENU & 2) return 0;
    if (cv->arrived) {
        u32 p = (cv->arrived - 1) & 1, z = (cv->arrived - 1) >> 1;
        cv->arrived = 0;
        if (face_up(p, z) && (word_at(p, z) & 0xFFF) == cv->arrived_card) {
            queue_trigger(cv->arrived_card | z << 16 | 2 << 21 | 0x22 << 25 | p << 31, 0);
            return 1;
        }
    }
    if (god_idle() || themed_idle() || magician_idle() || kaiba_idle() || joey_idle() || mai_idle() || toons_idle() || marik_idle() || bakura_idle() || nameless_idle() || hero_idle()) return 1;
    return computer();
}

// Cyber-Stein and Summoner of Illusions: "1 Fusion Monster". A Convergence Monster is not one.
int list_for(u32 p, u32 id, u32 x, u32 y) {
    if (id == card_id(POWER_BOND)) return bond_list(p & 1);
    int r = game_list_for(p, id, x, y);
    if (id != 0x1A3 && id != 0x5E8) return r;
    u32 n = 0;
    for (u32 i = 0; i < LIST_COUNT; i++) if (!converges(LIST[i])) LIST[n] = LIST[i], LIST_KIND[n++] = LIST_KIND[i];
    return LIST_COUNT = n;
}
// ... and with nothing else in the Fusion Deck Cyber-Stein must not take Life Points for nothing. In the effect table as its condition.
F(game_stein, 0x35C38, u32, Entry *, u32, u32);
u32 stein(Entry *e, u32 a, u32 b) {
    u32 p = e->who & 1;
    for (u32 i = 0; i < SIDE(p, N_FUSION, u8); i++) if (!converges(PILE(p, FUSION)[i])) return game_stein(e, a, b);
    return 0;
}

// ---------------------------------------------------------------- what they do on the field

static u32 others(u32 p, u32 type, u32 but) {
    u32 n = 0;
    for (u32 z = 0; z < 5; z++) n += z != but && (kind_now(p, z) & 31) == type;
    return n;
}
static u32 in_grave(u32 p, u32 type, u32 attribute) {
    u32 n = 0;
    for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) {
        u32 s = STATS[number_of(PILE(p, GRAVE)[i])], t = s >> 20 & 31;
        n += attribute ? s >> 29 == attribute && t <= REPTILE : t == type && s >> 29 != 7;    // 7: a God is no Reptile
    }
    return n;
}
static u32 servants_bonus(u32 p) {                               // Lord of the Skull Servants
    u32 n = 0;
    for (u32 i = 0; i < SIDE(p, N_GRAVE, u8); i++) n += number_of(PILE(p, GRAVE)[i]) == SKULL_SERVANT || number_of(PILE(p, GRAVE)[i]) == BONE_MOUSE;
    return 600 * n;
}
static u32 own_bonus(u32 card, u32 p, u32 z) {
    u32 type = boss_of(card), n = 0;
    if (is_collected(card)) return 0;
    if (!type) {                                                    // Attribute Resonance
        for (u32 i = 0; i < 5; i++) n += i != z && kind_now(p, i) >> 5 == attribute_of(card);
        return 500 * n;
    }
    switch (type) {
    case AQUA:          return 300 * in_grave(p, 0, A_WATER);
    case PYRO: case ZOMBIE:
                        return 300 * in_grave(p, type, 0);
    case FISH:          return 400 * in_grave(p, FISH, 0);
    case SPELLCASTER:   return 300 * in_grave(p, SPELL, 0);
    case DRAGON:        return 300 * others(p, type, z);
    case BEAST: case SEA_SERPENT:
                        return 400 * others(p, type, z);
    case MACHINE:       return others(p, type, z) ? 500 : 0;
    case BEAST_WARRIOR: return my_turn(p) && !(ZONE(p, z)[7] & 0x20) ? 500 : 0;
    case WINGED_BEAST:  return my_turn(p) && phase_now() == 3 ? 500 : 0;
    case REPTILE:       return cv->turn == TURN ? 500 * cv->bites[p][z] : 0;
    }
    return 0;
}
// In front of the game's own routine for what a monster on the field is worth now.
void monster_with_bonus(u32 p, u32 z, Monster *m) {
    monster_now(p, z, m);
    p &= 1;
    if (z > 4 || !face_up(p, z)) return;
    if (message_at(p, z)) { m->kind = FIEND | A_DARK << 5; m->atk = m->def = 0; return; }           // unaffected by whatever else is there
    u32 card = word_at(p, z), now = m->kind & 31, bonus = 0;
    if (is_ours(card) && !switched_off(p, z)) bonus = own_bonus(card, p, z);
    if (number_of(card) == SERVANT_LORD && !switched_off(p, z)) bonus = servants_bonus(p);
    if (now == FAIRY || now == INSECT)
        for (u32 i = 0; i < 5; i++)
            if (i != z && face_up(p, i) && boss_of(word_at(p, i)) == now && !switched_off(p, i)) bonus += now == FAIRY ? 500 : 300;
    if (field_spell_now() == TOON_KINGDOM_ID && (number_of(card) == 608 || toon_at(p, z))) bonus += 500, m->def += 500;
    if (now == WINGED_BEAST && field_on(HUNTING)) bonus += 200, m->def += 200;
    if (stands(p, z, WAR_MAGE)) bonus += 300 * (td->skilled[p][z] == (card & 0xFFF) ? td->counters[p][z] : 0);
    if (head_loses(p, z)) bonus -= 500, m->def -= 200;
    m->atk += bonus + themed_bonus(p, z) + metal_bonus(p, z) + shield_bonus(p, z) + darkness_bonus(p, z) + hero_bonus(p, z);
    god_worth(p, z, m);
}

// Zone byte +7 bit 5 is the game's own mark "once per turn, not used yet" (Karate Man, Hayabusa Knight).
void new_turn(void) {
    game_new_turn();
    u32 p = COMMAND >> 15;
    for (u32 z = 0; z < 5; z++) {
        u32 t = boss_of(word_at(p, z));
        if (t == WARRIOR || t == BEAST_WARRIOR || t == PLANT || number_of(word_at(p, z)) == CYBER_TWIN) ZONE(p, z)[7] |= 0x20;
    }
}
u32 may_act(u32 card, u32 p, u32 z) {
    u32 type = boss_of(card);
    if (number_of(card) == OBELISK || number_of(card) == RA) return god_may_act(p, z);
    if (number_of(card) == SKILLED) return !p && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && skilled_ready(p, z);
    if (number_of(card) == KAIBAMAN || number_of(card) == DRAGON_SPIRIT) return !p && my_turn(p) && (phase_now() == 2 || phase_now() == 4) && calls_dragon(p, z);
    if (number_of(card) == BLACK_METAL && z < 5) return metal_acts(p);
    if (spent(p, card)) return 0;
    if (number_of(card) == DARK_METAL || number_of(card) == WAR_MAGE || number_of(card) == ENVOY) return !p && nameless_acts(number_of(card), p, z);
    if (acts_now(number_of(card))) return !p && hero_acts(number_of(card), p, z);
    if (number_of(card) == REACTOR) return z < 5 && !p && reactor_ready(p, z);
    if (number_of(card) == TOON_MAGICIAN) return z < 5 && !p && toon_ready(p, z);
    if (number_of(card) == CHANNELER || number_of(card) == DANCER) return z < 5 && mai_acts(number_of(card), p, z);
    if (type != BEAST_WARRIOR && type != PLANT) return game_may_act(card, p, z);
    return !p && my_turn(p) && !switched_off(p, z) && ZONE(p, z)[7] & 0x20 && (type != PLANT || others(p, PLANT, z));
}
// Serpent King counts the opponent's monsters destroyed this turn.
static void monster_destroyed(u32 p) {
    if (p) count(C_DESTROYED);
    for (u32 z = 0; z < 5; z++)
        if (face_up(!p, z) && boss_of(word_at(!p, z)) == REPTILE && !switched_off(!p, z) && cv->bites[!p][z] < 9) cv->bites[!p][z]++;
}
u32 destroy_card(u32 p, u32 z) {
    if (message_at(p, z)) { bk->spared |= 1 << (5 * p + z); return 0; }
    if (z < 5 && toon_stays(p, z)) return 0;
    if (z < 5 && word_at(p, z) & 0xFFF) monster_destroyed(p);
    return destroy(p, z);
}
static u32 battle_zone(u32 p) { return (my_turn(p) ? *(volatile u16 *)BATTLE >> 6 : BATTLE[1] >> 1) & 7; }
// The result of a battle is worked out: bit 3 of a side = its monster is destroyed.
void battle(u32 attacker, u32 last) {
    { u32 p = my_turn(1), z = battle_zone(p); hr->rise = BATTLE[0] & 2 ? 0 : rises_by(p, z, battle_zone(!p)); hr->rising = hr->rise ? 1 + p + 2 * z : 0; }
    game_battle(attacker, last);
    hr->rising = 0;
    for (u32 p = 0; p < 2; p++) {
        volatile u8 *f = BATTLE + 8 + 12 * p;
        u32 z = battle_zone(p);
        if (f[0] & 8 && z < 5 && face_up(p, z) && boss_of(word_at(p, z)) == ROCK && !switched_off(p, z) && others(p, ROCK, z)) f[0] &= ~8;
    }
    toon_fights(); nameless_fights(); hero_battle();
}
// Player `loser` lost a monster by battle.
void won_battle(u32 loser, u32 x) {
    u32 me = 1 - loser, card = *(volatile u16 *)(BATTLE + 10 + 12 * me) & 0xFFF, type = boss_of(card), z = battle_zone(me);
    monster_destroyed(loser); envoy_wins(me, card, z); hero_wins(me, card, z);
    if ((type == DINOSAUR || type == THUNDER || number_of(card) == CRIMSON_AVENGER) && !(BATTLE[0x20 + 0x94 * me + 0x91] & 8))
        queue_trigger(card | z << 16 | (BATTLE[8 + 12 * me] & 8 ? 3 : 2) << 21 | 0x17 << 25 | me << 31, 0);
    game_destroyed(loser, x);
}

// ---------------------------------------------------------------- Arrival Effects

static u32 may_point(u32 p, u32 row, u32 z, u32 places) { return !(row == 0 && (no_target(p, z) || message_at(p, z) || (cv->acting && cv->acting != 1 + p && toon_safe(p, z)))) && (u16)may_point_at(p, row, z, places) != 0; }
static int first_place(u32 p, u32 places) {
    for (u32 z = 0; z < 11; z++)
        if (may_point(p, z < 5 ? 0 : z < 10 ? 5 : 10, z < 5 ? z : z < 10 ? z - 5 : 0, places)) return p | z << 8;
    return -1;
}
static int best_place(u32 places) {                                 // of the player's cards: the strongest face-up monster, else a face-down one, else the first Spell or Trap Card
    int best = -1, at = -1;
    Monster m;
    for (u32 z = 0; z < 5; z++) if (may_point(0, 0, z, places)) {
        int atk = 1500;
        if (face_up(0, z)) monster_with_bonus(0, z, &m), atk = m.atk;
        if (atk > best) best = atk, at = z << 8;
    }
    return at < 0 ? first_place(0, places) : at;
}
// Choose up to `most` cards, one after the other. Steps 0x80 and 0x7D say what to do, 0x7F and 0x7C move the cursor.
static u32 point(Entry *e, u32 me, u32 places, u32 most, u32 (*act)(Entry *, u32), const char *first, const char *second) {
    u32 step = STEP, other = 1 - me, second_one = step == 0x7D || step == 0x7C, must = places & MUST;
    int place;
    places &= ~MUST;
    if (step == 0x80 || step == 0x7D) {
        place = first_place(other, places);
        if (me && place >= 0 && must) place = best_place(places);
        if (place < 0 && (!me || must)) place = first_place(me, places);
        if (place < 0) return 0;
        if (!me) return message(second_one ? second : first), step - 1;
    } else {
        if (most > 1 && KEYS_NEW & B) return sound(2), 0;
        if (!move_cursor(places)) return step;
        u32 p = CURSOR[0], row = CURSOR[1], z = CURSOR[2];
        if (!may_point(p, row, z, places)) return sound(3), step;
        place = p | (row + z) << 8;
    }
    e->target[0] = place;
    e->target[1] = word_at(place & 1, place >> 8) & 0xFFF;
    e->count = (e->count & ~7) | 1;
    if ((STATS[number_of(e->card)] >> 20 & 31) > REPTILE || !aims_at(e, COMMANDER)) act(e, 0);
    return most > 1 && !second_one ? 0x7D : 0x60;
}
static u32 theirs(u32 me, u32 places) { return places << 16 * (1 - me); }
// Destroy all face-up monsters of the opponent with at most this ATK. Which ones is settled at the start.
static u32 sweep(Entry *e, u32 me, int limit) {
    u32 step = STEP, other = 1 - me, z = step == 0x80 ? 0 : 0x7F - step;
    if (step == 0x80) {
        Monster m;
        e->target[3] = 0;
        for (u32 i = 0; i < 5; i++)
            if (face_up(other, i)) { monster_with_bonus(other, i, &m); if (m.atk <= limit) e->target[3] |= 1 << i; }
    }
    for (; z < 5; z++)
        if (e->target[3] >> z & 1) {
            destroy_card(other, z);
            after_destroy(me, other, z);
            return 0x7E - z;
        }
    return 0;
}

enum { FROM_DECK, FROM_GRAVE, TO_HAND, SEARCH, TO_DECK };           // Special Summon, Special Summon, Graveyard to hand, Deck to hand, Graveyard to Deck
#define IN_DECK(how) ((how) == FROM_DECK || (how) == SEARCH)
#define ANY 0x40
enum { SERVANT = 0x80, RITUAL_MONSTER, RITUAL_SPELL, SMALL, EVERY_CARD };                  // more for `what`
// what: a Type, or 0x20 + an Attribute (then Level 4 or lower out of the Deck, any monster to the hand), or ANY monster (Level 4 or lower out of the Deck)
static u32 wanted(u32 me, u32 how, u32 what, u32 place, u32 card) {
    u32 n = number_of(card), s = STATS[n], t = s >> 20 & 31, kind = s >> 18 & 3, level = s >> 25 & 15;
    if (what >= SERVANT) switch (what) {
    case SERVANT:        return n == SKULL_SERVANT && (how != FROM_GRAVE || (u16)may_revive(me, place));
    case RITUAL_MONSTER: return t <= REPTILE && kind == 3;
    case RITUAL_SPELL:   return t == SPELL && (s >> 17 & 7) == 6;
    case SMALL:          return t <= REPTILE && level <= 4 && (u16)may_revive(me, place);
    case 0x90:           return is_mage(card);                       // MAGE
    case 0x91: case 0x92: return red_wanted(me, what, place, card);  // RED_MONSTER, RED_CARD
    case 0x93: case 0x94: case 0x95: case 0x96: return mai_wanted(me, what, place, card);
    case 0x97: case 0x98: case 0x99: return toon_wanted(me, what, card);
    case 0x9A: case 0x9B: case 0x9C: return sun_wanted(what, card);
    case 0x9D: case 0x9E: return bakura_wanted(me, what, place, card);
    case 0xA2: case 0xA3: case 0xA4: case 0xA5: return hero_wanted(me, what, card);
    case 0xA0: case 0xA1: return envoy_wanted(what, card);
    default:             return 1;
    }
    if (what == ANY ? t > REPTILE : what >= 0x20 ? s >> 29 != what - 0x20 || t > REPTILE : t != what || s >> 29 == 7) return 0;
    if (how == TO_HAND) return kind != 2 || t > REPTILE;            // a card of the Fusion Deck cannot go to the hand
    if (how == SEARCH) return t > REPTILE || level <= 4;
    if (how == FROM_GRAVE) return (what != BEAST || level <= 4) && (u16)may_revive(me, place);
    return level <= 4 && kind < 2 && !(u16)no_special(n);
}
static u32 gather(u32 me, u32 how, u32 what) {
    volatile u32 *c = PILE(me, IN_DECK(how) ? DECK : GRAVE);
    u32 all = SIDE(me, IN_DECK(how) ? N_DECK : N_GRAVE, u8), n = 0;
    for (u32 i = 0; i < all; i++)
        if (wanted(me, how, what, i, c[i])) LIST_KIND[n] = IN_DECK(how) ? 2 : 4, LIST[n++] = c[i];
    return LIST_COUNT = n;
}
static u32 possible(u32 me, u32 how, u32 what) {
    return (how >= TO_HAND || ((u16)may_summon(me) && free_zones(me) > 0)) && gather(me, how, what);
}
static void list_top(void) { LIST_AT = 0; LIST_LINE = LIST_LINE & ~3; }
static void computer_chooses(void) {                                // the monster with the most ATK; of other cards the first
    int best = -1;
    for (u32 i = 0; i < LIST_COUNT; i++) {
        u32 s = STATS[number_of(LIST[i])];
        int atk = searching() ? searching() == 4 ? hero_worth(LIST[i]) : searching() == 3 ? sun_worth(LIST[i]) : searching() == 2 ? toon_worth(LIST[i]) : harpie_worth(LIST[i]) : (s >> 20 & 31) > REPTILE ? 0 : (int)(s >> 9 & 511);
        if (atk > best) best = atk, LIST_AT = i;
    }
}
// Choose up to `most` cards of a pile; each is Special Summoned or added to the hand before the next is chosen.
static u32 choose(Entry *e, u32 me, u32 how, u32 what, u32 most, const char *text, const char *more) {
    u32 c;
    switch (STEP) {
    case 0x80:
        list_top();
        e->target[3] = 0;
        if (!possible(me, how, what)) return 0;
        if (me) { computer_chooses(); goto take; }
        message(text);
        return 0x7F;
    case 0x7F:
        open_list(me, -1, 0, 0);
        gather(me, how, what);
        return 0x7E;
    case 0x7E:
    take:
        c = chosen_card();
        if (how == TO_HAND) {
            show_grave_card(me, card_id(number_of(c)));
            grave_to_hand(me, c & 0xFFF);
            return 0x7C;
        }
        if (how == TO_DECK) { order(me << 15 | 0xD0, c & 0xFFF, 0, 0); return 0x7C; }
        if (how == SEARCH) {
            grave_to_hand(me, c & 0xFFF);
            show_deck_card(me, card_id(number_of(c)));
            return 0x7C;
        }
        send(me, how == FROM_DECK ? 0x65 : 0xD3, c);
        if (how == FROM_DECK) return 0x7D;
        special_summon(me, &c, 1, 0x30);                            // like Monster Reborn
        return 0x7C;
    case 0x7D:
        c = chosen_card();
        special_summon(me, &c, 1, 0);
        return 0x7C;
    case 0x7C:
        list_top();
        if (++e->target[3] >= most || !possible(me, how, what)) break;
        if (me) { computer_chooses(); goto take; }
        if (!more) { message(text); return 0x7F; }
        ask(more);
        return 0x7B;
    case 0x7B:
        if (!ANSWER) break;
        message(text);
        return 0x7F;
    }
    if (IN_DECK(how) || how == TO_DECK) send(me, 0x60, 0);                            // shuffle
    return 0;
}

// ---- the Two-Material Collection, in the order of convergence.toml ----
enum { BLAZEWING, MAGMA, PHOENIX, LEVIATHAN, ARCHIVIST, LIFEWEAVER, BASTION, GRYPHON, SAMURAI, HERALD, AEGIS, DAWNSCALE, SPELLBINDER, COLLECTOR, RECLAIMER };
static u32 collection_arrival(Entry *e, u32 me, u32 card) {
    u32 other = 1 - me, i = number_of(card) - COLLECTION;
    if (STEP == 0x60) return 0;                                     // `point` is done
    switch (i) {
    case BLAZEWING:   return point(e, me, theirs(me, MONSTERS | SPELLS_TRAPS), 1, destroy_target, "Select an opponent's card to destroy.", 0);
    case MAGMA:       return point(e, me, theirs(me, FACE_UP_MONSTERS), 1, destroy_target, "Select a face-up monster to destroy.", 0);
    case GRYPHON:     return point(e, me, theirs(me, SPELLS_TRAPS), 1, destroy_target, "Select a Spell or Trap Card to destroy.", 0);
    case LEVIATHAN:   return point(e, me, theirs(me, MONSTERS), 1, return_target, "Select a monster to return to the hand.", 0);
    case LIFEWEAVER:  return choose(e, me, TO_HAND, ANY, 1, "Select a monster to add to your hand.", 0);
    case SAMURAI:     return choose(e, me, SEARCH, ANY, 1, "Select a monster to add to your hand.", 0);
    case HERALD:      return choose(e, me, SEARCH, SPELL, 1, "Select a Spell Card to add to your hand.", 0);
    case RECLAIMER:   return choose(e, me, FROM_GRAVE, ANY, 1, "Select a monster to Special Summon.", 0);
    case PHOENIX:     damage(other, 1000); return 0;
    case COLLECTOR:   damage(other, 800); return 0;
    case BASTION:     gain(me, 1500); return 0;
    case DAWNSCALE:   draw_cards(me, 1); return 0;
    case ARCHIVIST: case SPELLBINDER:
        if (STEP == 0x80) return draw_cards(me, 2), 0x7F;
        discard(me, 1, 0, 0);
        return 0;
    case AEGIS: {
        u32 z = e->who >> 4 & 63;
        if (z < 5 && face_up(me, z) && number_of(word_at(me, z)) == number_of(card))
            cv->guard_turn[me] = TURN, cv->guard_card[me] = word_at(me, z) & 0xFFF, cv->guard_zone[me] = z;
    }
    }
    return 0;
}
// Radiant Aegis Knight stands before the others of player p: the zone it is in, or -1
static int guarded(u32 p) {
    u32 z = cv->guard_zone[p];
    return cv->guard_card[p] && (u16)(TURN - cv->guard_turn[p]) <= 1 && face_up(p, z) && (word_at(p, z) & 0xFFF) == cv->guard_card[p] ? (int)z : -1;
}
// The player's cursor while a target for an attack is asked for.
static u32 battle_zone(u32 p);
u32 attack_cursor(u32 places) {
    u32 r = move_cursor(places);
    int knight = guarded(1);
    if (r && !CURSOR[1] && CURSOR[0] == 1 && behind_captain(1, CURSOR[2])) return sound(3), 0;
    if (r && !CURSOR[1] && CURSOR[0] == 1 && hr->cut_turn == TURN + 1 && my_turn(0) && stands(0, battle_zone(0), H_WILDEDGE) && hr->cut >> CURSOR[2] & 1) return sound(3), 0;
    if (!r || knight < 0 || CURSOR[1] || CURSOR[2] == (u32)knight || !(word_at(1, CURSOR[2]) & 0xFFF)) return r;
    sound(3);
    return 0;
}
// The computer: is an attack by its monster z worth it, and on which target? to[0]: bit 1 directly, bits 7-9 the target.
u32 computer_target(u32 z, u16 *to) {
    if (message_at(1, z)) return 0;
    u32 kept[10], which = letters_hide(0, kept), r = gd->tired >> (5 + z) & 1 || scorched(1, z) || heavy(1, z) ? 0 : way_of_attack(game_target(z, to), z, to);
    show(which, kept);
    r = hero_target(other_target(r, z, to), z, to);
    int knight = guarded(0);
    Monster m, k;
    if (!(u16)r || knight < 0 || to[0] & 2 || (to[0] >> 7 & 7) == knight) return r;
    monster_with_bonus(1, z, &m); monster_with_bonus(0, knight, &k);
    if (m.atk <= (ZONE(0, knight)[6] & 1 ? k.def : k.atk)) return 0;
    to[0] = (to[0] & ~(7 << 7)) | knight << 7;
    return r;
}

static u32 arrival(Entry *e, u32 me, u32 card) {
    static const char destroy_one[] = "Select an opponent's monster to destroy.",
        spell_trap[] = "Select an opponent's Spell or Trap Card. (B: none)", spell_trap_2[] = "Select another Spell or Trap Card. (B: no more)",
        back[] = "Select a monster to return to the hand. (B: none)", back_2[] = "Select another monster. (B: no more)",
        card_1[] = "Select a card to return to the hand. (B: none)", card_2[] = "Select another card. (B: no more)",
        summon_one[] = "Select a monster to Special Summon.", again[] = "Special Summon another one?", recover[] = "Select a monster to add to your hand.";
    u32 other = 1 - me, type = boss_of(card), attribute = attribute_of(card);
    if (is_collected(card)) return collection_arrival(e, me, card);
    if (STEP == 0x60 && type != FIEND) return 0;                    // `point` is done
    if (!type) switch (attribute) {
    case A_FIRE:          return point(e, me, SPELLS_TRAPS << 16 | SPELLS_TRAPS, 1, destroy_target, "Select a Spell or Trap Card to destroy.", 0);
    case A_WATER: case A_DARK:
                        return choose(e, me, TO_HAND, 0x20 + attribute, 1, recover, 0);
    case A_EARTH:         return choose(e, me, FROM_DECK, 0x20 + A_EARTH, 1, summon_one, 0);
    case A_WIND:          return point(e, me, FACE_UP_CARDS << 16 | FACE_UP_CARDS, 1, return_target, "Select a face-up card to return to the hand.", 0);
    case A_LIGHT: {
        u32 n = 0;
        for (u32 z = 0; z < 5; z++) n += kind_now(me, z) >> 5 == A_LIGHT;
        if (n) gain(me, 500 * n);
        return 0;
    }
    }
    switch (type) {
    case AQUA:          return point(e, me, theirs(me, MONSTERS), 2, return_target, back, back_2);
    case FISH:          return point(e, me, theirs(me, MONSTERS | SPELLS_TRAPS), 2, return_target, card_1, card_2);
    case REPTILE:       return point(e, me, theirs(me, MONSTERS), 1, return_target, "Select a monster to return to the hand.", 0);
    case WINGED_BEAST:  return point(e, me, theirs(me, SPELLS_TRAPS), 2, return_target, spell_trap, spell_trap_2);
    case MACHINE:       return point(e, me, theirs(me, SPELLS_TRAPS), 2, destroy_target, spell_trap, spell_trap_2);
    case BEAST_WARRIOR: case ROCK:
                        return point(e, me, theirs(me, MONSTERS), 1, destroy_target, destroy_one, 0);
    case THUNDER:       return point(e, me, theirs(me, FACE_UP_MONSTERS), 1, destroy_target, "Select a face-up monster to destroy.", 0);
    case FIEND:
        if (STEP != 0x60) return point(e, me, theirs(me, MONSTERS), 1, destroy_target, destroy_one, 0);
        if ((word_at(other, e->target[0] >> 8) & 0xFFF) != e->target[1]) {          // it is gone: half its original ATK
            u32 half = (STATS[number_of(e->target[1])] >> 9 & 511) * 5;
            if (half) damage(other, half);
        }
        return 0;
    case DINOSAUR:      return sweep(e, me, 1500);
    case SEA_SERPENT:   return sweep(e, me, 2000);
    case PYRO:          return damage(other, 1000), 0;
    case FAIRY:         return gain(me, 1500), 0;
    case BEAST: case DRAGON: case PLANT: case WARRIOR:
                        return choose(e, me, FROM_GRAVE, type, 1, summon_one, 0);
    case ZOMBIE:        return choose(e, me, FROM_GRAVE, ZOMBIE, 2, summon_one, again);
    case INSECT:        return choose(e, me, FROM_DECK, INSECT, 2, summon_one, again);
    case SPELLCASTER:   return choose(e, me, TO_HAND, SPELL, 2, "Select a Spell Card to add to your hand.", "Add another Spell Card to your hand?");
    }
    return 0;
}

// ---------------------------------------------------------------- the other added cards, and Bone Mouse and Clown Zombie

static u32 holds(u32 p, u32 number) {                               // where a card is in the hand, + 1
    for (u32 i = 0; i < SIDE(p, N_HAND, u8); i++) if (number_of(PILE(p, IN_HAND)[i]) == number) return i + 1;
    return 0;
}
// A card leaves the field for the Graveyard; by_effect: destroyed, not Tributed.
#include "themed.c"
static void gone(u32 p, u32 z, u32 c, u32 by_effect) {
    u32 owner = c >> 12 & 1;
    c &= 0xFFF;
    if (z > 4 || !c) return;
    if (number_of(c) == BONE_MOUSE) queue_trigger(c | 3 << 21 | 0x1E << 25 | owner << 31, 0);
    for (u32 i = 0; i < 5; i++) {
        if (i == z) continue;
        u32 again = 1 << (p * 5 + i), at = (word_at(p, i) & 0xFFF) | i << 16 | 2 << 21 | 0x1E << 25 | p << 31;
        if (owner == p && !(cv->collected & again) && stands(p, i, ABYSSAL_COLLECTOR)) cv->collected |= again, queue_trigger(at, 0);
        if (owner == p && by_effect && cv->acting == 2 - p && stands(p, i, LAST_LIGHT)) queue_trigger(at, 0);
    }
}
void to_graveyard(u32 command, u32 z, u32 cause, u32 d) {
    u32 p = command >> 15 & 1;
    if (z < 5 && (command & 0xFF) == 0x79 && cause && cv->acting == 2 - p) curse_falls(p, word_at(p, z));
    if (z < 5 && (command & 0xFF) == 0x79 && cause) head_falls(word_at(p, z)), hero_falls(word_at(p, z), 0);
    gone(p, z, word_at(p, z), (command & 0xFF) == 0x79 && cause);
    order(command, z, cause, d);
}
void lost_battle(u32 command, u32 low, u32 high, u32 d) {           // the same for a monster destroyed by battle: the order has the card itself
    u32 p = command >> 15 & 1;
    curse_falls(p, low); head_falls(low); hero_falls(low, 1);
    gone(p, battle_zone(p), low, 0);
    order(command, low, high, d);
}
u32 run_effect(Entry *e, u32 x, u32 (*effect)(Entry *, u32)) {
    cv->acting = 1 + (e->who & 1);
    counts_act(e); heard(e);
    u32 kept[10], wild[10], which = toons_hide(kept), hidden = wild_hides(e, wild), r = aimed(e) || silenced(e) ? 0 : effect(e, x);
    show(hidden, wild); show(which, kept);
    cv->acting = 0;
    return r;
}
void ritual_summon(u32 p, const u32 *c, u32 a, u32 b) { cv->ritual = 1 + p; if (!p) count(C_RITUALS); special_summon(p, c, a, b); }

// Arcane Suppression: may this card be activated? Not a Spell Card of its opponent, unless it lies face-up already.
static u32 suppressed(Entry *e) {
    u32 p = e->who & 1;
    if (held_back(e)) return 1;                                     // Ancient Gear Golem attacks
    if ((STATS[number_of(e->card)] >> 20 & 31) != SPELL) return 0;
    for (u32 z = 0; z < 5; z++) if (stands(!p, z, ARCANE_SUPPRESSION)) return 1;
    return 0;
}
// The game leaves the zone and the kind of such an entry as the stack had them; kind 0x11 by chance, and Swords of Revealing Light was refused.
u32 activable_in_hand(Entry *e, u32 a, u32 b) { e->who &= 1; return suppressed(e) ? 0 : can_activate(e, a, b); }
u32 activable(Entry *e, u32 a, u32 b) {
    u32 p = e->who & 1, z = e->who >> 4 & 63;
    if (z >= 5 && z < 11 && !held_back(e) && face_up(p, z) && (word_at(p, z) & 0xFFF) == (e->card & 0xFFF)) return can_activate(e, a, b);
    return suppressed(e) ? 0 : can_activate(e, a, b);               // here the entry is complete, and its kind matters: what a Trap answers
}
static u32 any_card(u32 p) { u32 n = 0; for (u32 z = 0; z < 11; z++) n |= word_at(p, z) & 0xFFF; return n != 0; }
#include "magician.c"
#include "kaiba.c"
#include "reversal.c"
#include "joey.c"
#include "mai.c"
#include "toons.c"
#include "marik.c"
#include "bakura.c"
#include "nameless.c"
#include "heroes.c"
#include "ai.c"
// The condition of the added Spell and Trap Cards in the game's effect table.
u32 spell_condition(Entry *e, Entry *below, u32 other) {
    u32 me = e->who & 1;
    switch (number_of(e->card)) {
    case RITUAL_CALLING:       return possible(me, SEARCH, RITUAL_MONSTER) != 0;
    case SACRIFICIAL_OFFERING: return possible(me, FROM_GRAVE, SMALL) != 0;
    case RITUAL_RECOVERY:      return possible(me, TO_HAND, RITUAL_SPELL) != 0;
    case GRAVEYARD_REBIRTH:    return SIDE(me, N_GRAVE, u8) >= 5;
    case POWER_BOND:           return can_bond(me);
    case TEMPORAL_REVERSAL:    return reversal_ready(e, below, other);
    }
    if (number_of(e->card) >= H_AVIAN) return hero_condition(e);
    if (number_of(e->card) >= DARK_METAL) return nameless_condition(e);
    if (number_of(e->card) >= MASTERY) return bakura_condition(e);
    if (number_of(e->card) >= REACTOR) return marik_condition(e);
    if (number_of(e->card) >= TOON_MAGICIAN) return toons_condition(e);
    if (number_of(e->card) >= QUEEN) return mai_condition(e);
    if (number_of(e->card) >= BLACK_METAL) return joey_condition(e);
    if (number_of(e->card) >= DRAGON_SPIRIT) return kaiba_condition(e);
    if (number_of(e->card) >= CHAOS_MAGICIAN) return magician_condition(e, other);
    return 1;
}
// The computer tries Pot of Greed first of all, and then these.
#define MEGAMORPH_ID 0x290
u32 try_equip(u32 id) { return id == MEGAMORPH_ID && SIDE(1, 0, u16) >= SIDE(0, 0, u16) ? 0 : game_try_spell(id); }        // while it leads, that would halve its own monster
u32 try_spell(u32 id) {
    if (game_try_spell(id)) return 1;
    if (bond_worth() && game_try_spell(card_id(POWER_BOND))) return 1;
    for (u32 n = RITUAL_CALLING; n <= GRAVEYARD_REBIRTH; n++) {
        u32 no = 0;
        if (n == RITUAL_CALLING) for (u32 i = 0; i < SIDE(1, N_HAND, u8); i++) no |= wanted(1, SEARCH, RITUAL_MONSTER, i, PILE(1, IN_HAND)[i]);
        if (n == THOUSAND_EYES) for (u32 z = 5; z < 10; z++) no |= stands(1, z, THOUSAND_EYES);
        if (!no && holds(1, n) && game_try_spell(card_id(n))) return 1;
    }
    return nameless_spell();
}
// Clown Zombie: a Skull Servant from the hand or the Graveyard. They are all alike, so the game takes the first, out of the Graveyard if it can.
static u32 clown(u32 me) {
    u32 c, from_grave = possible(me, FROM_GRAVE, SERVANT), in_hand = holds(me, SKULL_SERVANT);
    if (!(u16)may_summon(me) || free_zones(me) <= 0 || !(from_grave || in_hand)) return 0;
    if (STEP == 0x80 && !me) { ask("Special Summon 1 \"Skull Servant\"?"); return 0x7F; }
    if (!me && !ANSWER) return 0;
    c = from_grave ? LIST[0] : PILE(me, IN_HAND)[in_hand - 1];
    send(me, from_grave ? 0xD3 : 0xC2, c);
    special_summon(me, &c, 1, 0x30);
    return 0;
}
static u32 other_effect(Entry *e, u32 me, u32 z, u32 n) {
    switch (n) {
    case BONE_MOUSE:           return choose(e, me, SEARCH, SERVANT, 1, "Select 1 \"Skull Servant\".", 0);
    case CLOWN_ZOMBIE:         return clown(me);
    case ABYSSAL_COLLECTOR:    if (stands(me, z, n)) gain(me, 300); return 0;
    case LAST_LIGHT:           if (stands(me, z, n)) gain(me, 1000); return 0;
    case RITUAL_CALLING:       return choose(e, me, SEARCH, RITUAL_MONSTER, 1, "Select a Ritual Monster to add to your hand.", 0);
    case SACRIFICIAL_OFFERING: return choose(e, me, FROM_GRAVE, SMALL, 1, "Select a monster to Special Summon.", 0);
    case RITUAL_RECOVERY:      return choose(e, me, TO_HAND, RITUAL_SPELL, 1, "Select a Ritual Magic Card to add to your hand.", 0);
    case THOUSAND_EYES:        if (e->who >> 10 == 0x22 && stands(me, z, n)) draw_cards(me, 1); return 0;
    case GRAVEYARD_REBIRTH: {
        u32 r = STEP == 0x80 && SIDE(me, N_GRAVE, u8) < 5 ? 0 : choose(e, me, TO_DECK, EVERY_CARD, 5, "Select 5 cards to return to your Deck.", 0);
        if (!r && e->target[3] == 5) draw_cards(me, 2);
        return r;
    }
    }
    return 0;
}

// The one entry of all of them in the game's effect table: called every frame while an effect is carried out, returns its next step, 0 = done.
u32 resolve(Entry *e, Entry *below) {
    u32 me = e->who & 1, z = e->who >> 4 & 63;
    if (e->flags & 4) return 0;                                     // negated
    u32 n = number_of(e->card);
    if (is_god(n)) return god_effect(e, me, z);
    if (n >= H_AVIAN) return hero_effect(e, me, z, n);
    if (n >= DARK_METAL) return nameless_effect(e, me, z, n);
    if (n >= MASTERY) return bakura_effect(e, me, z, n);
    if (n >= REACTOR) return marik_effect(e, me, z, n);
    if (n >= TOON_MAGICIAN || n == TOON_KINGDOM) return toons_effect(e, me, z, n);
    if (n >= QUEEN) return mai_effect(e, me, z, n);
    if (n >= BLACK_METAL) return joey_effect(e, me, z, n);
    if (n >= DRAGON_SPIRIT) return kaiba_effect(e, me, z, n);
    if (n >= CHAOS_MAGICIAN) return magician_effect(e, me, z, n);
    if (n == POWER_BOND) return bond(e, me);
    if (n == TEMPORAL_REVERSAL) return reversal(e, below);
    if (is_monarch(n)) return monarch(e, me, n);
    if ((n >= ARCANE_SUPPRESSION && n != CRIMSON_AVENGER) || n < FIRST_CARD) return other_effect(e, me, z, n);
    switch (e->who >> 10) {
    case 0x22: return arrival(e, me, e->card);
    case 0x17: return damage(1 - me, 500), 0;                       // won_battle
    case 0:                                                         // may_act; the command marks it as used
        order(me << 15 | 0x92, z, 0, 0);
        if (boss_of(e->card) == PLANT) { u32 n = others(me, PLANT, z); if (n) gain(me, 500 * n); }
    }
    return 0;
}

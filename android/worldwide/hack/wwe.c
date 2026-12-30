// The Expanded Championship: weekly overview, Grand Championship and Shadow Encounters for Yu-Gi-Oh! Worldwide Edition.
//
// Everything new runs in one mode of the game's main loop, `mode` below. "Our duel" is not a flag: it is this mode, so nothing of it can
// be left over in the game's own duels, and the hooks do the game's own work then. The game's save is used as it always was; what must
// be remembered in addition is one block in the save chip's unused part, in two copies written in turn. make_wwe.py lays down `data`.
#include "wwe.h"

void *memcpy(void *to, const void *from, u32 n) { volatile u8 *t = to; const u8 *f = from; while (n--) *t++ = *f++; return to; }
void *memset(void *to, int v, u32 n) { volatile u8 *t = to; while (n--) *t++ = v; return to; }
u32 __aeabi_uidiv(u32 n, u32 d);                                  // stubs.s, as all divisions

// ---- expanded.toml, laid down behind the code ----

#define BOSSES 16
#define DUELISTS 23
typedef struct {
    u8 there, duelist, deck, look; u16 field;                       // deck: whose music; look: of the pack; field: card number
    u16 spare; const void *picture;                                 // picture: the duel field while that card lies there
    const char *name, *title, *pack;
    const u16 *cards, *theme, *convergence;                         // card numbers, from 1 on, 0 ends a list (IDs would not do: Blue-Eyes White Dragon's is 0)
} Boss;
typedef struct {
    u32 mark; u8 wins, weeks, bosses, first_wins;                    // first_wins: until the first boss
    Boss boss[BOSSES];
    const char *duelist[DUELISTS + 1];
    u8 strength[DUELISTS + 1];
    const char *const *speech;                                      // our dialogues, by number from SPEECH on
    u32 speeches;
    const u16 *const *list;                                         // the ordinary opponents' decks, by the number of the game's list from 1 on: how to play, then card numbers, 0 ends
    const struct City *city;                                        // city.c
    const u16 *starter[3];                                          // the decks a new game offers, by box: card numbers, 0 ends
} Data;
#define LISTS 26
#define STYLE (*(volatile u32 *)0x02015BEC)                                 // how the computer plays: 1 smarter, 0x180 burning, 0x200 Exodia, ... (audit/WE_OPPONENT_DECKS.md)
#define data ((const Data *)0x08BD0000)
static u32 card_id(u32 number) { return ((const u16 *)0x08C01400)[number]; }
enum { SLIFER = 1145, OBELISK, RA = 1158, TEMPORAL_REVERSAL };                                    // gods.c
enum { CYBER_DRAGON = 1147, CYBER_TWIN, CYBER_END, POWER_BOND, GEAR_GOLEM, ZABORG, GRANMARG, MOBIUS, THESTALOS, RAIZA, CAIUS, THEMED_END };      // themed.c
enum { TOON_KINGDOM = 1113, TOON_KINGDOM_ID = 0x71A, TOON_LOOK = 15, SANCTUARY_LOOK, SKYSCRAPER_LOOK, YAMI = 991 };     // the game's backgrounds: 0 to 14
u32 look_of(u32 id) { return id == TOON_KINGDOM_ID ? TOON_LOOK : id == card_id(1193) ? SANCTUARY_LOOK : id == card_id(1228) ? SKYSCRAPER_LOOK : ((u32 (*)(u32))0x08011831)(id == card_id(1176) ? 0x14B : id); }  // the number of a Field Spell's background

// Our dialogues have numbers far beyond the game's. A number stands for six languages there, so for six numbers here.
#define SPEECH 0x4000
enum { S_CHAMPIONSHIP, S_LAST_DAY, S_MISSED, S_WELCOME, S_GROUPS_IN, S_GROUPS_OUT, S_FINAL, S_CHAMPION, S_SECOND, S_OUT, S_REWARD, S_INTERRUPTED, S_STEP, S_LADDER, S_RANK, S_STAKE = S_RANK + 8, S_BOSS };
enum { INTRO, BEATEN, WINS, DRAW, AGAIN, FRIEND, LINES };                                 // of a boss, from S_BOSS on
const char *speech(u32 number) {
    if (number >= SPEECH) {
        u32 n = __aeabi_uidiv(number - SPEECH, 6);
        if (n < data->speeches) return data->speech[n];
    }
    return ((const char *const *)0x082293E8)[number];
}

// ---- the save block ----

#define BLOCK_MARK 0x58455757                                       // "WWEX"
#define BLOCK_VERSION 2                                             // 1, to build 0.6: 128 bytes and the sum
#define OLD_SIZE 128
#define BLOCK_AT(copy) (0x0E002200 + 0x100 * (copy))
#define PACK 5
enum { NOTHING, OWED, GIVING };                                     // reward
enum { NOBODY, BOSS, CUP, CHALLENGE, SHOP, UNDER, SINGLE, QUEST, THEMED, PHARAOH, EVENT_, MASTER, MANY, RIVAL, VAGABOND };                                         // reward_from, playing
enum { CUP_NONE, CUP_OPEN, CUP_GROUPS, CUP_SEMI, CUP_FINAL, CUP_OVER, CUP_MISSED };
enum { UNPLAYED, FIRST, SECOND, EVEN };                             // result of a match
typedef struct {
    u32 mark, counter;                                              // the higher one of the two copies counts
    u8 version, wins, pending, called;                              // wins: ordinary ones since the last boss; pending: boss + 1; called: was announced
    u16 beaten; u8 round, playing;                                  // beaten: one bit for each boss; playing: a duel that has begun
    u8 rematch, reward, reward_from, first;
    u16 card[PACK]; u16 warned;                                     // card: drawn with the victory; warned: day + 1 of the last warning
    u32 owned;                                                      // cards owned before the reward was given
    u8 times[BOSSES];                                               // victories over each boss
    u16 cup_number; u8 cup, cup_round;                              // cup_number: the Grand Championship `cup` is about
    u8 who[8], lot[8];                                              // who: duelists, 0 = the player, who is in group A; lot: decides what nothing else does
    u8 result[2][3][2];
    u8 semi[2], final[2], champion, titles, notice, final_draws;    // semi: places in `who`; final: duels won by [0] the player or the first
    u8 finalist[2], reward_boss, ladder;                            // ladder: steps done of the Champion's Ladder
    u16 points, money, victories, challenges, sets;                 // challenges, sets: one bit for each
    u8 crowns, mat, rank, challenge, reward_look, back;
    u32 dp;                                                         // Duelist Points
    u16 stock_week, bought;                                         // bought: what is sold once a week, of that week
    u8 economy, wager, under[3], hidden;                            // economy: 1, `money` of build 0.5 was turned into dp; wager: tier + 1, | 0x80 once the stake is paid; under: wins by tier
                                                                    // money: today DP of a duel of the game's own days, which count once the game has saved that owed_day has come
    u16 owed_day;                                                   // mat: boss + 1, or FIRST_MAT + one of looks.toml; back: of looks.h, for pictures.c; rank: the one last announced; challenge: being played
    u8 quest[3], told;                                              // quests.c: stages done of each; one bit for each that was announced; bits 3 to 6: how many of the themed duels were
    u32 taken; u16 packs_taken; u16 themed;                                         // taken, packs_taken: DP and packs of the second block (progress.h) that were handed over; themed: one bit for each duel of themed.toml that was won, 9 of 16; then the Pharaoh's Challenge: pharaoh.c
    u32 sum;
} Block;
_Static_assert(sizeof(Block) == 144 && __builtin_offsetof(Block, quest) == OLD_SIZE, "size");

typedef struct {
    Block b;
    u8 page, step, after, cursor, dirty, light, leave, items, facing, unused[3], placed, boss, opponent, answer, day_warned;
    // facing: vagabonds.c: whose name the map writes, + 1
    u16 different;                                                  // cards the player owns, counted once for a screen
    u8 merchant, ware, how, target;                                 // of the pages of economy.c; target: where pixel() draws
    u16 gained, toast, shown, level; u32 there;                     // the note on the map; level: just reached
    u8 item[6];                                                     // of the first page: what can be chosen
} Room;
#define room ((Room *)0x0202E000)                                   // the game uses up to 0x0202791F (pack screen) and from 0x02030000 on
#define b_ (&room->b)
#define SCREEN ((volatile u32 *)0x06000000)
_Static_assert(sizeof(Room) <= 0xC0, "cv is behind it");

_Static_assert(__builtin_offsetof(Block, back) == 0x6F, "pictures.c knows it");
static u32 sum_bytes(const void *b, u32 n) {
    const u8 *p = (const u8 *)b; u32 s = 0x1505;
    while (n--) s = s * 33 + *p++;
    return s;
}
#define sum_of(b, n) sum_bytes(b, n)
static u32 sum(const Block *b) { return sum_of(b, sizeof *b - 4); }
static u32 good(const Block *b) { return b->mark == BLOCK_MARK && b->version == BLOCK_VERSION && sum(b) == b->sum; }
static void read_save(u32 at, Block *b) {
    volatile u8 *f = (volatile u8 *)at, *t = (volatile u8 *)b;
    for (u32 i = 0; i < sizeof *b; i++) t[i] = f[i];
    if (b->mark != BLOCK_MARK || b->version != 1 || sum_of(b, OLD_SIZE) != *(u32 *)b->quest) return;
    for (u32 i = OLD_SIZE; i < sizeof *b; i++) t[i] = 0;            // an older save goes on where it was, with no quest begun
    b->version = BLOCK_VERSION; b->sum = sum(b);
}
static void more_store(volatile u8 *to, u32 counter);
static void more_load(void);
static void store(void) {
    Block *b = b_;
    b->mark = BLOCK_MARK; b->version = BLOCK_VERSION; b->counter++;
    b->sum = sum(b);
    volatile u8 *t = (volatile u8 *)BLOCK_AT(b->counter & 1);
    more_store(t + sizeof *b, b->counter);
    for (u32 i = 0; i < sizeof *b; i++) t[i] = ((u8 *)b)[i];
}
static u32 old_point(void);
static void progress_load(void);
static void load(void) {
    Block other;
    read_save(BLOCK_AT(0), b_);
    read_save(BLOCK_AT(1), &other);
    u32 first = good(b_);
    if (good(&other) && (!first || other.counter > b_->counter)) memcpy(b_, &other, sizeof other);
    else if (!first) memset(b_, 0, sizeof *b_);
    more_load();
    if (!first && !good(b_)) store();
    if (!b_->economy) b_->dp = b_->money * old_point(), b_->money = 0, b_->economy = 1;     // a save of build 0.5; written with the next change
    progress_load();
}
// The game begins from the start: so do we.
void new_game(void) {
    new_profile();
    for (u32 i = 0; i < 0x600; i++) ((volatile u8 *)BLOCK_AT(0))[i] = 0;
    for (u32 i = 0; i < 0x400; i++) ((volatile u8 *)0x0E005200)[i] = 0;                // catalogue.h
}

// A new game: the player has chosen one of the three boxes.
void starter_deck(u32 box) {
    for (const u16 *c = data->starter[box < 3 ? box : 1]; *c; c++) ((void (*)(u32))0x0800E3FD)(*c);      // the game puts it into the deck, or into the Fusion Deck
}

static u32 owned(void) {
    u32 n = 0;
    for (u32 i = 1; i < 0x7FE; i++) { u32 t = TRUNK(i); n += (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3); }
    return n;
}
static u32 wins_needed(void) { return b_->beaten ? data->wins : data->first_wins; }
static u32 random_of(u32 n) { return modulo(random() & 0x7FFF, n); }

// ---- the calendar ----

static u32 week(void) { return __aeabi_uidiv(TODAY, 7) + 1; }
static u32 weekday(void) { return modulo(TODAY, 7); }
static u32 old_cup(u32 w) { return !modulo(w, 13) ? 1 : !modulo(w, 24) ? 2 : 0; }                        // 1 Challenge Cup, 2 K.C. Cup
// Week in which Grand Championship n (from 1) is held: every fourth one, or the next if another cup is held then.
static u32 cup_week(u32 n) { u32 w = n * data->weeks; return old_cup(w) ? w + 1 : w; }
static u32 cup_today(void) {                                        // its number, or 0
    u32 w = week(), n = __aeabi_uidiv(w, data->weeks);
    return n && cup_week(n) == w ? n : 0;
}
static u32 cup_running(void) { return b_->cup >= CUP_OPEN && b_->cup <= CUP_FINAL; }

static void draw_groups(void) {
    Block *b = b_;
    memset(b->result, 0, sizeof b->result);
    b->semi[0] = b->semi[1] = b->final[0] = b->final[1] = b->champion = b->cup_round = b->final_draws = 0;
    b->who[0] = 0;
    for (u32 i = 1; i < 8; i++)
        for (;;) {
            u32 k = random_of(DUELISTS) + 1, j = 1;
            while (j < i && b->who[j] != k) j++;
            if (j == i) { b->who[i] = k; break; }
        }
    for (u32 i = 0; i < 8; i++) b->lot[i] = i;
    for (u32 i = 7; i; i--) { u32 j = random_of(i + 1), t = b->lot[i]; b->lot[i] = b->lot[j]; b->lot[j] = t; }
}

static u32 event_news(void);
static void go(u32 page) {
    extern u32 mode(void);
    room->page = page; room->step = room->cursor = room->leave = room->light = 0;
    new_mode((u32)mode | 1);
}

// What has become due since the last time. -> 1 if there is something to say.
enum { P_WEEK, P_CUP, P_SAY, P_DUEL, P_PACK, P_WARNING, P_FIRST };  // pages
enum { TO_MAP, TO_WEEK, TO_CUP, TO_DUEL, TO_PACK, TO_RESULT, TO_DONE, TO_TALKED, TO_TRIAL, TO_ENDING, TO_EVENT, TO_MASTER };      // after: where a dialogue leads
static void say(u32 number, u32 after) { room->answer = number; room->after = after; go(P_SAY); }

static u32 rank(void);
static void earn(u32 n);
static u32 win_worth(void);
static u32 city_title(void);
static u32 quest_news(void);
static u32 themed_news(void);
static u32 pharaoh_news(void);
static u32 master_news(void), jaden_news(void);
static u32 trial_resumes(void);
static u32 untold(void);
static void counting_starts(void);
static void counting_ends(u32 ours, u32 tournament, u32 duelist);
static u32 pack_waits(void);
#define P_NEWS 23                                                   // city.c
struct City;
static u32 something_new(void) {
    Block *b = b_;
    if (b->reward == GIVING) { b->reward = owned() > b->owned ? NOTHING : OWED; store(); }
    if (b->playing == CUP) {                                        // switched off in a duel of the Grand Championship: it is played again
        b->playing = NOBODY; store();
        say(S_INTERRUPTED, cup_running() ? TO_CUP : TO_MAP);
        return 1;
    }
    if (trial_resumes()) return 1;
    if (b->playing) {                                               // a boss simply waits on; a stake that was paid is lost
        u32 lost = b->playing == UNDER && b->wager & 0x80;
        b->playing = NOBODY; b->wager = 0; store();
        if (lost) { say(S_STAKE, TO_MAP); return 1; }
    }
    if (b->reward == OWED) { say(S_REWARD, TO_PACK); return 1; }
    u32 n = cup_today();
    if (cup_running() && b->cup_number != n) {
        b->cup = CUP_MISSED; store();
        say(S_MISSED, TO_MAP);
        return 1;
    }
    if (n && b->cup_number != n) {
        b->cup_number = n; b->cup = CUP_OPEN;
        draw_groups(); store();
        say(S_CHAMPIONSHIP, TO_MAP);
        return 1;
    }
    if (cup_running() && weekday() == 6 && b->notice != (n & 0xFF)) {
        b->notice = n; store();
        say(S_LAST_DAY, TO_MAP);
        return 1;
    }
    if (rank() > b->rank) {
        b->rank = rank(); store();
        say(S_RANK + b->rank, TO_MAP);
        return 1;
    }
    if (b->pending && !b->called) {
        b->called = 1; store();
        say(S_BOSS + LINES * (b->pending - 1) + INTRO, TO_WEEK);
        return 1;
    }
    if (quest_news() || themed_news() || pharaoh_news() || master_news() || jaden_news() || event_news()) return 1;
    if (untold()) { room->after = TO_MAP; go(P_NEWS); return 1; }
    if (pack_waits()) { say(S_REWARD, TO_PACK); return 1; }
    return 0;
}

// ---- called from the day's list of the game ----

// First step of a day, and when the map comes back.
static void arrived_today(void);
static u32 on_the_map(void);
static void map_notes(void);
static void owe(u32 n);
static u32 worth(void);
u32 day_begins(void) {
    load(); arrived_today();
    if ((P(0x215E, u16) & 0x180) != 0x100) { if (something_new()) return 0; }
    return day_starts();
}
// The map, while the player looks around. SELECT, which does nothing there, opens the overview.
u32 map_step(void) {
    if (KEYS_NEW & SELECT) { sound(1); load(); go(P_WEEK); return 0; }
    if (KEYS_NEW & L && on_the_map()) return 0;
    u32 r = map_moves();
    if (!r) map_notes();
    return r;
}
// A place was chosen. If that ends the day and a chance with it, ask first.
#define MAP ((volatile u8 *)0x0201F8B0)
static u32 rival_meets(u32 kind), vagabond_meets(u32 kind);
static u32 map_kind(void) { return MAP[0xABA + (area_now() & 0xFF) * 8 - 1 + (MAP[0xB29] & 7)]; }     // 1 a duelist, 2 somebody to talk to
u32 map_chosen(void) {
    load();
    u32 kind = map_kind(), today = days_events(TODAY);
    u32 loses = (cup_running() && weekday() == 6) || ((today & 0x738) && kind != 3);
    if (kind && loses && b_->warned != TODAY + 1) { room->answer = (today & 0x738) != 0; go(P_WARNING); return 0; }
    if (rival_meets(kind) || vagabond_meets(kind)) return 0;
    return map_choice();
}
// After an ordinary duel. Ghouls and other special encounters do not count for the bosses.
u32 map_duel_over(void) {
    u32 any = DUEL_DECK >> 6 == 1, won = any && !(ENCOUNTER & 1), dp = worth();
    u32 r = map_result();
    load();
    counting_ends(0, 0, DUEL_INFO >> 12);
    if (any) owe(dp);
    if (won) { earn(win_worth()); if (b_->victories < 9999) b_->victories++; if (b_->pending) store(); }
    if (won && !b_->pending) {
        if (++b_->wins >= wins_needed()) {
            u32 n = 0;
            while (n < data->bosses && b_->beaten >> n & 1) n++;    // first those never beaten, then in turn
            if (n >= data->bosses) { n = b_->round; b_->round = n + 1 < data->bosses ? n + 1 : 0; }
            b_->pending = n + 1; b_->called = 0;
        }
        store();
    }
    return r;
}

// ---- hooks inside the game's routines ----

static const u16 *quest_deck(void);
static u32 ours(void) { extern u32 mode(void); return MODE_NOW == ((u32)mode | 1); }
void make_deck(u32 deck) {                                          // 40 cards or more, so the game adds nothing against the player's own deck
    const u16 *c;
    counting_starts();
    if (ours() && b_->playing == BOSS) { STYLE = 0xF; c = data->boss[room->boss].cards; }
    else if (ours() && (b_->playing == QUEST || b_->playing == THEMED || b_->playing == PHARAOH || b_->playing == MASTER || b_->playing == RIVAL || b_->playing == VAGABOND || (b_->playing == EVENT_ && quest_deck()))) { STYLE = 0xF; c = quest_deck(); }
    else if (deck - 1 < LISTS) { c = data->list[deck]; STYLE = *c++; }
    else { game_deck(deck); return; }
    STYLE = (STYLE & 0xFFFF) | (*c & 0x8000 ? *c++ & 0x7FFF : STYLE == 0xF) << 16;     // our own ways of playing: ai.c
    while (*c) add_to_deck(1, card_id(*c++));
}
void make_our_pack(u16 *to, u32 type) {
    if (!ours() || b_->reward_from == CUP || !b_->card[0]) { make_pack(to, type); return; }
    for (u32 i = 0; i < PACK; i++) to[i] = card_id(b_->card[i]);
}

// The boss's Field Spell shows the boss's own field instead of the common one.
static const void *under_field(void);
#include "looks.h"
static u32 event_field(void), in_shadow(void);
static const void *dark_field(void), *night_city(void);
// After a battle the game asks for the number it kept, and it keeps four bits: 16 comes back as 0 and 17 as 1. Then the card itself tells.
static u32 lies_there(u32 number) {
    for (u32 p = 0; p < 2; p++) { const u8 *z = (const u8 *)0x0201900C + 0xD64 * p + 0x94 * 10; if ((*(const u32 *)z & 0x7FF) == number && z[6] & 2) return 1; }
    return 0;
}
const void *background(u32 n) {
    if (!n && lies_there(1193)) n = SANCTUARY_LOOK;
    if (!n && b_->mark == BLOCK_MARK && b_->mat - FIRST_MAT < looks->mats) return looks->mat[b_->mat - FIRST_MAT].picture;
    if (!n && b_->mark == BLOCK_MARK && b_->mat && b_->mat <= data->bosses) return data->boss[b_->mat - 1].picture;       // the mat the player chose
    if (!n && ours() && b_->playing == UNDER) return under_field();
    if (!n && ours() && b_->playing == EVENT_ && event_field()) return data->boss[event_field() - 1].picture;
    if (n && ours() && b_->playing == BOSS && n == look_of(card_id(data->boss[room->boss].field))) return data->boss[room->boss].picture;
    if (n == SANCTUARY_LOOK) return dark_field();
    if (n == SKYSCRAPER_LOOK || (n == (SKYSCRAPER_LOOK & 15) && lies_there(1228))) return night_city();
    if (!n && ours() && b_->playing == MASTER && in_shadow()) for (u32 i = 0; i < BOSSES; i++) if (data->boss[i].field == YAMI) return data->boss[i].picture;       // Yami Bakura's own
    if (n == TOON_LOOK)
        for (u32 i = 0; i < BOSSES; i++) if (data->boss[i].field == TOON_KINGDOM) return data->boss[i].picture;
    return ((const void *const *)0x081752AC)[n < TOON_LOOK ? n : 0];
}

// ---- rewards ----

static u32 card_owned(u32 n) { return TRUNK(n) & 0xFFFF; }
static u32 taken(u32 n, u32 count) { while (count--) if (b_->card[count] == n) return 1; return 0; }
static u32 pick(const u16 *list, u32 count, u32 fresh) {            // one not drawn yet; those never owned first, if `fresh`. 0 = none
    for (;; fresh = 0) {
        u32 fit = 0, chosen = 0;
        for (const u16 *c = list; *c; c++)
            if (!taken(*c, count) && !(fresh && card_owned(*c)) && !random_of(++fit)) chosen = *c;
        if (chosen || !fresh) return chosen;
    }
}
static void draw_reward(u32 n, u32 first) {
    const Boss *s = &data->boss[n];
    Block *b = b_;
    memset(b->card, 0, sizeof b->card);
    u32 i = 0;
    if (first || !random_of(3)) {                                  // never one a second time
        u32 c = pick(s->convergence, 0, 1);
        if (c && !card_owned(c)) b->card[i++] = c;
    }
    for (; i < PACK; i++) b->card[i] = pick(s->theme, i, 0);
    b->reward = OWED; b->reward_from = BOSS; b->reward_boss = n; b->first = first;
}

// ---- the Grand Championship ----

static const u8 PAIR[3][2][2] = {{{0, 1}, {2, 3}}, {{0, 2}, {1, 3}}, {{0, 3}, {1, 2}}};         // places in a group, by round

static u32 chance(u32 a, u32 b, u32 even) {                         // a match without the player: places in `who`
    u32 x = data->strength[b_->who[a]], y = data->strength[b_->who[b]];
    if (even && !random_of(12)) return EVEN;
    return random_of(x + y) < x ? FIRST : SECOND;
}
static u32 half_points(u32 group, u32 place) {                      // 2 for a win, 1 for a draw
    u32 n = 0;
    for (u32 r = 0; r < 3; r++) for (u32 m = 0; m < 2; m++) for (u32 s = 0; s < 2; s++)
        if (PAIR[r][m][s] == place) { u32 x = b_->result[group][r][m]; n += x == EVEN ? 1 : x == FIRST + s ? 2 : 0; }
    return n;
}
static u32 beat(u32 group, u32 x, u32 y) {
    for (u32 r = 0; r < 3; r++) for (u32 m = 0; m < 2; m++) for (u32 s = 0; s < 2; s++)
        if (PAIR[r][m][s] == x && PAIR[r][m][!s] == y) return b_->result[group][r][m] == FIRST + s;
    return 0;
}
// Places of a group from first to last: points; if just two are level, their own match; then the lot.
static void table(u32 group, u8 *to) {
    u8 p[4];
    for (u32 i = 0; i < 4; i++) p[i] = half_points(group, i), to[i] = i;
    for (u32 i = 0; i < 4; i++) for (u32 j = i + 1; j < 4; j++) {
        u32 x = to[i], y = to[j], level = 0;
        for (u32 k = 0; k < 4; k++) level += p[k] == p[x];
        u32 behind = p[y] > p[x];
        if (p[x] == p[y]) {
            if (level == 2 && beat(group, x, y)) behind = 0;
            else if (level == 2 && beat(group, y, x)) behind = 1;
            else behind = b_->lot[4 * group + y] < b_->lot[4 * group + x];
        }
        if (behind) to[i] = y, to[j] = x;
    }
}
static void pay_title(void);
static u32 cup_opponent(void) {                                     // place in `who` of the player's next one
    if (b_->cup == CUP_SEMI) return b_->semi[0] ? b_->semi[0] : b_->semi[1];
    if (b_->cup == CUP_FINAL) return b_->finalist[1];
    return PAIR[b_->cup_round][0][1];
}
static u32 matches_left(u32 result) {                               // the group round's other matches, then the next round
    Block *b = b_;
    u32 r = b->cup_round;
    b->result[0][r][0] = result;
    b->result[0][r][1] = chance(PAIR[r][1][0], PAIR[r][1][1], 1);
    for (u32 m = 0; m < 2; m++) b->result[1][r][m] = chance(4 + PAIR[r][m][0], 4 + PAIR[r][m][1], 1);
    return ++b->cup_round == 3;
}
static void finish_without_player(u32 a, u32 x, u32 y) { b_->champion = chance(a, chance(x, y, 0) == FIRST ? x : y, 0) == FIRST ? a : x; }
// One of the player's matches is decided: FIRST won, SECOND lost, EVEN. What is said next, or 0.
static u32 cup_result(u32 how) {
    Block *b = b_;
    u8 t[2][4];
    switch (b->cup) {
    case CUP_GROUPS:
        if (!matches_left(how)) return 0;
        table(0, t[0]); table(1, t[1]);
        if (t[0][0] == 0) b->semi[0] = 4 + t[1][1], b->semi[1] = 0, b->finalist[0] = 4 + t[1][0], b->finalist[1] = t[0][1];
        else if (t[0][1] == 0) b->semi[0] = 4 + t[1][0], b->semi[1] = 0, b->finalist[0] = t[0][0], b->finalist[1] = 4 + t[1][1];
        else {                                                      // out: the others go on by themselves
            u32 one = chance(t[0][0], 4 + t[1][1], 0) == FIRST ? t[0][0] : 4 + t[1][1];
            finish_without_player(one, 4 + t[1][0], t[0][1]);
            b->cup = CUP_OVER;
            return S_GROUPS_OUT;
        }
        b->cup = CUP_SEMI;                                          // finalist holds the other semi-final until it is played
        return S_GROUPS_IN;
    case CUP_SEMI:
        if (how == EVEN) return 0;                                  // replayed
        b->finalist[1] = chance(b->finalist[0], b->finalist[1], 0) == FIRST ? b->finalist[0] : b->finalist[1];
        b->finalist[0] = 0;
        if (how == FIRST) { b->cup = CUP_FINAL; return S_FINAL; }
        b->champion = chance(b->semi[0], b->finalist[1], 0) == FIRST ? b->semi[0] : b->finalist[1];
        b->cup = CUP_OVER;
        return S_OUT;
    case CUP_FINAL:
        if (how == EVEN) return 0;
        if (++b->final[how - FIRST] < 2) return 0;
        b->cup = CUP_OVER;
        b->champion = how == FIRST ? 0 : b->finalist[1];
        if (how == SECOND) return S_SECOND;
        if (b->titles < 99) b->titles++;
        earn(city_title()); pay_title();
        b->reward = OWED; b->reward_from = CUP; b->first = 0;
        return S_CHAMPION;
    }
    return 0;
}

// As the game counts a day on after a duel.
static void end_day(void) {
    TODAY = TODAY + 1;
    DAILY = DAILY & ~0x10;
    day_over_1(); day_over_2();
    ENCOUNTER = ENCOUNTER & ~1;
}

#include "screen.c"
static void more_store(volatile u8 *to, u32 counter) {
    mo->mark = MORE_MARK; mo->counter = counter; mo->sum = sum_of(mo, sizeof *mo - 4);
    for (u32 i = 0; i < sizeof *mo; i++) to[i] = ((u8 *)mo)[i];
}
// That of the block in use. If it has none (builds up to 0.11 write only the block), the newest good one: nothing is paid twice then.
static void more_load(void) {
    More m; u32 best = 0;
    memset(mo, 0, sizeof *mo);
    for (u32 copy = 0; copy < 2; copy++) {
        volatile u8 *f = (volatile u8 *)BLOCK_AT(copy) + sizeof(Block);
        for (u32 i = 0; i < sizeof m; i++) ((volatile u8 *)&m)[i] = f[i];
        if (m.mark != MORE_MARK || m.sum != sum_of(&m, sizeof m - 4)) continue;
        u32 fits = m.counter == b_->counter ? 0xFFFFFFFF : m.counter;
        if (fits > best) best = fits, memcpy(mo, &m, sizeof m);
    }
}
#include "converge.c"
#include "opening.c"
static const u16 *quest_deck(void) { return b_->playing == RIVAL ? rival_deck()->cards : b_->playing == VAGABOND ? vagabond()->duel.cards : b_->playing == EVENT_ ? bout_now()->cards : b_->playing == MASTER ? master_duel(room->ware)->cards : b_->playing == PHARAOH ? trial_duel()->cards : b_->playing == THEMED ? city->duel[room->ware].cards : stage_of(room->ware)->cards; }
void trim_deck(u32 p) { if (!ours() || (b_->playing != RIVAL && (b_->playing != VAGABOND || room->ware != LEADER))) game_trims(p); }          // the Nameless Duelist and the leader of the Vagabonds need not keep to the limits
static u32 win_worth(void) { return city->win; }
static u32 city_title(void) { return city->title; }

// ---- the duel ----

static void begin_duel(u32 what) {
    Block *b = b_;
    u32 duelist, deck;
    if (what == BOSS) duelist = data->boss[room->boss].duelist, deck = data->boss[room->boss].deck;
    else if (what == CHALLENGE) duelist = city->challenge[b->challenge].duelist, deck = city->challenge[b->challenge].deck;
    else if (what == UNDER) duelist = under_who(room->ware), deck = under_deck(room->ware), b->wager = room->ware + 1;
    else if (what == QUEST) duelist = stage_of(room->ware)->duelist, deck = stage_of(room->ware)->deck;
    else if (what == THEMED) duelist = city->duel[room->ware].duelist, deck = city->duel[room->ware].deck;
    else if (what == EVENT_) duelist = bout_now()->duelist, deck = bout_now()->deck;
    else if (what == MASTER) duelist = master_duel(room->ware)->duelist, deck = master_duel(room->ware)->deck;
    else if (what == RIVAL) duelist = rival_duel()->duelist, deck = rival_deck()->deck;
    else if (what == VAGABOND) duelist = vagabond()->duel.duelist, deck = vagabond()->duel.deck;
    else if (what == PHARAOH) duelist = trial_duel()->duelist, deck = trial_duel()->deck;
    else duelist = b->who[cup_opponent()], deck = deck_of(duelist, 0) & 0xFF;
    room->opponent = duelist; room->placed = 0;
    b->playing = what;
    store();
    DUEL_DECK = (deck & 31) << 1;
    DUEL_MATCH = 5;
    DUEL_INFO = duelist << 12;
    ENCOUNTER = ENCOUNTER & ~1;
    if (what == RIVAL || what == VAGABOND) room->opponent = 0;                          // nobody the records know
}
// The boss's Field Spell lies there once the hands are dealt, before anybody can act: face-down, then turned over by the game's own
// commands, which draw it and its background. From then on it is a card like any other.
static void begin_with_points(u32 p, u32 n) {                       // by the game's own commands: they draw the number too
    u32 now = SIDE(p, 0, u16);
    if (n > now) gain(p, n - now); else if (n && n < now) damage(p, now - n);
}
static void field_spell(void) {
    if (room->placed || b_->playing == CUP || b_->playing == QUEST || b_->playing == THEMED || b_->playing == PHARAOH || b_->playing == MASTER || b_->playing == RIVAL || b_->playing == VAGABOND || SEQUENCE != 2 || SIDE(0, HAND, u8) < 5 || SIDE(1, HAND, u8) < 5 || ORDERS) return;
    room->placed = 1;
    if (b_->playing == UNDER) { take_stake(); return; }
    if (b_->playing == CHALLENGE) {
        const Challenge *c = &city->challenge[b_->challenge];
        begin_with_points(0, c->you);
        begin_with_points(1, c->foe);
        if (c->start) { u32 card = c->start | 0x1000; special_summon(1, &card, 1, 0); }
        return;
    }
    if (b_->playing == EVENT_) {
        const Bout *d = bout_now();
        begin_with_points(0, d->you); begin_with_points(1, d->foe);
        if (d->start) { u32 card = d->start | 0x1000; special_summon(1, &card, 1, 0); }
        return;
    }
    if (b_->rematch == 2) begin_with_points(1, city->ladder_points[b_->ladder]);
    if (b_->rematch == 3) begin_with_points(0, events->trial[room->boss].you), begin_with_points(1, events->trial[room->boss].foe);
    const Boss *s = &data->boss[room->boss];
    if (!s->field) return;
    volatile u16 *z = &FIELD_ZONE(1);
    for (u32 i = 0; i < 0x94 / 2; i++) z[i] = 0;
    z[0] = s->field | 0x1000; z[2] = 3; z[0x92 / 2] = 0x07C0;
    order(0x807F, 10, 0, 0);
    order(0x8011, look_of(card_id(s->field)), 1, 0);
}
static void duel_over(void) {
    Block *b = b_;
    u32 how = DUEL_DECK >> 6, what = b->playing, number = 0;
    b->playing = NOBODY;
    if (!how) how = 2;
    if (what == BOSS) {
        u32 n = room->boss;
        number = S_BOSS + LINES * n + (how == 1 ? BEATEN : how == 2 ? WINS : DRAW);
        if (how == 1) {
            u32 first = !(b->beaten >> n & 1);
            draw_reward(n, first);
            b->beaten |= 1 << n;
            if (b->times[n] < 255) b->times[n]++;
            earn(first ? city->boss_first : city->boss_again); pay_dp(first ? DP_BOSS_FIRST : DP_BOSS_AGAIN);
            if (b->times[n] == 5) { number = S_BOSS + LINES * n + FRIEND; earn(city->friend_); pay_dp(DP_FRIEND); }
            if (b->rematch == 2) {
                earn(city->ladder); pay_dp(DP_LADDER);
                number = S_STEP;
                if (++b->ladder >= city->steps) { b->ladder = 0; if (b->crowns < 99) b->crowns++; earn(city->ladder_done); pay_dp(DP_LADDER_DONE); number = S_LADDER; }
            }
            if (b->rematch == 3 && !(mo->trials >> n & 1)) mo->trials |= 1u << n, gain_dp(events->trial[n].dp);
            if (!b->rematch) b->pending = b->wins = 0;              // the next wins count for the next boss
        }
        end_day();
        store();
        song(how == 1 ? 0x18 : 0x19);
        say(number, how == 1 ? TO_PACK : TO_MAP);
        return;
    }
    if (what == UNDER) { settle(how); return; }
    if (what == QUEST) { quest_over(how); return; }
    if (what == THEMED) { themed_over(how); return; }
    if (what == EVENT_) { event_over(how); return; }
    if (what == MASTER) { master_over(how); return; }
    if (what == RIVAL) { rival_over(how); return; }
    if (what == VAGABOND) { vagabond_over(how); return; }
    if (what == PHARAOH) { pharaoh_over(how); return; }
    if (what == CHALLENGE) {
        u32 i = b->challenge;
        const Challenge *c = &city->challenge[i];
        if (how == 1) {
            u32 first = !challenge_won(i);
            earn(first ? city->challenge_first : city->challenge_again); pay_dp(first ? DP_CHALLENGE_FIRST : DP_CHALLENGE_AGAIN);
            if (first) draw_pack(city->shop[c->pack].cards, c->prize, city->shop[c->pack].look, CHALLENGE);
            challenge_done(i);
        }
        end_day();
        store();
        song(how == 1 ? 0x18 : 0x19);
        go(P_SAY);
        room->after = b->reward == OWED ? TO_PACK : TO_MAP; room->step = 1;
        MESSAGE = line_of(room->opponent, how + 2);
        return;
    }
    if (how == 1) earn(city->match), pay_dp(DP_CHAMPIONSHIP_MATCH);
    room->answer = cup_result(how);
    if (!cup_running()) end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    MESSAGE = line_of(room->opponent, how + 2);                     // their own words; then what it means for the Championship
    u32 next = room->answer;
    go(P_SAY);
    room->answer = next; room->after = TO_RESULT; room->step = 1;
    MESSAGE = line_of(room->opponent, how + 2);
}

static void to_the_duel(void);
static void after(void) {
    Block *b = b_;
    switch (room->after) {
    case TO_MAP: new_mode(MAP_NEW_DAY); break;
    case TO_WEEK: go(P_WEEK); break;
    case TO_CUP: go(P_CUP); break;
    case TO_DUEL: to_the_duel(); break;
    case TO_PACK: if (b->reward_from == SINGLE || b->reward_from == MANY) { room->merchant = 255; give(); go(P_GOT); } else go(P_PACK); break;
    case TO_DONE: go(P_DONE); break;
    case TO_TALKED: quest_talked(); break;
    case TO_TRIAL: go(P_TRIAL); break;
    case TO_MASTER: { u32 i = room->ware; go(P_MASTERS); room->cursor = i; break; }
    case TO_EVENT: room->boss = room->ware < events->weekly ? 0 : 2 + room->ware - events->weekly; go(P_EVENT); break;
    case TO_ENDING: say(city->pharaoh->ending, TO_PACK); break;
    case TO_RESULT:
        if (room->answer) say(room->answer, b->reward == OWED ? TO_PACK : cup_running() ? TO_CUP : TO_MAP);
        else go(cup_running() ? P_CUP : P_WEEK);
        break;
    }
}

u32 mode(void) {
    switch (room->page) {
    case P_SAY:
        if (!room->step) { MESSAGE = SPEECH + 6 * room->answer; room->step = 1; }
        if (dialogue()) after();
        break;
    case P_DUEL:
        field_spell();
        if (duel_step()) { new_step(); duel_over(); counting_ends(1, 0, room->opponent); }
        break;
    case P_PACK:
        if (!room->step) {
            Block *b = b_;
            b->owned = owned(); b->reward = GIVING; store();
            PACK_TYPE = b->reward_from == BOSS ? data->boss[b->reward_boss].look : b->reward_from == CUP ? 0 : b->reward_look;
            room->step = 1;
        }
        if (pack_step()) {
            new_step();                                             // the cards are in the game's save now
            b_->reward = NOTHING; store();
            new_mode(MAP_NEW_DAY);
        }
        break;
    default:
        screen();
    }
    return 0;
}

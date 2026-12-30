// The Battle City screen: rank, achievements, challenges, the Champion's Ladder, the shop, collections, the duel mat. Part of screen.c.

typedef struct { const char *name; u16 from; u16 spare; } Rank;
typedef struct { const char *name, *text; u8 duelist, deck, rule, what; u16 you, foe, start, prize; u8 pack, spare[3]; } Challenge;
typedef struct { const char *name; const u16 *cards; u8 look, boss; u16 price; } Shop;   // boss: + 1, 0 = open to everybody
typedef struct { const char *name; const u16 *cards; } Collection;
struct City {
    u8 win, boss_first, boss_again, challenge_first, challenge_again, match, title, ladder, ladder_done, friend_, collection, ranks, challenges, packs, collections, steps;
    const Rank *rank; const Challenge *challenge; const Shop *shop; const Collection *set;
    u8 order[16]; u16 ladder_points[16];
    const struct Economy *economy;
    const struct Quest *quest; u32 quests;
    const struct Progression *progress;
    const struct ThemedDuel *duel; u8 duels, spare; u16 duel_opens;
    const struct Pharaoh *pharaoh;
    const struct Events *events;
    const struct Master *master; u32 masters;
    const void *const *own_field;                                   // the duel fields under Dark Sanctuary and Skyscraper
    const struct ThemedDuel *rival; u8 rivals, rival_every; u16 rival_again; const u16 *rival_pool; u32 rival_decks;            // rival.c
    const struct Vagabond *vagabond; u16 vagabonds, vagabond_first, vagabond_again, spare_4;                                   // vagabonds.c
    const struct Catalogue *catalogue;                              // the last one: make_wwe.py fills it in when everything else is laid down
};
#define city (data->city)
enum { FREE, NO_SPELLS, NO_TRAPS, LOW, NO_FUSION, OF_TYPE, OF_ATTRIBUTE, SINGLES, ONE_ATTRIBUTE, ONE_TYPE, WEAK, COMMON_ONLY };
#define STAT(n) (((const u32 *)0x08C00000)[n])
#define LAST_CARD 1240

#include "economy.h"
#include "progress.h"
#include "catalogue.h"
#include "events.h"

// ---- counting ----

static u32 bits(u32 v) { u32 n = 0; for (; v; v &= v - 1) n++; return n; }
static u32 rank(void) { u32 r = city->ranks - 1; while (r && b_->points < city->rank[r].from) r--; return r; }
static void earn(u32 n) {
    b_->points = b_->points + n > 9999 ? 9999 : b_->points + n;
}
static u32 length(const u16 *l) { u32 n = 0; while (l[n]) n++; return n; }
static u32 have(const u16 *l) { u32 n = 0; for (; *l; l++) n += card_owned(*l) != 0; return n; }
static u32 different(void) { u32 n = 0; for (u32 i = 1; i <= LAST_CARD; i++) n += card_owned(i) != 0; return n; }
static u32 most(void) { u32 n = 0; for (u32 i = 0; i < data->bosses; i++) if (b_->times[i] > n) n = b_->times[i]; return n; }

// How many cards of the player's deck are against the rule.
static u32 bit(const u8 *b, u32 n);
static u32 against(u32 rule, u32 what) {
    u32 n = 0; u8 of[32];                                           // of: monsters of each Attribute or Type; all but the largest group are too many
    memset(of, 0, sizeof of);
    for (u32 i = 1; rule && i <= LAST_CARD; i++) {
        u32 t = TRUNK(i), s = STAT(i), type = s >> 20 & 31, main = t >> 10 & 3, extra = t >> 14 & 3, both = main + extra;
        if (!both) continue;
        u32 monster = type < 21;
        switch (rule) {
        case NO_SPELLS: if (type == 22) n += main; break;
        case NO_TRAPS: if (type == 21) n += main; break;
        case LOW: if (monster && (s >> 25 & 15) > 4) n += main; break;
        case NO_FUSION: n += extra; break;
        case OF_TYPE: if (monster && type != what) n += both; break;
        case OF_ATTRIBUTE: if (monster && s >> 29 != what) n += both; break;
        case SINGLES: n += both - 1; break;
        case ONE_ATTRIBUTE: if (monster) of[s >> 29] += both, n += both; break;
        case ONE_TYPE: if (monster) of[type] += both, n += both; break;
        case WEAK: if (monster && (s >> 9 & 511) > 150) n += main; break;
        case COMMON_ONLY: if (!bit(city->progress->common, i)) n += both; break;
        }
    }
    u32 most_ = 0; for (u32 i = 0; i < 32; i++) if (of[i] > most_) most_ = of[i];
    n -= most_;
    return n;
}

static u32 challenges_won(void);
typedef struct { const char *name; u16 is, need; } Goal;
#define GOALS 14
static void goal(u32 i, Goal *g) {
    static const char *const NAME[GOALS] = {"First light in the shadows", "Shadow Slayer", "Ten victories", "Fifty victories", "Hundred victories", "Grand Champion", "Dynasty",
        "Challenger", "Nothing holds you", "Top of the Ladder", "Old rivals", "Collector", "Museum", "Convergence Master"};
    static const u16 NEED[GOALS] = {1, 0, 10, 50, 100, 1, 3, 5, 0, 1, 5, 400, 900, 0};
    const Block *b = b_;
    g->name = NAME[i]; g->need = NEED[i];
    switch (i) {
    case 0: g->is = bits(b->beaten); break;
    case 1: g->is = bits(b->beaten); g->need = data->bosses; break;
    case 2: case 3: case 4: g->is = b->victories; break;
    case 5: case 6: g->is = b->titles; break;
    case 7: g->is = challenges_won(); break;
    case 8: g->is = challenges_won(); g->need = 14; break;           // as many as there were when it was new
    case 9: g->is = b->crowns; break;
    case 10: g->is = most(); break;
    case 11: case 12: g->is = room->different; break;
    default: g->is = 0; g->need = 41; for (u32 n = 1087; n <= 1128; n++) if (n != TOON_KINGDOM) g->is += card_owned(n) != 0;
    }
}

// ---- the pages ----

#define ROWS 9
static u32 events_open(void), tasks_done(void), challenge_won(u32 i), event_news(void), event_ready(void), trial_ready(u32 i), tasks_look(void), tasks_begin(void);
enum { P_CITY = P_FIRST + 1, P_GOALS, P_CHALLENGES, P_LADDER, P_PLACES, P_SETS, P_MAT, P_BACK, P_QUESTS, P_MERCHANT, P_UNDER, P_ASK, P_DONE, P_GOT, P_QUEST, P_RECORDS, P_NEWS_, P_PROFILE, P_TITLES, P_FEATS, P_TRACKS, P_THEMED, P_TRIAL, P_RECIPES, P_RECIPE, P_CONTENT, P_LOAD, P_NAME, P_SURE, P_CATALOGUE, P_THEMES, P_FILTERS, P_WORD, P_CARDS, P_CARD, P_WHERE, P_EVENTS, P_EVENT, P_TRIALS, P_TASKS, P_MASTERS, P_STAKE, P_RISE };
_Static_assert(P_NEWS_ == P_NEWS, "wwe.c");
enum { M_THEMED = 8, M_PROFILE, M_EVENTS, M_TASKS, M_TRIALS, M_CATALOGUE, M_MASTERS, MENUS };                 // lines of the first page behind the ones with a page of their own order
#define SHOWN_MENUS 10
#define BACKS (looks->backs)
static u32 progress_rows(void);
static const char *worn(void);
static u32 level(void);
static u32 rows(void) {
    if (room->page == P_THEMED) return city->duels;
    if (room->page == P_MASTERS) return city->masters;
    if (room->page == P_STAKE || room->page == P_RISE) return 0;
    if (room->page >= P_EVENTS) return room->page == P_EVENTS ? 2 + events->once : room->page == P_TRIALS ? data->bosses : 0;
    if (room->page == P_TRIAL || room->page >= P_RECIPES) return 0;
    if (room->page >= P_RECORDS) return progress_rows();
    switch (room->page) {
    case P_CITY: return MENUS;
    case P_BACK: return BACKS;
    case P_QUESTS: return city->quests + 1;                         // and the Pharaoh's Challenge
    case P_GOALS: return GOALS;
    case P_CHALLENGES: return city->challenges;
    case P_LADDER: return city->steps;
    case P_MERCHANT: return wares();
    case P_UNDER: return economy->tiers;
    case P_SETS: return city->collections;
    case P_MAT: return 1 + data->bosses + looks->mats;
    }
    return 0;
}
static u32 part(u32 x, u32 y, u32 c, u32 a, u32 b) { x = number(x, y, c, a); x = text(x, y, c, "/"); return number(x, y, c, b); }
static u32 all_beaten(void) { return bits(b_->beaten) >= data->bosses; }
static u32 quest_open(u32 q);
static u32 quest_done(u32 q);
static u32 themed_open(u32 i);
static u32 legacy(void);
static u32 master_ready(u32 i);
static u32 attempt_runs(void);
static u32 gods_won(void);
static u32 invited(void);
static u32 earned(u32 by, u32 what) {                               // a mat or a back of looks.toml
    switch (by) {
    case FROM_RANK: return rank() >= what;
    case FROM_PHARAOH: return legacy();
    case FROM_MASTER: return mo->masters >> what & 1;
    case FROM_QUEST: return quest_done(what);
    case FROM_THEMED: return (b_->themed & what) == what;
    case FROM_RIVAL: return mo->rival >= what;
    case FROM_TITLE: return b_->titles != 0;
    }
    return b_->crowns != 0;
}
static u32 back_open(u32 i) { return earned(looks->back[i].by, looks->back[i].what); }
static const Mat *mat_of(u32 row) { return row > data->bosses ? &looks->mat[row - 1 - data->bosses] : 0; }           // 0: the game's own or a boss's
static u32 mat_number(u32 row) { return row > data->bosses ? FIRST_MAT + row - 1 - data->bosses : row; }              // as the save has it
static u32 mat_open(u32 i) { const Mat *m = mat_of(i); return m ? earned(m->by, m->what) : !i || b_->beaten >> (i - 1) & 1; }
static u32 looks_open(u32 page) { u32 n = 0; for (u32 i = 0, all = page == P_MAT ? 1 + data->bosses + looks->mats : BACKS; i < all; i++) n += page == P_MAT ? mat_open(i) : back_open(i); return n; }
static u32 looks_all(u32 page) { return page == P_MAT ? 1 + data->bosses + looks->mats : BACKS; }

// How it will look: a piece of the field with two cards on it, upright and lying, on a layer behind ours.
enum { SHOW_X = 162, SHOW_Y = 19 };
static u32 dot(const u8 *tiles, u32 x, u32 y) { return tiles[32 * (y / 8 * 4 + x / 8) + y % 8 * 4 + x % 8 / 2] >> 4 * (x & 1) & 15; }
static void sample(const u8 *mat, const Back *b) {
    volatile u16 *t = (volatile u16 *)0x06008000, *map = (volatile u16 *)0x0600F000, *colour = (volatile u16 *)0x05000000;
    const u8 *cards = (const u8 *)(b->tiles ? b->tiles : OWN_BACK);
    for (u32 i = 0; i < 0x400; i++) map[i] = 0;
    for (u32 y = 0; y < 10; y++) for (u32 x = 0; x < 9; x++) map[32 * y + x] = 9 * y + x + 1;
    for (u32 i = 0; i < 32; i++) t[i] = 0;
    for (u32 y = 0; y < 80; y++) for (u32 x = 0; x < 72; x += 2) {
        u32 v = 0;
        for (u32 k = 0; k < 2; k++) {
            u32 c = 0, X = x + k;
            if (y - 24 < 32) { if (X - 2 < 32) c = dot(cards, X - 2, y - 24); else if (X - 37 < 32) c = dot(cards + 3 * 512, X - 37, y - 24); }
            v |= (c ? 80 + c : 64 + dot(mat + 0x30, X & 31, y & 31)) << 8 * k;
        }
        t[32 + 32 * (y / 8 * 9 + x / 8) + y % 8 * 4 + x % 8 / 2] = v;
    }
    for (u32 i = 0; i < 16; i++) colour[64 + i] = ((const u16 *)(mat + 8))[i], colour[80 + i] = b->colour[i];
    REG(0x0A) = 0x1E89; REG(0x14) = -SHOW_X & 511; REG(0x16) = -SHOW_Y & 511; REG(0x50) = 0xE3;
}
static void draw_looks(u32 page, u32 here) {                        // beside the list
    const Block *b = b_;
    const Mat *m = page == P_MAT ? mat_of(here) : b->mat - FIRST_MAT < looks->mats ? &looks->mat[b->mat - FIRST_MAT] : 0;
    u32 open = page == P_MAT ? mat_open(here) : back_open(here), boss = page == P_MAT ? here : b->mat;
    frame(158, 15, 78, 107);
    if (!m && page == P_MAT && !open) text(192, 54, GREY, "?");
    else {
        fill(SHOW_X - 1, SHOW_Y - 1, 72, 80, NONE);
        sample(m ? m->picture : !boss || boss > data->bosses ? *(const u8 *const *)0x081752AC : data->boss[boss - 1].picture, &looks->back[page == P_BACK ? here : b->back < BACKS ? b->back : 0]);
    }
    if ((page == P_MAT ? mat_number(here) : here) == (page == P_MAT ? b->mat : b->back)) text(166, 107, GREEN, "in use"); else text(166, 107, open ? WHITE : GREY, open ? "A Choose" : "not yet yours");
    text(10, 131, open ? GREY : YELLOW, !open ? page == P_BACK ? looks->back[here].how : m ? m->how : "Beat one more boss of the Shadows." : page == P_MAT ? "Lies there until a Field Spell does." : "The backs of all cards in a duel.");
    help(open ? "A Choose     B Back" : "B Back");
}
#define THEMED_WON 0x1FF                                            // of Block.themed; the bits above are free
static const Stage *stage_of(u32 q);
static u32 set_state(u32 i) { return b_->sets >> i & 1 ? 2 : have(city->set[i].cards) == length(city->set[i].cards); }     // 1 complete, 2 rewarded

static void draw_city(void) {
    static const char *const NAME[] = {"BATTLE CITY", "ACHIEVEMENTS", "CHALLENGES", "CHAMPION'S LADDER", "", "COLLECTIONS", "DUEL MAT", "CARD BACKS"};
    static const char *const MENU[] = {"Achievements", "Challenges", "Champion's Ladder", "Merchants", "Collections", "Duel Mat", "Card Backs", "God Card Quests", "Themed Duelists", "Duelist Profile", "Events", "Weekly Tasks", "Boss Trials", "Card Catalogue", "Card Masters"};
    Block *b = b_;
    u32 page = room->page, here = room->cursor, all = rows(), top = here < ROWS - 1 || all <= ROWS ? 0 : here + 2 > all ? all - ROWS : here + 2 - ROWS;
    title(NAME[page - P_CITY]);
    balance();
    if (page == P_CITY) {
        u32 r = rank();
        frame(4, 15, 232, 38);
        text(10, 19, GREY, "Rank"); text(60, 19, YELLOW, city->rank[r].name); if (worn()) text_right(230, 19, WHITE, worn());
        text(10, 30, GREY, "Record"); { u32 x = number(60, 30, WHITE, b->points); x = text(x + 3, 30, WHITE, "points");
            if (r + 1u < city->ranks) { x = number(x + 8, 30, GREY, city->rank[r + 1].from - b->points); text(x + 3, 30, GREY, "to the next rank"); } }
        text(10, 41, GREY, "Balance"); { u32 x = number(60, 41, WHITE, b->dp); text(x + 3, 41, WHITE, "Duelist Points (DP)"); }
        frame(4, 55, 232, 92);
        top = here < SHOWN_MENUS - 1 || MENUS <= SHOWN_MENUS ? 0 : here + 2 > MENUS ? MENUS - SHOWN_MENUS : here + 2 - SHOWN_MENUS;
        if (top) text(228, 57, GREY, "^");
        if (top + SHOWN_MENUS < MENUS) text(228, 138, GREY, "v");
        for (u32 i = top; i < top + SHOWN_MENUS; i++) {
            u32 y = 57 + 9 * (i - top), c = i == here ? YELLOW : WHITE;
            if (i == here) text(10, y, YELLOW, ">");
            text(20, y, c, MENU[i]);
            switch (i) {
            case 0: { u32 n = 0; for (u32 k = 0; k < GOALS; k++) { Goal g; goal(k, &g); n += g.is >= g.need; } part(150, y, GREY, n, GOALS); break; }
            case 1: part(150, y, GREY, challenges_won(), city->challenges); break;
            case M_EVENTS: { u32 n = events_open(); if (n) { u32 x = number(150, y, YELLOW, n); text(x + 3, y, YELLOW, "open"); } break; }
            case M_TASKS: part(150, y, GREY, tasks_done(), 3); break;
            case M_TRIALS: part(150, y, GREY, bits(mo->trials), data->bosses); break;
            case 2: if (all_beaten()) part(150, y, GREY, b->ladder, city->steps); else text(150, y, GREY, "beat all bosses"); break;
            case 4: part(150, y, GREY, bits(b->sets), city->collections); break;
            case 5: part(150, y, GREY, looks_open(P_MAT), looks_all(P_MAT)); break;
            case 6: part(150, y, GREY, looks_open(P_BACK), looks_all(P_BACK)); break;
            case M_THEMED: part(150, y, GREY, bits(b->themed & THEMED_WON), city->duels); break;
            case M_CATALOGUE: part(150, y, GREY, room->different, catalogue->cards); break;
            case M_MASTERS: part(150, y, GREY, bits(mo->masters), city->masters); break;
            case M_PROFILE: { u32 x = text(150, y, GREY, "Level"); number(x + 3, y, GREY, level()); break; }
            case 7: { u32 n = 0; for (u32 q = 0; q < city->quests; q++) n += quest_done(q); part(150, y, GREY, n + legacy(), city->quests + 1); break; }
            }
        }
        help("A Choose     B Back");
        return;
    }
    u32 look = page == P_MAT || page == P_BACK;
    frame(4, 15, look ? 151 : 232, 107); frame(4, 125, 232, 21);
    for (u32 i = top; i < all && i < top + ROWS; i++) {
        u32 y = 19 + 11 * (i - top), c = i == here ? YELLOW : WHITE;
        if (i == here) text(8, y, YELLOW, ">");
        switch (page) {
        case P_GOALS: { Goal g; goal(i, &g);
            u32 done = g.is >= g.need;
            text(18, y, i == here ? YELLOW : done ? WHITE : GREY, g.name);
            if (done) text_right(230, y, GREEN, "done"); else part(190, y, GREY, g.is, g.need);
            break; }
        case P_CHALLENGES:
            text(18, y, c, city->challenge[i].name); text(138, y, GREY, data->duelist[city->challenge[i].duelist]);
            if (challenge_won(i)) text_right(230, y, GREEN, "won");
            break;
        case P_LADDER: { u32 n = i - 0;
            text(18, y, n == b->ladder ? YELLOW : n < b->ladder ? WHITE : GREY, data->boss[city->order[n]].name);
            { u32 x = number(140, y, GREY, city->ladder_points[n]); text(x + 3, y, GREY, "LP"); }
            if (n < b->ladder) text_right(230, y, GREEN, "won"); else if (n == b->ladder) text_right(230, y, YELLOW, "next");
            break; }
        case P_SETS: { u32 s = set_state(i);
            text(18, y, i == here ? YELLOW : s ? WHITE : GREY, city->set[i].name);
            if (s) text_right(230, y, s == 1 ? YELLOW : GREEN, s == 1 ? "complete!" : "done"); else part(180, y, GREY, have(city->set[i].cards), length(city->set[i].cards));
            break; }
        case P_MAT: { u32 open = mat_open(i); const Mat *m = mat_of(i);
            text(18, y, i == here ? YELLOW : mat_number(i) == b->mat ? GREEN : open ? WHITE : GREY, !i ? "Standard" : m ? m->name : open ? data->boss[i - 1].pack : "? ? ?");
            break; }
        case P_BACK: text(18, y, i == here ? YELLOW : i == b->back ? GREEN : back_open(i) ? WHITE : GREY, looks->back[i].name); break;
        }
    }
    if (look) draw_looks(page, here);
    if (top) text(look ? 147 : 228, 16, GREY, "^");
    if (top + ROWS < all) text(look ? 147 : 228, 113, GREY, "v");
    switch (page) {
    case P_GOALS: text(10, 131, GREY, "Championships, Ladders:"); { u32 x = number(150, 131, WHITE, b->titles); x = text(x, 131, WHITE, ", "); number(x, 131, WHITE, b->crowns); } help("B Back"); break;
    case P_CHALLENGES: { const Challenge *q = &city->challenge[here];
        u32 wrong = against(q->rule, q->what);
        text(10, 126, WHITE, q->text);
        if (DECK_SIZE < 40) text(10, 136, RED, "Your deck is not ready.");
        else if (wrong) { u32 x = number(10, 136, RED, wrong); text(x + 3, 136, RED, wrong == 1 ? "card of your deck is against it." : "cards of your deck are against it."); }
        else text(10, 136, GREEN, "Your deck fits.");
        help("A Duel (takes the day)     B Back"); break; }
    case P_LADDER:
        if (all_beaten()) text(10, 131, GREY, "A defeat costs only the day."); else text(10, 131, RED, "Opens once every boss was beaten.");
        help(DECK_SIZE < 40 ? "Your deck is not ready.     B Back" : "A Next step (takes the day)     B Back"); break;
    case P_SETS: text(10, 131, GREY, "Own one of each card."); { u32 x = number(130, 131, WHITE, city->collection); x = text(x + 3, 131, WHITE, "points, "); x = number(x, 131, WHITE, economy->dp[DP_COLLECTION]); text(x + 3, 131, WHITE, "DP each"); } help("A Take the points     B Back"); break;
    }
}

// ---- what is chosen ----

enum { DO_CITY = DO_DUEL + 1, DO_PAGE, DO_CHALLENGE, DO_LADDER, DO_ASK, DO_PAY, DO_DONE, DO_QUEST, DO_SHOP, DO_RECALL, DO_THEMED, DO_TRIAL, DO_RECIPES, DO_CATALOGUE };
static u32 progress_choice(void);
static u32 city_choice(void) {                                      // A was pressed. -> what to leave for, 0 = refused, 99 = done here
    Block *b = b_;
    u32 i = room->cursor;
    if (room->page == P_MASTERS) return master_ready(i) ? DO_DUEL : 0;
    if (room->page == P_STAKE || room->page == P_RISE) return DO_DUEL;
    if (room->page >= P_EVENTS) return room->page == P_EVENTS ? DO_PAGE : room->page == P_EVENT ? (event_ready() ? DO_DUEL : 0) : room->page == P_TRIALS ? (trial_ready(i) ? DO_DUEL : 0) : 0;
    if (room->page == P_THEMED) return themed_open(i) && DECK_SIZE >= 40 && b->reward == NOTHING ? DO_THEMED : 0;
    if (room->page == P_TRIAL) return DECK_SIZE >= 40 && (attempt_runs() || b->reward == NOTHING) ? DO_TRIAL : 0;
    if (room->page >= P_RECORDS) return progress_choice();
    switch (room->page) {
    case P_CITY: return DO_PAGE;
    case P_QUESTS: if (i == city->quests) return legacy() ? DO_TRIAL : 0; return quest_done(i) && quest_open(i) ? DO_RECALL : 0;
    case P_QUEST: return stage_of(room->ware)->cards && (DECK_SIZE < 40 || b->reward != NOTHING) ? 0 : DO_QUEST;
    case P_CHALLENGES: return DECK_SIZE < 40 || against(city->challenge[i].rule, city->challenge[i].what) ? 0 : DO_CHALLENGE;
    case P_LADDER: return DECK_SIZE < 40 || !all_beaten() ? 0 : DO_LADDER;
    case P_MERCHANT: case P_UNDER: case P_ASK: case P_DONE: case P_GOT: return economy_choice();
    case P_SETS: if (set_state(i) != 1) return 0; b->sets |= 1 << i; earn(city->collection); pay_dp(DP_COLLECTION); room->gained = 0; store(); return 99;
    case P_MAT: if (!mat_open(i)) return 0; b->mat = mat_number(i); store(); return 99;
    case P_BACK: if (!back_open(i)) return 0; b->back = i; store(); return 99;
    }
    return 0;
}
static void draw_pack(const u16 *list, u32 prize, u32 look, u32 from) {
    Block *b = b_;
    memset(b->card, 0, sizeof b->card);
    b->card[0] = prize;
    for (u32 i = prize != 0; i < PACK; i++) b->card[i] = pick(list, i, 0);
    b->reward = OWED; b->reward_from = from; b->reward_look = look;
}
#include "economy.c"

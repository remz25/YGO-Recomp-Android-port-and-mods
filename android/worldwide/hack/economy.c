// Duelist Points, the merchants who move every week, Underground Duels, and what of them is seen on the map. Part of city.c. See ../economy.toml.
// The week is the game's own day counter; where everybody is and what they sell follows from it alone, so nothing of that is saved.

static u32 old_point(void) { return economy->dp[DP_OLD_POINT]; }
static void gain_dp(u32 n) { b_->dp = b_->dp + n > 999999 ? 999999 : b_->dp + n; room->gained += n; }          // the caller stores it with the reason for it
static void pay_dp(u32 what) { gain_dp(economy->dp[what]); }
static void pay_title(void) { pay_dp(DP_TITLE); }
static u32 dp_text(u32 x, u32 y, u32 c, u32 n) { x = number(x, y, c, n); return text(x + 3, y, c, "DP"); }
static void balance(void) { dp_text(180, 2, WHITE, b_->dp); }

// ---- duels of the game's own days ----

// The game saves such a duel a little later, by itself, and between the duels of a raid not at all. So the DP are only promised here, for the day that follows, and
// paid once the save chip holds that day. If the game was switched off before, that day has not come, and the promise lapses. Neither can be had without the other.
#define SAVED_DAY (*(volatile u8 *)0x0E002150 | *(volatile u8 *)0x0E002151 << 8)
#include "progress.c"
static void settle_owed(void) {
    Block *b = b_;
    settle_counts();
    if (!b->money) return;
    if (b->owed_day <= SAVED_DAY) gain_dp(b->money);
    else if (b->owed_day <= TODAY) return;                          // it has come, but is not saved yet
    b->money = 0; store();
}
static void owe(u32 n) {
    Block *b = b_;
    settle_owed();                                                  // of the duel before, whose day is saved by now
    b->owed_day = TODAY; b->money += n; store();
}
static void collection_today(void);
static void arrived_today(void) {                                   // the first step of a day, and when the map comes back
    settle_owed(); progress_today(); collection_today();
    room->toast = 200; room->shown = 0xFFFF;
}
static u32 worth(void) { return economy->dp[ENCOUNTER & 1 ? DP_GHOUL : economy->kind[DUEL_INFO >> 12 & 31]]; }
u32 tournament_over(void) {                                         // Saturday, Challenge Cup, K.C. Cup: what the announcer will say tells how it ended
    u32 kind = DUEL_INFO >> 2 & 7, r = ((u32 (*)(void))0x0800CA69)(), said = MESSAGE;
    load();
    counting_ends(0, said == 432, DUEL_INFO >> 12);
    if (said == 432) owe(economy->dp[DP_MATCH] + economy->dp[kind == 1 ? DP_SATURDAY : DP_CUP]);
    else if (said == 420 || said == 426) owe(economy->dp[DP_MATCH]);
    return r;
}
u32 test_over(void) {
    u32 won = DUEL_DECK >> 6 == 1, r = ((u32 (*)(void))0x0800A031)();
    load();
    counting_ends(0, 0, DUEL_INFO >> 12);
    if (won) owe(economy->dp[DP_TEST]);
    return r;
}
u32 raid_over(void) {                                               // of several duels, each on a day of its own; five of them end it
    u32 won = DUEL_DECK >> 6 == 1, last = (P(0x215A, u8) & 15) == 5, r = ((u32 (*)(void))0x0800DE89)();
    load();
    counting_ends(0, 0, DUEL_INFO >> 12);
    if (won) owe(economy->dp[DP_GHOUL] + (last ? economy->dp[DP_RAID] : 0));
    return r;
}

// ---- where, and what ----

static u32 place_of(u32 who) { return economy->week[modulo(week() - 1, economy->weeks)][who]; }
static u32 met(u32 needs) {
    switch (needs) {
    case NEEDS_TITLE: return b_->titles != 0;
    case NEEDS_UNDERGROUND: return b_->under[0] + b_->under[1] + b_->under[2] >= 3;
    case NEEDS_BOSS: return b_->beaten != 0;
    }
    return 1;
}
static const char *what_for(u32 needs) { return needs == NEEDS_TITLE ? "Win a Grand Championship first." : needs == NEEDS_UNDERGROUND ? "Win 3 Underground Duels first." : "Beat a boss first."; }
static u32 there(u32 who) { return met(economy->merchant[who].needs); }
static u32 here(u32 place) { for (u32 i = 0; i <= UNDERGROUND; i++) if (place_of(i) == place && there(i)) return i + 1; return 0; }

typedef struct { const char *name; const u16 *cards; u16 card, price; u8 kind, once, needs, look; } Item;
static u32 sold(u32 once) { return once && b_->stock_week == week() && b_->bought >> (once - 1) & 1; }
static u32 item(u32 i, Item *t) {                                   // row i of the merchant. -> 0: behind the last
    const Merchant *m = &economy->merchant[room->merchant];
    for (u32 k = 0; k < m->count; k++) {
        const Ware *w = &m->ware[k];
        t->kind = w->kind; t->price = w->price; t->once = w->once; t->needs = w->needs; t->cards = w->list; t->name = w->name; t->card = 0; t->look = 0x6B;
        if (w->kind == W_BOSSES) {
            for (u32 p = 0; p < city->packs; p++) if (city->shop[p].boss && b_->beaten >> (city->shop[p].boss - 1) & 1 && !i--) {
                t->name = city->shop[p].name; t->cards = city->shop[p].cards; t->look = city->shop[p].look; t->kind = W_PACK; return 1; }
            continue;
        }
        if (i--) continue;
        u32 turn = modulo(week() - 1 + w->salt, w->count);
        if (w->kind == W_PACKS) { const Shop *s = &city->shop[w->list[turn] - 1]; t->name = s->name; t->cards = s->cards; t->look = s->look; t->kind = W_PACK; }
        if (w->kind == W_SINGLE || w->kind == W_FEATURED) { t->card = w->list[turn]; t->name = economy->card[t->card]; }
        return 1;
    }
    return 0;
}
static u32 wares(void) { Item t; u32 n = 0; while (item(n, &t)) n++; return n; }
static const char *refused(const Item *t) {                         // why it cannot be bought, but for the price
    if (!met(t->needs)) return what_for(t->needs);
    if (sold(t->once)) return "Sold out. Something else next week.";
    if (t->kind == W_CONVERGENCE && have(t->cards) == length(t->cards)) return "You own every one of them.";
    if (t->card && (TRUNK(t->card) & 1023) >= 999) return "Your trunk has no room for it.";
    if (b_->reward != NOTHING) return "A pack is still waiting for you.";
    return 0;
}
// Paid and drawn in one and the same store: neither can be lost alone. -> what is owed now
static u32 buy(void) {
    Item t; Block *b = b_;
    if (!item(room->ware, &t) || refused(&t) || b->dp < t.price) return NOBODY;
    u32 prize = t.kind == W_CONVERGENCE ? pick(t.cards, 0, 1) : t.card;
    b->dp -= t.price;
    if (t.once) {
        if (b->stock_week != week()) b->stock_week = week(), b->bought = 0;
        b->bought |= 1 << (t.once - 1);
    }
    if (t.card) { memset(b->card, 0, sizeof b->card); b->card[0] = prize; b->reward = OWED; b->reward_from = SINGLE; }
    else draw_pack(t.kind == W_CONVERGENCE ? economy->common : t.cards, prize, t.look, SHOP);
    store();
    return b->reward_from;
}
static void give(void) {                                            // a single card, or those of a themed duelist, as P_PACK does with a pack: something_new() finds out what came of it if this is interrupted
    Block *b = b_;
    b->owned = owned(); b->reward = GIVING; store();
    for (u32 i = 0; i < PACK; i++) if (b->card[i]) TRUNK(b->card[i]) = TRUNK(b->card[i]) + 1;
    if (b->reward_from == MANY) for (u32 i = 0; i < 3; i++) if (mo->more[i]) TRUNK(mo->more[i]) = TRUNK(mo->more[i]) + 1;
    new_step();
    b->reward = NOTHING; store();
}

// ---- Underground Duels ----

static u32 turn_of(const Tier *t) { return modulo(week() - 1, t->count); }
static u32 under_who(u32 i) { const Tier *t = &economy->tier[i]; return t->who[turn_of(t)]; }
static u32 under_deck(u32 i) { const Tier *t = &economy->tier[i]; return t->deck[turn_of(t)]; }
static const void *under_field(void) { return economy->field; }
static u32 under_wins(void) { return b_->under[0] + b_->under[1] + b_->under[2]; }
static u32 tier_open(u32 i) { return i < 3 || under_wins() >= economy->hidden_after; }
static void take_stake(void) {                                      // the hands are dealt: from now on it counts
    b_->dp -= economy->tier[b_->wager - 1].stake;
    b_->wager |= 0x80;
    store();
}
static void settle(u32 how) {                                       // 1 won, 2 lost, 3 draw: the stake comes back
    Block *b = b_;
    u32 i = room->ware, stake = economy->tier[i].stake, paid = b->wager & 0x80;
    b->wager = 0; room->how = how;
    if (paid && how != 2) b->dp = b->dp + (how == 1 ? 2 : 1) * stake > 999999 ? 999999 : b->dp + (how == 1 ? 2 : 1) * stake;
    if (how == 1) {
        earn(city->win);
        if (b->victories < 9999) b->victories++;
        if (i < 3) { if (b->under[i] < 85) b->under[i]++; }
        else if (!b->hidden) { b->hidden = 1; draw_pack(economy->rest, economy->hidden_prize, 0x6B, SHOP); }
    }
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    go(P_SAY);
    room->after = TO_DONE; room->step = 1;
    MESSAGE = line_of(room->opponent, how + 2);
}

// ---- the pages ----

static u32 shine(u32 i) { return economy->merchant[i].colour; }
static void line(u32 a, u32 b) {                                    // between two places of the small map
    s32 x = economy->spot[a][0] * 16, y = economy->spot[a][1] * 8, dx = economy->spot[b][0] * 16 - x, dy = economy->spot[b][1] * 8 - y;
    for (u32 k = 0; k < 32; k++) pixel(20 + ((x + dx * (s32)k / 32) >> 4), 79 + ((y + dy * (s32)k / 32) >> 4), LINE);
}
static void draw_places(void) {
    title("MERCHANTS"); balance();
    frame(4, 15, 232, 58); frame(4, 75, 232, 71);
    for (u32 i = 0; i <= UNDERGROUND; i++) {
        u32 y = 18 + 11 * i, open = there(i);
        letter(10, y, shine(i), economy->merchant[i].letter);
        text(24, y, open ? WHITE : GREY, economy->merchant[i].name);
        text(140, y, open ? YELLOW : GREY, open ? economy->place[place_of(i)] : "beat a boss first");
    }
    const u8 *next = (const u8 *)0x08173A88;                        // the game's table of neighbours, four for each place
    for (u32 p = 0; p < PLACES; p++) for (u32 k = 0; k < 4; k++) if (next[4 * p + k] < p) line(p, next[4 * p + k]);
    u32 me = MAP[0xAB4] & 15;
    for (u32 p = 0; p < PLACES; p++) {
        u32 x = 20 + economy->spot[p][0], y = 79 + economy->spot[p][1] / 2, who = here(p);
        if (p == me) fill(x - 7, y - 5, 15, 13, YELLOW);
        if (who) { fill(x - 5, y - 4, 11, 11, SHADE); letter(x - 2, y - 2, shine(who - 1), economy->merchant[who - 1].letter); }
        else fill(x - 2, y - 1, 5, 5, p == me ? DARK : GREY);
    }
    help("Map: look at a place and press L.     B Back");
}
static void draw_merchant(void) {
    const Merchant *m = &economy->merchant[room->merchant];
    u32 at = room->cursor, all = wares(), top = at < 7 || all <= 8 ? 0 : at + 2 > all ? all - 8 : at - 6;
    Item t;
    title(m->name); balance();
    frame(4, 15, 232, 96); frame(4, 114, 232, 32);
    for (u32 i = top; i < top + 8 && item(i, &t); i++) {
        u32 y = 19 + 11 * (i - top), open = met(t.needs), gone = refused(&t) != 0;
        if (i == at) text(8, y, YELLOW, ">");
        text(18, y, i == at ? YELLOW : gone ? GREY : WHITE, open ? t.name : "? ? ?");
        if (open && sold(t.once)) text_right(230, y, GREY, "sold"); else dp_text(188, y, gone ? GREY : b_->dp >= t.price ? GREEN : RED, t.price);
    }
    item(at, &t);
    const char *no = refused(&t);
    text(10, 119, GREY, t.kind == W_CONVERGENCE ? "One Convergence Monster new to you" : t.kind == W_FEATURED ? "Convergence Monster of the week" : t.card ? "One card. Another one next week." : "5 cards");
    if (t.kind == W_PACK) { u32 x = text(70, 119, GREY, "you own"); part(x + 4, 119, GREY, have(t.cards), length(t.cards)); }
    if (no) text(10, 132, RED, no);
    else if (b_->dp < t.price) { u32 x = text(10, 132, RED, "You need"); x = dp_text(x + 4, 132, RED, t.price - b_->dp); text(x + 4, 132, RED, "more."); }
    else text(10, 132, WHITE, m->says);
    help("A Buy     B Map");
}
static void draw_under(void) {
    title("UNDERGROUND DUELS"); balance();
    frame(4, 15, 232, 62); frame(4, 80, 232, 66);
    for (u32 i = 0; i < economy->tiers; i++) {
        const Tier *t = &economy->tier[i];
        u32 y = 20 + 14 * i, open = tier_open(i), c = i == room->cursor ? YELLOW : open ? WHITE : GREY;
        if (i == room->cursor) text(8, y, YELLOW, ">");
        text(18, y, c, open ? t->name : "? ? ?");
        text(108, y, GREY, open ? data->duelist[under_who(i)] : "");
        dp_text(190, y, open && b_->dp >= t->stake ? GREEN : RED, t->stake);
    }
    const Tier *t = &economy->tier[room->cursor];
    u32 x = text(10, 85, WHITE, "Your stake:"); dp_text(x + 4, 85, WHITE, t->stake);
    x = text(10, 97, GREEN, "Victory: you receive"); x = dp_text(x + 4, 97, GREEN, 2 * t->stake); text(x + 4, 97, GREEN, "in all");
    x = text(10, 109, RED, "Defeat: you lose"); dp_text(x + 4, 109, RED, t->stake);
    x = text(10, 121, GREY, "Victories here:"); number(x + 4, 121, GREY, under_wins());
    if (!tier_open(room->cursor)) { x = text(10, 133, RED, "Shows up after"); x = number(x + 4, 133, RED, economy->hidden_after); text(x + 4, 133, RED, "victories here."); }
    else if (DECK_SIZE < 40) text(10, 133, RED, "Your deck is not ready.");
    else if (b_->dp < t->stake) { x = text(10, 133, RED, "You need"); x = dp_text(x + 4, 133, RED, t->stake - b_->dp); text(x + 4, 133, RED, "more."); }
    else text(10, 133, WHITE, "The duel takes the day.");
    help("A Wager     B Map");
}
static void draw_ask(void) {
    u32 x;
    title(room->merchant == UNDERGROUND ? "YOUR WAGER" : "PURCHASE"); balance();
    frame(20, 28, 200, 100);
    if (room->merchant == UNDERGROUND) {
        const Tier *t = &economy->tier[room->ware];
        text(32, 36, YELLOW, t->name); x = text(32, 49, GREY, "against"); text(x + 4, 49, WHITE, data->duelist[under_who(room->ware)]);
        x = text(32, 66, WHITE, "Wager:"); dp_text(x + 4, 66, WHITE, t->stake);
        x = text(32, 78, GREEN, "Victory: receive"); x = dp_text(x + 4, 78, GREEN, 2 * t->stake); text(x + 4, 78, GREEN, "total");
        x = text(32, 90, RED, "Defeat: lose"); dp_text(x + 4, 90, RED, t->stake);
        text(32, 104, GREY, "Leaving or switching off during"); text(32, 114, GREY, "the duel counts as a defeat.");
        help("A Duel     B Back");
        return;
    }
    Item t;
    item(room->ware, &t);
    text(32, 36, YELLOW, t.name);
    if (t.card) {
        u32 s = STAT(t.card);
        if ((s >> 20 & 31) > 20) text(32, 50, WHITE, (s >> 20 & 31) == 21 ? "Trap Card" : "Spell Card");
        else { x = text(32, 50, WHITE, "ATK"); x = number(x + 3, 50, WHITE, (s >> 9 & 511) * 10); x = text(x + 8, 50, WHITE, "DEF"); x = number(x + 3, 50, WHITE, (s & 511) * 10); x = text(x + 8, 50, GREY, "Level"); number(x + 3, 50, GREY, s >> 25 & 15); }
        u32 n = TRUNK(t.card); x = text(32, 62, GREY, "You own"); number(x + 4, 62, GREY, (n & 1023) + (n >> 10 & 3) + (n >> 12 & 3) + (n >> 14 & 3));
    } else text(32, 50, WHITE, t.kind == W_CONVERGENCE ? "A new Convergence Monster" : "5 cards");
    x = text(32, 82, WHITE, "Price:"); dp_text(x + 4, 82, WHITE, t.price);
    x = text(32, 94, GREY, "Left afterwards:"); dp_text(x + 4, 94, GREY, b_->dp - t.price);
    help("A Buy     B Back");
}
static void draw_done(void) {
    u32 x;
    frame(16, 40, 208, room->page == P_GOT && b_->card[4] ? 84 : 72);
    if (room->page == P_GOT && b_->reward_from == MANY) {           // more than a pack holds
        title("REWARD"); balance(); frame(16, 18, 208, 120);
        text(25, 23, WHITE, "You received:");
        for (u32 i = 0; i < PACK + 3; i++) { u32 n = i < PACK ? b_->card[i] : mo->more[i - PACK]; if (n) text(25, 36 + 11 * i, YELLOW, economy->card[n]); }
        text(25, 125, GREY, "They are in your trunk.");
        help("A Go on");
        return;
    }
    if (room->page == P_GOT) {
        u32 god = b_->card[0] == SLIFER || b_->card[0] == OBELISK || b_->card[0] == RA, more = b_->card[4] ? 12 : 0;      // five cards need a line more
        const u16 *c = b_->card;
        title(god ? "A GOD IS WITH YOU" : room->merchant == 255 ? "REWARD" : "PURCHASE"); balance();
        text(25, 46, WHITE, "You received:");
        for (u32 i = 0; i < PACK && c[i]; i++) text(25, 60 + 10 * i, YELLOW, economy->card[c[i]]);
        text(25, 98 + more, GREY, c[1] ? "They are in your trunk." : "It is in your trunk.");
        help("A Go on");
        return;
    }
    u32 stake = economy->tier[room->ware].stake, won = room->how == 1;
    title("UNDERGROUND DUELS"); balance();
    text(32, 48, won ? GREEN : room->how == 2 ? RED : WHITE, won ? "DUEL WON" : room->how == 2 ? "DUEL LOST" : "DRAW"); text(110, 48, GREY, economy->tier[room->ware].name);
    if (room->how == 3) text(32, 66, WHITE, "Your stake comes back.");
    else { x = text(32, 66, WHITE, won ? "You receive" : "Your stake is gone:"); dp_text(x + 4, 66, won ? GREEN : RED, won ? 2 * stake : stake); }
    if (won) { x = text(32, 78, GREY, "Net gain:"); dp_text(x + 4, 78, GREY, stake); }
    x = text(32, 94, WHITE, "Current Balance:"); dp_text(x + 4, 94, WHITE, b_->dp);
    help("A Go on");
}
static void draw_economy(void) {
    switch (room->page) {
    case P_PLACES: draw_places(); break;
    case P_MERCHANT: draw_merchant(); break;
    case P_UNDER: draw_under(); break;
    case P_ASK: draw_ask(); break;
    default: draw_done();
    }
}

static u32 economy_choice(void) {
    Item t;
    switch (room->page) {
    case P_MERCHANT: return item(room->cursor, &t) && !refused(&t) && b_->dp >= t.price ? DO_ASK : 0;
    case P_UNDER: return tier_open(room->cursor) && DECK_SIZE >= 40 && b_->dp >= economy->tier[room->cursor].stake && !b_->playing ? DO_ASK : 0;
    case P_ASK: return DO_PAY;
    }
    return DO_DONE;
}
static void begin_with(u32 what, u32 words);
static void visit(u32 at) { go(room->merchant == UNDERGROUND ? P_UNDER : P_MERCHANT); room->cursor = at; }
static void economy_leave(void) {
    if (room->page == P_DONE) { if (b_->reward == OWED) go(P_PACK); else new_mode(MAP_NEW_DAY); return; }
    if (room->page == P_GOT) { if (room->merchant < UNDERGROUND) visit(room->ware); else new_mode(MAP_NEW_DAY); return; }
    if (room->leave == DO_ASK) { room->ware = room->cursor; go(P_ASK); return; }
    if (room->page != P_ASK) { new_mode(MAP_NEW_DAY); return; }
    if (room->leave != DO_PAY) { visit(room->ware); return; }
    if (room->merchant == UNDERGROUND) { begin_with(UNDER, greeting_of(under_who(room->ware), 1)); return; }
    switch (buy()) {
    case SINGLE: give(); go(P_GOT); break;
    case SHOP: go(P_PACK); break;
    default: visit(room->ware);
    }
}

#include "quests.c"
#include "duels.c"
#include "masters.c"
#include "rival.c"
#include "vagabonds.c"
#include "pharaoh.c"

// ---- the map ----

static u32 on_the_map(void) {                                       // L: visit whoever is at the place the player looks at
    load();
    u32 q = quest_here(area_now() & 0xFF);
    if (q) { sound(1); room->ware = q - 1; go(P_QUEST); return 1; }
    if (pharaoh_waits() && (area_now() & 0xFF) == city->pharaoh->place) { sound(1); go(P_TRIAL); return 1; }
    u32 who = here(area_now() & 0xFF);
    if (!who) { sound(3); return 0; }
    sound(1);
    room->merchant = who - 1;
    visit(0);
    return 1;
}
#define SPRITE(i, k) (((volatile u16 *)0x03004470)[4 * (i) + (k)])  // the game copies this to the screen in every picture
#define FIRST_TILE 528
static void sprite(u32 i, u32 x, u32 y, u32 wide, u32 tile) {
    SPRITE(i, 0) = (y & 255) | wide << 14; SPRITE(i, 1) = (x & 511) | (wide ? 2 : 1) << 14; SPRITE(i, 2) = tile | 0xF000 | (wide ? 0 : 1) << 10;
}
static void map_notes(void) {                                       // once a picture, while the map waits for the player
    settle_owed();                                                  // from a raid the game comes back to the map without beginning the day
    u32 who = here(area_now() & 0xFF), q = quest_here(area_now() & 0xFF), id = room->toast && room->gained ? 100 : q ? 200 + q : pharaoh_waits() && (area_now() & 0xFF) == city->pharaoh->place ? 199 : who ? who : room->toast && !weekday() && week() > 1 ? 101 : 0;
    if (room->toast) { if (!--room->toast) room->gained = room->level = 0; }
    volatile u16 *colour = (volatile u16 *)0x050003E0;
    if (colour[YELLOW] != COLOUR[YELLOW]) for (u32 i = 1; i < sizeof COLOUR / 2; i++) colour[i] = COLOUR[i];
    volatile u32 *mine = NOTE + 6;                                  // a line of the first mark: no other picture has it by chance
    if (room->shown != id || *mine != room->there) {
        room->shown = id;
        for (u32 y = 0; y < 4; y++) for (u32 k = 0; k < 16 * 8; k++) NOTE[((y & 1) + (y & 2) * 5) * 32 * 8 + k] = 0;
        room->target = 1;
        for (u32 i = 0; i <= UNDERGROUND; i++) {                    
            for (u32 y = 0; y < 13; y++) for (u32 x = 0; x < 13; x++) {
                u32 edge = (x == 0) + (x == 12) + (y == 0) + (y == 12);
                if (edge < 2) pixel(16 * i + 1 + x, 17 + y, edge ? SHADE : shine(i));
            }
            letter(16 * i + 5, 20, SHADE, economy->merchant[i].letter);
        }
        for (u32 i = 0; i < city->quests; i++) {
            for (u32 y = 0; y < 13; y++) for (u32 x = 0; x < 13; x++) {
                u32 d = (x < 6 ? 6 - x : x - 6) + (y < 6 ? 6 - y : y - 6);          // a lozenge
                if (d < 7) pixel(16 * (5 + i) + 1 + x, 17 + y, d == 6 ? SHADE : !i && pharaoh_waits() ? WHITE : quest_shine(i));
            }
            letter(16 * (5 + i) + 7, 20, SHADE, '!');
        }
        if (id) {
            for (u32 y = 0; y < 16; y++) for (u32 x = 0; x < 128; x++) pixel(x, y, DARK);
            if (id == 100) { u32 x = text(4, 0, WHITE, "YOU RECEIVE"); x = text(x + 5, 0, GREEN, "+"); dp_text(x, 0, GREEN, room->gained); x = text(4, 8, GREY, "Balance"); x = dp_text(x + 4, 8, WHITE, b_->dp); if (room->level) { x = text(x + 6, 8, YELLOW, "Level"); number(x + 3, 8, YELLOW, room->level); } }
            else if (id == 101) text(4, 4, WHITE, "The merchants moved!");
            else { u32 x = text(4, 4, YELLOW, "L"); text(x + 4, 4, WHITE, id == 199 ? "The Pharaoh's Challenge" : id > 200 ? stage_of(id - 201)->who : economy->merchant[id - 1].name); }
        }
        room->target = 0;
        room->there = *mine;
    }
    for (u32 i = 0; i <= UNDERGROUND; i++) {
        const u8 *s = economy->spot[place_of(i)];
        if (there(i)) sprite(100 + i, s[0] - 8, s[1] + 15, 0, FIRST_TILE + 2 * i); else SPRITE(100 + i, 0) = 0x200;
    }
    for (u32 i = 0; i < city->quests; i++) {
        u32 his = !i && pharaoh_waits();                            // all quests are done: the first sign is his, in white
        const u8 *s = economy->spot[his ? city->pharaoh->place : quest_runs(i) ? stage_of(i)->place : 0];
        if (his || quest_runs(i)) sprite(105 + i, s[0] - 8, s[1] + 1, 0, FIRST_TILE + 10 + 2 * i); else SPRITE(105 + i, 0) = 0x200;
    }
    for (u32 i = 0; i < 4; i++) if (id) sprite(110 + i, 58 + 32 * i, 143, 1, FIRST_TILE + 320 + 4 * i); else SPRITE(110 + i, 0) = 0x200;
}

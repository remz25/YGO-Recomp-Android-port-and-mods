// The Duelist Cup: the player and fifteen of the campaign's characters, knockout, four rounds, everybody with their campaign deck.
//
// Part of shadow.c, whose screens, rewards and rules it shares: a mode of its own, one block in two copies in the unused save memory.
// The campaign's records are never written. The other matches are decided by chance and strength (championship.toml) in the moment the
// player's own duel ends, and stored with it, so that starting again changes nothing. A duel that is left counts as lost.

#define CUP_MARK 0x50554344                                     // "DCUP"
#define CUP_AT(copy) (SAVE_AT + 0x4A00 + 0x100 * (copy))
#define PLACES 16
#define ROUNDS 4
#define NOBODY 0xFF
typedef struct {
    u32 mark, counter;
    u8 version, fight, reward, titles;                          // fight: opponent of the duel being played
    u8 who[PLACES];                                             // as they stand in the first round; 0 = the player, always in front
    u16 played, second;                                         // one bit for each of the 15 matches: decided; the second one won
    u16 card[PACK];
    u8 before[PACK], spare[13];
    u32 sum;
} Cup;
_Static_assert(sizeof(Cup) == 64, "size");
u32 cup_mode(void);

static u32 match(u32 round, u32 i) { return 16 - (16 >> round) + i; }                   // 0-7, 8-11, 12-13, 14

// Which place of the first round stands at a place of this one.
static u32 stands(const Cup *c, u32 round, u32 place) {
    while (round) {
        u32 m = match(--round, place);
        if (!has(c->played, m)) return NOBODY;
        place = 2 * place + has(c->second, m);
    }
    return place;
}
static u32 cup_round(const Cup *c) {                            // of the player's next duel; ROUNDS = none any more
    u32 r = 0;
    while (r < ROUNDS && has(c->played, match(r, 0))) { if (has(c->second, match(r, 0))) return ROUNDS; r++; }
    return r;
}

static void decide(Cup *c, u32 round, u32 i, u32 second) {
    c->played |= 1 << match(round, i);
    c->second |= second << match(round, i);
}
static void others(Cup *c, u32 round) {
    for (u32 i = 0; i < PLACES / 2 >> round; i++) {
        if (has(c->played, match(round, i))) continue;
        u32 a = data->strength[c->who[stands(c, round, 2 * i)]], b = data->strength[c->who[stands(c, round, 2 * i + 1)]];
        decide(c, round, i, modulo(random(), a + b) >= a);
    }
}

static void cup_store(Cup *c) {
    c->mark = CUP_MARK; c->version = 1; c->counter++;
    c->sum = sum(c, sizeof *c - 4);
    write_save(c, CUP_AT(c->counter & 1), sizeof *c);
}

// The easy ones first: 1-10, 11-19 and 20-28 as in the Championship. Whom the player can meet in which round is fixed, not where they stand.
static void cup_draw(Cup *c) {
    static const u8 band[PLACES] = { 0, 1, 1, 2, 1, 2, 2, 3, 1, 1, 2, 2, 3, 3, 3, 3 }, first[] = { 0, 1, 11, 20 }, many[] = { 0, 10, 9, 9 };
    c->fight = c->reward = 0; c->played = c->second = 0;
    memcpy(c->who, band, PLACES);
    for (u32 half = 2; half < PLACES; half *= 2)
        for (u32 i = half - 1; i; i--) {
            u32 k = modulo(random(), i + 1), old = c->who[half + i];
            c->who[half + i] = c->who[half + k]; c->who[half + k] = old;
        }
    u32 there = 0;
    for (u32 i = 1; i < PLACES; i++) {
        u32 b = c->who[i], n;
        do n = first[b] + modulo(random(), many[b]); while (has(there, n));
        there |= 1 << n; c->who[i] = n;
    }
    cup_store(c);
}

static u32 cup_good(const Cup *c) {
    if (c->mark != CUP_MARK || c->version != 1 || sum(c, sizeof *c - 4) != c->sum || c->who[0]) return 0;
    for (u32 i = 1; i < PLACES; i++) if (!c->who[i] || c->who[i] > 28) return 0;
    return 1;
}
static void cup_load(Cup *c) {
    Cup other;
    read_save(CUP_AT(0), c, sizeof *c);
    read_save(CUP_AT(1), &other, sizeof other);
    u32 first = cup_good(c);
    if (cup_good(&other) && (!first || other.counter > c->counter)) memcpy(c, &other, sizeof other);
    else if (!first) { memset(c, 0, sizeof *c); cup_draw(c); }
}

static void cup_end(Cup *c, u32 how) {                          // 1 won, 2 lost, 3 draw: the same duel again
    u32 r = cup_round(c);
    c->fight = 0;
    if (r < ROUNDS && (how == 1 || how == 2)) {
        decide(c, r, 0, how == 2);
        others(c, r);
        if (how == 2) while (++r < ROUNDS) others(c, r);
        else if (r == ROUNDS - 1) {                             // the cup: five cards of the bosses' themes, never a Convergence Monster
            const List *a = &data->boss[data->order[modulo(random(), data->orders)]].theme, *b = &data->boss[data->order[modulo(random(), data->orders)]].theme;
            memset(c->card, 0, sizeof c->card);
            for (u32 i = 0; i < PACK; i++) c->card[i] = pick(a, b == a ? 0 : b, c->card, i, 1);
            c->reward = OWED;
            if (c->titles < 255) c->titles++;
        }
    }
    cup_store(c);
}

static u32 cup_result(u32 opponent, u32 how) {
    if (MODE_NOW != ((u32)cup_mode | 1)) return 0;
    Cup c; cup_load(&c);
    if (c.fight && c.fight == (u16)opponent) cup_end(&c, (u16)how);
    return 1;
}

// ---- the screens ----

enum { TABLE, VERSUS, PRIZE };
enum { SHOW = 10, AGAIN };                                      // leave
typedef struct { Cup c; u8 page, view, dirty, leave, bad_deck; } CupRoom;
#define hall ((CupRoom *)ROOM)

static const char *name_of(u32 opponent) {
    if (opponent == 26) return "Yami Marik";                    // the game has the same name for 21 and 26
    return opponent ? ((const char *const *)0x08C50208)[6 * opponent + (SAVE[4] & 0x7F)] : "You";
}
static const char *const rounds[] = { "Round of 16", "Quarter-finals", "Semi-finals", "Final" };

static void cup_table(void) {
    Cup *c = &hall->c;
    u32 r = cup_round(c), v = hall->view;
    char t[48];
    text(LEFT_EDGE, 4, CYAN, "Duelist Cup"); text(124, 4, YELLOW, rounds[v]);
    for (u32 i = 0; i < PLACES / 2 >> v; i++) {
        u32 y = 20 + 12 * i, m = match(v, i);
        for (u32 k = 0; k < 2; k++) {
            u32 p = stands(c, v, 2 * i + k);
            text(k ? 124 : LEFT_EDGE, y, !has(c->played, m) ? WHITE : has(c->second, m) == k ? YELLOW : RED, p == NOBODY ? "? ? ?" : name_of(c->who[p]));
        }
        text(114, y, WHITE, "-");
        if (!i && r == v) text(6, y, CYAN, ">");
    }
    if (hall->bad_deck) text(LEFT_EDGE, 120, RED, "Your deck is not ready.");
    else if (r < ROUNDS) { put(put(t, "Your next opponent: "), name_of(c->who[stands(c, r, 1)])); text(LEFT_EDGE, 120, CYAN, t); }
    else { put(put(t, "Winner of the cup: "), name_of(c->who[stands(c, ROUNDS, 0)])); text(LEFT_EDGE, 120, CYAN, t); }
    number(put(t, "Cups won: "), c->titles);
    text(LEFT_EDGE, 132, WHITE, t);
    text(LEFT_EDGE, 146, CYAN, r < ROUNDS ? "A Go on   L/R Rounds   B Back" : "A New cup   L/R Rounds   B Back");
}

static void cup_show(void) {
    Cup *c = &hall->c;
    char t[48];
    sheet(32, 20, 224, 160);
    if (hall->page == TABLE) cup_table();
    else if (hall->page == VERSUS) {
        u32 r = cup_round(c), n = c->who[stands(c, r, 1)];
        const u8 *record = SAVE + 0x1412 + 4 * n;
        text(LEFT_EDGE, 4, RED, "DUELIST CUP"); text(LEFT_EDGE, 16, YELLOW, rounds[r]);
        text(LEFT_EDGE, 40, WHITE, "Your opponent:"); text(LEFT_EDGE, 52, CYAN, name_of(n));
        text(LEFT_EDGE, 76, WHITE, "In the campaign:");
        number(put(t, "won "), record[1]); text(LEFT_EDGE, 88, WHITE, t);
        number(put(t, "lost "), record[2]); text(LEFT_EDGE, 98, WHITE, t);
        text(LEFT_EDGE, 119, WHITE, "One defeat ends the cup.");
        text(LEFT_EDGE, 146, CYAN, "A Duel   B Back");
    } else {
        text(LEFT_EDGE, 4, YELLOW, "YOU HAVE WON THE DUELIST CUP!");
        text(LEFT_EDGE, 24, WHITE, "Four duels, four victories.");
        number(put(t, "Cups won: "), c->titles); text(LEFT_EDGE, 40, CYAN, t);
        text(LEFT_EDGE, 64, WHITE, "Your prize: five cards, those you do");
        text(LEFT_EDGE, 74, WHITE, "not have yet first.");
        text(LEFT_EDGE, 146, CYAN, "A Open the prize");
    }
    sheet_show(0x06010800, 0);
}

static void cup_keys(void) {
    u32 k = KEYS_NEW, r = cup_round(&hall->c);
    if (hall->page == PRIZE) { if (k & (A | START)) sound(1), hall->leave = OPEN; return; }
    if (hall->page == TABLE && k & (LEFT | RIGHT | L | R)) {
        hall->view = (hall->view + (k & (RIGHT | R) ? 1 : ROUNDS - 1)) & (ROUNDS - 1);
        hall->dirty = 1; sound(0);
        return;
    }
    if (k & B) { sound(2); hall->leave = hall->page == VERSUS ? SHOW : BACK; return; }
    if (!(k & A)) return;
    if (r >= ROUNDS) { sound(1); hall->leave = AGAIN; return; }
    if (deck_bad(DECK_USED) & 0xFF) { hall->bad_deck = hall->dirty = 1; sound(3); return; }
    sound(1); hall->leave = hall->page == VERSUS ? FIGHT : SHOW;
}

void open_cup(void) { switch_mode((u32)cup_mode | 1); }

u32 cup_mode(void) {
    Cup *c = &hall->c;
    switch (MODE_STEP) {
    case 0:
        memset(hall, 0, sizeof *hall);
        cup_load(c);
        if (c->fight) cup_end(c, 2);                            // the duel was left
        if (c->reward == GIVING) { c->reward = arrived(c->card, c->before) ? NOTHING : OWED; cup_store(c); }
        hall->page = c->reward ? PRIZE : TABLE;
        hall->view = cup_round(c) < ROUNDS ? cup_round(c) : ROUNDS - 1;
        MODE_STEP = 1;
        break;
    case 1:
        scene();
        if (hall->page == VERSUS) portrait(c->who[stands(c, cup_round(c), 1)]), layers();
        cup_show();
        MODE_STEP = 2;
        break;
    case 2: case 3: case 4:
        scene_back(); scene_text();
        if (hall->page == VERSUS) layers();
        if (MODE_STEP == 2) { if (fade_in(4) & 0xFFFF) MODE_STEP = 3; break; }
        if (MODE_STEP == 3) {
            cup_keys();
            if (hall->dirty) cup_show(), hall->dirty = 0;
            if (hall->leave) MODE_STEP = 4;
            break;
        }
        if (!(fade_out(4) & 0xFFFF)) break;
        scene_end();
        switch (hall->leave) {
        case BACK:
            switch_mode(custom_mode);
            break;
        case SHOW:
            hall->page = hall->page == VERSUS ? TABLE : VERSUS;
            hall->leave = 0; MODE_STEP = 1;
            break;
        case AGAIN:
            cup_draw(c); to_step(0);
            break;
        case OPEN:
            for (u32 i = 0; i < PACK; i++) c->before[i] = OWNED[c->card[i]];
            c->reward = GIVING; cup_store(c);
            collect(c->card);
            c->reward = NOTHING; cup_store(c);
            show_pack(c->card);
            break;
        case FIGHT:
            c->fight = c->who[stands(c, cup_round(c), 1)];
            cup_store(c);
            DUEL = c->fight << 1 | (random() & 1);
            to_step(5);
            break;
        }
        break;
    case 5:
        prepare_duel();
        to_step(6);
        break;
    case 6:
        if (duel() & 0xFFFF) to_step(8);
        break;
    case 7:
        if (open_pack() & 0xFFFF) to_step(8);
        break;
    case 8:
        if (fade_out(8) & 0xFFFF) switch_mode((u32)cup_mode | 1);
        break;
    }
    return 0;
}

// Shadow Encounters: after some ordinary campaign victories a boss waits, with a deck, a place and a reward pack of their own.
//
// Runs as a mode of the game's main loop, beside the campaign and the Championship. That a boss duel is on is not a flag: it is the
// mode the main loop is in, so nothing of it can be left over in other duels, and every hook does the game's own work then.
// The campaign's records are only read: a boss duel is never written there. What must be remembered is one block in the unused part of
// the save memory, in two copies written in turn. There are no variables here; everything about the bosses is in shadow.toml.
#include "../custom/custom.h"

void *memcpy(void *to, const void *from, u32 n) { volatile u8 *t = to; const u8 *f = from; while (n--) *t++ = *f++; return to; }
void *memset(void *to, int v, u32 n) { volatile u8 *t = to; while (n--) *t++ = v; return to; }
u32 __aeabi_uidiv(u32 n, u32 d) { volatile u32 q = 0; while (n >= d) n -= d, q++; return q; }

u32 random(void), choose_opponent(void), prepare_duel(void), duel(void), open_pack(void);
u32 modulo(u32 n, u32 d);
void add_to_deck(u32 player, u32 konami_id);
u32 mode(void);
extern const u32 custom_mode;

// ---- shadow.toml, laid down behind the code by make_patch.py ----

#define STORY 5
#define STAGE_BOSSES 16
typedef struct { const u16 *card; u32 count; } List;
typedef struct {
    u8 opponent, there; u16 field_spell;                        // card number
    const char *name, *call, *title, *place, *spell_name, *pack, *story[STORY];
    List deck, signature, convergence, theme;                   // deck: Konami IDs, the others: card numbers
    const void *picture; const u16 *mat;
} Boss;
typedef struct {
    u32 mark;
    u8 wins, losses, chance, orders, order[STAGE_BOSSES];
    u8 convergence[144];                                        // one bit for each card number
    Boss boss[STAGE_BOSSES];                                    // by id
    u8 strength[32];                                            // by opponent, from championship.toml: for the Duelist Cup, cup.c
} Data;
#define data ((const Data *)0x08DA8000)

// ---- the save block ----

#define BLOCK_MARK 0x4F444853                                   // "SHDO"
#define BLOCK_VERSION 1
#define BLOCK_AT(copy) (SAVE_AT + 0x4800 + 0x100 * (copy))
#define PACK 5
enum { NOTHING, OWED, GIVING };                                 // reward
#define REMATCH 0x80
typedef struct {
    u32 mark, counter;                                          // the higher one of the two copies counts
    u8 version, beaten, round, losses;                          // beaten: one bit for each boss; round: place in the order once all are beaten
    u16 base;                                                   // ordinary victories when the last boss was beaten
    u8 fight, reward;                                           // fight: boss + 1 of the duel being played
    u8 reward_boss, first;                                      // first: the reward is a boss's first
    u16 card[PACK];                                             // drawn with the victory, so nothing is gained by starting again
    u8 before[PACK], won_first[8];                              // before: how many were owned when they were given
    u8 rematch, beaten_more, won_more[STAGE_BOSSES - 8], spare[9];     // rematch: the last duel was chosen from the list
    u32 sum;
} Block;
_Static_assert(sizeof(Block) == 64, "size");

static u32 sum(const void *from, u32 bytes) {
    const u8 *p = from; u32 s = 0x1505;
    while (bytes--) s = s * 33 + *p++;
    return s;
}

static u32 good(const Block *b) { return b->mark == BLOCK_MARK && b->version == BLOCK_VERSION && sum(b, sizeof *b - 4) == b->sum; }

static u32 victories(void) {
    u32 n = 0;
    for (u32 i = 1; i <= 28; i++) n += SAVE[0x1412 + 4 * i + 1];
    return n;
}

static void store(Block *b) {
    b->mark = BLOCK_MARK; b->version = BLOCK_VERSION; b->counter++;
    b->sum = sum(b, sizeof *b - 4);
    write_save(b, BLOCK_AT(b->counter & 1), sizeof *b);
}

// The newest whole copy. If there is none, this is the first time: the victories there already are do not count.
static void load(Block *b) {
    Block other;
    read_save(BLOCK_AT(0), b, sizeof *b);
    read_save(BLOCK_AT(1), &other, sizeof other);
    u32 first = good(b);
    if (good(&other) && (!first || other.counter > b->counter)) memcpy(b, &other, sizeof other);
    else if (!first) { memset(b, 0, sizeof *b); b->base = victories(); store(b); }
    if (victories() < b->base) b->base = victories();
}

// A reward that was being given when the power went: did the cards get into the campaign's save? They are never taken away there.
static u32 arrived(const u16 *card, const u8 *before) {
    for (u32 i = 0; i < PACK; i++) if (OWNED[card[i]] <= before[i] && OWNED[card[i]] < 50) return 0;
    return 1;
}
static void settle(Block *b) {
    if (b->reward != GIVING) return;
    b->reward = arrived(b->card, b->before) ? NOTHING : OWED;
    store(b);
}

static u32 has(u32 bits, u32 i) { return bits >> i & 1; }
static u32 beaten(const Block *b, u32 boss) { return has(b->beaten | b->beaten_more << 8, boss); }
static u8 *won(Block *b, u32 boss) { return boss < 8 ? &b->won_first[boss] : &b->won_more[boss - 8]; }        // bosses 8 on came with 0.19.0

// The boss that comes next: the first of the order who was never beaten, then the order again and again.
static u32 next_boss(const Block *b) {
    for (u32 i = 0; i < data->orders; i++) if (!beaten(b, data->order[i])) return data->order[i];
    return data->order[b->round < data->orders ? b->round : 0];
}
static u32 pending(const Block *b) { return victories() >= b->base + data->wins; }

static u32 in_encounter(void) { return MODE_NOW == ((u32)mode | 1); }
static const Boss *fighting(void) {
    if (!in_encounter()) return 0;
    Block b; load(&b);
    u32 n = b.fight & 0x7F;
    return n && n <= STAGE_BOSSES && data->boss[n - 1].there ? &data->boss[n - 1] : 0;
}

// ---- rewards ----

u32 is_convergence(u32 card) { return card <= CARDS && has(data->convergence[card >> 3], card & 7); }

static u32 taken(const u16 *cards, u32 count, u32 card) {
    while (count--) if (cards[count] == card) return 1;
    return 0;
}

// One card of the lists that is not in `cards` yet; those never owned first, if `fresh`. 0 = there is none.
static u32 pick(const List *a, const List *b, const u16 *cards, u32 count, u32 fresh) {
    for (;; fresh = 0) {
        u32 fit = 0, chosen = 0;
        for (u32 k = 0; k < 2; k++) {
            const List *l = k ? b : a;
            for (u32 i = 0; l && i < l->count; i++) {
                u32 card = l->card[i];
                if (taken(cards, count, card) || (fresh && OWNED[card])) continue;
                if (!modulo(random(), ++fit)) chosen = card;    // each with the same chance
            }
        }
        if (chosen || !fresh) return chosen;
    }
}

static void draw_reward(Block *b, u32 n, u32 first) {
    const Boss *boss = &data->boss[n];
    memset(b->card, 0, sizeof b->card);
    u32 i = 0;
    if (first) b->card[i++] = pick(&boss->signature, 0, b->card, 0, 1);
    else if (!modulo(random(), data->chance)) b->card[i++] = pick(&boss->signature, &boss->convergence, b->card, 0, 1);
    for (; i < PACK; i++) b->card[i] = pick(&boss->theme, 0, b->card, i, 0);
    b->reward = OWED; b->reward_boss = n; b->first = first;
}

static void collect(const u16 *card) {
    for (u32 i = 0; i < PACK; i++) if (OWNED[card[i]] < 50) OWNED[card[i]]++;
    save_game();
}
// The cards into the collection, up to 50 of each. Two saves cannot be one, so the first notes how many there were.
static void give(Block *b) {
    for (u32 i = 0; i < PACK; i++) b->before[i] = OWNED[b->card[i]];
    b->reward = GIVING; store(b);
    collect(b->card);
    b->reward = NOTHING; store(b);
}

// ---- called from the game's own routines ----

static u32 cup_result(u32 opponent, u32 how);
// 0x0808A0A0, r0 = opponent, r1 = 1 won, 2 lost, 3 draw. -> 1 if it was a boss duel or one of the Duelist Cup: the campaign must not note it.
u32 result(u32 opponent, u32 how) {
    if (cup_result(opponent, how)) return 1;
    if (!in_encounter()) return 0;
    Block b; load(&b);
    u32 n = b.fight & 0x7F, rematch = b.fight & REMATCH;
    if (!n || n > STAGE_BOSSES || data->boss[n - 1].opponent != (u16)opponent) return 1;
    n--;
    b.fight = 0; b.rematch = rematch != 0;
    how = (u16)how;
    if (how == 1) {
        u32 first = !beaten(&b, n);
        draw_reward(&b, n, first);
        if (*won(&b, n) < 255) ++*won(&b, n);
        if (!rematch) {                                         // the next victories count for the next boss
            b.base = victories(); b.losses = 0;
            if (!first && ++b.round >= data->orders) b.round = 0;
        }
        if (n < 8) b.beaten |= 1 << n; else b.beaten_more |= 1 << (n - 8);
    } else if (how == 2 && !rematch && b.losses < 255) b.losses++;
    store(&b);
    return 1;
}

// 0x08074798, r0 = opponent: their deck. -> 1 if it is the boss's.
u32 deck(u32 opponent) {
    const Boss *boss = fighting();
    if (!boss || boss->opponent != (u16)opponent) return 0;
    for (u32 i = 0; i < boss->deck.count; i++) add_to_deck(1, boss->deck.card[i]);
    *(u32 *)0x020154F4 = ((const u32 *)0x08C483F4)[3 * boss->opponent] | 1;     // what the game notes with a deck; bit 0: from Level 3 on
    return 1;
}

// For custom.c, when the duel's screen is set up: the picture behind the mat and the mat's colours, or 0.
const void *place(const u16 **mat) {
    const Boss *boss = fighting();
    if (!boss) return 0;
    *mat = boss->mat;
    return boss->picture;
}

// 0x080855B4: a new campaign begins, and with it the Encounters.
void new_game(void) {
    u32 empty[16];
    memset(empty, 0, sizeof empty);
    for (u32 i = 0; i < 4; i++) write_save(empty, BLOCK_AT(i), sizeof empty);        // the last two are the Duelist Cup's
}

#define CAMPAIGN 0x0802F319
#define ORDINARY 0x5A                                           // in STEP[3]: this time the campaign goes on although a boss waits
enum { TO_LIST = 1 };                                           // in STEP[3] when `mode` begins

// The campaign's first step. A waiting boss, or a pack not yet opened, comes before the list of opponents.
u32 campaign_begins(void) {
    if (MODE_NOW == CAMPAIGN && !STEP[0] && STEP[3] != ORDINARY) {
        Block b; load(&b); settle(&b);
        if (b.reward || pending(&b)) { switch_mode((u32)mode | 1); return 0; }
    }
    return choose_opponent();
}

// The campaign's last step, after the pack: a boss who comes now is announced at once.
u32 campaign_ends(void) {
    Block b; load(&b);
    if (MODE_NOW == CAMPAIGN && pending(&b) && b.losses < data->losses) {
        if (fade_out(8) & 0xFFFF) switch_mode((u32)mode | 1);
        return 0;
    }
    MODE_STEP = 7;                                              // as an empty step: the campaign fades out and ends
    return 1;
}

// ---- the screens ----

enum { ANNOUNCE, VICTORY, REMATCHES };
enum { BACK = 1, FIGHT, OPEN, FREE };                           // leave
typedef struct {
    Block b;
    u8 page, boss, cursor, dirty, leave, rows, bad_deck;
    u8 row[STAGE_BOSSES];                                       // of the list: bosses in their order
} Room;
#define room ((Room *)ROOM)

#define WHITE 0x0AF7
#define RED 0x0AA2
#define YELLOW 0x0AF6
#define CYAN 0x0AF5
#define LEFT_EDGE 14

static char *put(char *to, const char *t) { while ((*to = *t++)) to++; return to; }
static char *number(char *to, u32 n) {
    if (n >= 100) *to++ = '0' + n / 100, n = modulo(n, 100), *to++ = '0' + n / 10, n = modulo(n, 10);
    else if (n >= 10) *to++ = '0' + n / 10, n = modulo(n, 10);
    *to++ = '0' + n; *to = 0;
    return to;
}

// The boss's own picture from the list of opponents, on the scene's still layer, in 64 colours of its own.
#define TILES ((volatile u16 *)0x06004000)
#define MAP ((volatile u16 *)0x06002000)
#define FIRST_COLOUR 96
#define COLUMN 17
#define ROW 5
static void portrait(u32 opponent) {
    const u16 *p = ((const u16 *const *)0x08C507A8)[opponent];
    volatile u16 *palette = (volatile u16 *)0x05000000;
    u32 colours = p[0];
    for (u32 i = 0; i < colours; i++) palette[FIRST_COLOUR + i] = p[4 + i];
    const u16 *tile = p + 4 + colours;                          // 4 words of size, then 64 bytes each
    u32 count = tile[0];
    tile += 4;
    for (u32 i = 0; i < 1024; i++) MAP[i] = 0;
    for (u32 i = 0; i < 32; i++) TILES[i] = 0;
    for (u32 i = 0; i < 32 * count; i++) {
        u32 two = tile[i];
        if (two & 0xFF) two += FIRST_COLOUR;
        if (two >> 8) two += FIRST_COLOUR << 8;
        TILES[32 + i] = two;
    }
    palette[0] = 0x2043;                                        // what shows where no layer has anything: dark violet
    const u16 *place = tile + 32 * count;
    count = place[0];
    place += 4;
    for (; count--; place += 2) {
        u32 x = (place[0] & 63) + COLUMN, y = (place[0] >> 8) + ROW;
        if (x < 32 && y < 20) MAP[32 * y + x] = (place[1] & 0xFFF) + 1;
    }
}
static void layers(void) {                                      // the picture in front of the moving cards, the texts in front of it
    *(volatile u16 *)0x04000008 = 0x000D;
    *(volatile u16 *)0x0400000E = 0x0484;
    *(volatile u32 *)0x0400001C = 0;
}

static void draw(void) {
    const Boss *boss = &data->boss[room->boss];
    char t[48];
    sheet(32, 20, 224, 160);
    switch (room->page) {
    case ANNOUNCE:
        text(LEFT_EDGE, 4, RED, "INCOMING CAMPAIGN EVENT");
        text(LEFT_EDGE, 16, YELLOW, boss->call);
        text(LEFT_EDGE, 30, CYAN, boss->name);
        text(LEFT_EDGE, 41, WHITE, boss->title);
        for (u32 i = 0; i < STORY; i++) text(LEFT_EDGE, 56 + 10 * i, WHITE, boss->story[i]);
        text(LEFT_EDGE, 109, CYAN, boss->place);
        put(put(put(t, "("), boss->spell_name), ")");
        text(LEFT_EDGE, 119, WHITE, t);
        put(put(t, "Reward: "), boss->pack);
        text(LEFT_EDGE, 131, YELLOW, t);
        if (room->bad_deck) text(LEFT_EDGE, 146, RED, "Your deck is not ready.  B Back");
        else text(LEFT_EDGE, 146, CYAN, room->b.losses < data->losses ? "A Duel   B Back" : "A Duel   START Others   B Back");
        break;
    case VICTORY:
        text(LEFT_EDGE, 4, YELLOW, "VICTORY!");
        put(put(t, boss->name), " is beaten.");
        text(LEFT_EDGE, 18, WHITE, t);
        text(LEFT_EDGE, 56, WHITE, "Your special reward:");
        text(LEFT_EDGE, 68, YELLOW, boss->pack);
        if (room->b.first) { text(LEFT_EDGE, 84, WHITE, "With a Convergence"); text(LEFT_EDGE, 94, WHITE, "Monster for certain."); }
        text(LEFT_EDGE, 146, CYAN, "A Open the pack");
        break;
    case REMATCHES:
        text(LEFT_EDGE, 4, CYAN, "Shadow Encounters");
        for (u32 i = 0; i < room->rows; i++) {
            u32 n = room->row[i], open = beaten(&room->b, n), here = i == room->cursor;
            if (here) text(6, 18 + 10 * i, YELLOW, ">");
            text(LEFT_EDGE, 18 + 10 * i, here ? YELLOW : WHITE, open ? data->boss[n].name : "? ? ?");
            if (open) { number(put(t, "won "), *won(&room->b, n)); text(132, 18 + 10 * i, WHITE, t); }
        }
        if (pending(&room->b)) text(LEFT_EDGE, 122, RED, "A boss waits in the campaign!");
        else {
            u32 left = room->b.base + data->wins - victories();
            put(number(put(t, "Next boss after "), left), left == 1 ? " campaign win" : " campaign wins");
            text(LEFT_EDGE, 122, WHITE, t);
        }
        if (room->bad_deck) text(LEFT_EDGE, 133, RED, "Your deck is not ready.");
        text(LEFT_EDGE, 146, CYAN, beaten(&room->b, room->row[room->cursor]) ? "A Duel again   B Back" : "B Back");
        break;
    }
    sheet_show(0x06010800, 0);
}

static void begin(void) {                                       // which page
    memset(room, 0, sizeof *room);
    Block *b = &room->b;
    load(b); settle(b);
    for (u32 i = 0; i < data->orders; i++) room->row[room->rows++] = data->order[i];
    u32 list = STEP[3] == TO_LIST;
    STEP[3] = 0;
    MODE_STEP = 1;
    if (b->reward == OWED) { room->page = VICTORY; room->boss = b->reward_boss; }
    else if (list) room->page = REMATCHES;
    else if (pending(b)) { room->page = ANNOUNCE; room->boss = next_boss(b); }
    else switch_mode(CAMPAIGN);
}

static void keys(void) {
    u32 k = KEYS_NEW;
    if (!k) return;
    if (room->page == VICTORY) { if (k & (A | START)) sound(1), room->leave = OPEN; return; }
    if (room->page == REMATCHES) {
        u32 old = room->cursor;
        if (k & UP) room->cursor = old ? old - 1 : room->rows - 1;
        if (k & DOWN) room->cursor = old + 1 < room->rows ? old + 1 : 0;
        if (room->cursor != old) { room->dirty = 1; sound(0); return; }
    }
    if (k & B) { sound(2); room->leave = BACK; return; }
    if (k & START && room->page == ANNOUNCE && room->b.losses >= data->losses) { sound(1); room->leave = FREE; return; }
    if (!(k & A)) return;
    if (room->page == REMATCHES) {
        room->boss = room->row[room->cursor];
        if (!beaten(&room->b, room->boss)) { sound(3); return; }
    }
    if (deck_bad(DECK_USED) & 0xFF) { room->bad_deck = room->dirty = 1; sound(3); return; }
    sound(1); room->leave = FIGHT;
}

// ---- the duel ----

#define DUEL (*(volatile u8 *)0x030046F0)                       // bit 0 who starts, bits 1-5 opponent, bits 6-7 result
#define DUEL_STEP (*(volatile u8 *)0x020154F0)
#define COMPUTERS_HAND (*(volatile u8 *)0x0201D37A)
#define COMPUTERS_FIELD ((volatile u8 *)0x0201D984)             // the place of their Field Spell, 0x98 bytes
enum { PLACED = 1 };                                            // in STEP[3] while the duel runs

// The boss's Field Spell lies there from the moment the hands are dealt: before anybody can act, once, as a card like any other.
static void field_spell(void) {
    if (STEP[3] == PLACED || DUEL_STEP != 1 || !COMPUTERS_HAND) return;
    STEP[3] = PLACED;
    const Boss *boss = fighting();
    if (!boss) return;
    volatile u8 *z = COMPUTERS_FIELD;
    for (u32 i = 0; i < 0x98; i++) z[i] = 0;
    z[0] = boss->field_spell; z[1] = boss->field_spell >> 8 | 0x80;
    z[2] = 1; z[8] = 4; z[10] = 2; z[11] = 0x20;                // as if they had played it
    z[0x94] = 0xC0; z[0x95] = 3;
}

#define PACK_ROOM ((u8 *)0x02023620)                            // of the game's pack screen: +0x1002 five card numbers

// From custom.c's menu, which has faded out: the bosses beaten before.
void open_list(void) { switch_mode((u32)mode | 1); STEP[3] = TO_LIST; }

static void to_step(u32 n) { MODE_STEP = n; for (u32 i = 0; i < 4; i++) STEP[i] = 0; }
static void show_pack(const u16 *card) {                        // step 7: the game's pack screen, from where the cards are turned over
    memset(PACK_ROOM, 0, 0x1034);
    memcpy(PACK_ROOM + 0x1002, card, 2 * PACK);
    to_step(7);
    STEP[1] = 1;
}

u32 mode(void) {
    Block *b = &room->b;
    switch (MODE_STEP) {
    case 0:
        begin();
        break;
    case 1:                                                     // the picture is dark
        scene();
        if (room->page != REMATCHES) portrait(data->boss[room->boss].opponent), layers();
        draw();
        MODE_STEP = 2;
        break;
    case 2: case 3: case 4:
        scene_back(); scene_text();
        if (room->page != REMATCHES) layers();
        if (MODE_STEP == 2) { if (fade_in(4) & 0xFFFF) MODE_STEP = 3; break; }
        if (MODE_STEP == 3) {
            keys();
            if (room->dirty) draw(), room->dirty = 0;
            if (room->leave) MODE_STEP = 4;
            break;
        }
        if (!(fade_out(4) & 0xFFFF)) break;
        scene_end();
        switch (room->leave) {
        case BACK:
            if (room->page == REMATCHES) switch_mode(custom_mode); else to_step(8);
            break;
        case FREE:
            switch_mode(CAMPAIGN);
            STEP[3] = ORDINARY;
            break;
        case OPEN:
            give(b);
            show_pack(b->card);
            break;
        case FIGHT:
            b->fight = (room->boss + 1) | (room->page == REMATCHES ? REMATCH : 0);
            store(b);
            DUEL = data->boss[room->boss].opponent << 1 | (random() & 1);
            to_step(5);
            break;
        }
        break;
    case 5:
        prepare_duel();
        to_step(6);
        break;
    case 6:
        field_spell();
        if (duel() & 0xFFFF) to_step(9);
        break;
    case 7:
        if (open_pack() & 0xFFFF) to_step(9);
        break;
    case 8:                                                     // to the main menu
        return fade_out(8);
    case 9: {                                                   // from the beginning; after a rematch back to the list
        if (!(fade_out(8) & 0xFFFF)) break;
        Block last; load(&last);
        switch_mode((u32)mode | 1);
        if (last.rematch) STEP[3] = TO_LIST;
        break;
    }
    }
    return 0;
}

#include "cup.c"

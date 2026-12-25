// Options > Championship & Customise: the hub, the deck recipes and the look of the duel.
//
// Runs as a mode of the game's main loop, one call a frame, like the Championship. Its screens are
// text on the sheet and background of the game's "Caution" question.
#include "custom.h"
#include "fields.h"

void *memcpy(void *to, const void *from, u32 n) { volatile u8 *t = to; const u8 *f = from; while (n--) *t++ = *f++; return to; }
void *memset(void *to, int v, u32 n) { volatile u8 *t = to; while (n--) *t++ = v; return to; }

// The compiler makes divisions out of some loops; the numbers here are small.
u32 __aeabi_uidiv(u32 n, u32 d) { volatile u32 q = 0; while (n >= d) n -= d, q++; return q; }

// ---- recipes ----

#define RECIPES 24
#define RECIPE_CARDS 80
#define RECIPE_MARK 0x4452                                      // "RD"
#define RECIPE_VERSION 1
#define RECIPE_AT(i, copy) (SAVE_AT + 0x2400 + 0x1200 * (copy) + sizeof(Recipe) * (i))
#define NAME 15

typedef struct {
    u16 mark; u8 version, cards;                                // cards 0 = deleted
    u32 counter;                                                // the higher one of the two copies counts
    char name[NAME + 1];
    u16 card[RECIPE_CARDS];
    u32 print;                                                  // of the cards' names, to notice changed cards
    u32 sum;
} Recipe;
_Static_assert(sizeof(Recipe) == 192, "size");

// ---- the look ----

#define LOOK_MARK 0x4B4F4F4C                                    // "LOOK"
#define LOOK_AT(copy) (SAVE_AT + 0x2200 + 0x100 * (copy))

typedef struct { u32 mark; u32 counter; u8 field, mat, champion, back; u32 spare[4]; u32 sum; } Look;

enum { HUB, LIST, ACTIONS, FROM_DECK, TO_DECK, CHECK, VIEW, RENAME, DELETE, NOTE, FIELDS, BACKS };             // from FIELDS on: with a picture at the right

typedef struct {
    Recipe recipe[RECIPES];
    Recipe work;                                                // for saving
    Look look;
    u8 page, next, leave, dirty;                                // leave: what follows after the fade
    u8 cursor[16], top[16];                                     // by page
    u8 now, repeat, short_cards, main, fusion, problems;
    u8 key_x, key_y, idea, back;
    char name[NAME + 1];
    const char *note, *note2;
    struct { u16 card; u8 count, own, limit; } line[RECIPE_CARDS + 2];
    u8 lines;
} Room;
#define room ((Room *)ROOM)

static u32 sum(const void *data, u32 bytes) {
    const u8 *p = data; u32 s = 0x1505;
    while (bytes--) s = s * 33 + *p++;
    return s;
}

static const char *card_name(u32 card, u32 language) {
    return (const char *)(0x0856E00C + ((const u32 *)0x0858ACF4)[6 * (card - 1) + language]);
}

static u32 print_of(const Recipe *r) {
    u32 s = 0x1505;
    for (u32 i = 0; i < r->cards; i++)
        for (const char *t = card_name(r->card[i], 1); *t; t++) s = s * 33 + (u8)*t;
    return s;
}

static u32 recipe_good(const Recipe *r) {
    if (r->mark != RECIPE_MARK || r->version != RECIPE_VERSION || r->cards > RECIPE_CARDS || r->name[NAME] || sum(r, sizeof *r - 4) != r->sum) return 0;
    for (u32 i = 0; i < r->cards; i++) if (!r->card[i] || r->card[i] > CARDS) return 0;
    return 1;
}

static void recipe_load(u32 i) {
    Recipe *r = &room->recipe[i], *w = &room->work;
    read_save(RECIPE_AT(i, 0), r, sizeof *r);
    read_save(RECIPE_AT(i, 1), w, sizeof *w);
    u32 first = recipe_good(r), second = recipe_good(w);
    if (second && (!first || w->counter > r->counter)) memcpy(r, w, sizeof *r);
    else if (!first) memset(r, 0, sizeof *r);
}

// Writes the recipe over its older copy, so the one before stays whole. -> 1 if it can be read back.
static u32 recipe_store(u32 i) {
    Recipe *r = &room->recipe[i];
    r->mark = RECIPE_MARK; r->version = RECIPE_VERSION; r->counter++;
    r->sum = sum(r, sizeof *r - 4);
    u32 at = RECIPE_AT(i, r->counter & 1);
    write_save(r, at, sizeof *r);
    read_save(at, &room->work, sizeof *r);
    if (recipe_good(&room->work) && room->work.sum == r->sum) return 1;
    recipe_load(i);
    return 0;
}

static u32 look_good(const Look *l) { return l->mark == LOOK_MARK && sum(l, sizeof *l - 4) == l->sum; }

static void look_load(Look *l) {
    Look other;
    read_save(LOOK_AT(0), l, sizeof *l);
    read_save(LOOK_AT(1), &other, sizeof other);
    u32 first = look_good(l);
    if (look_good(&other) && (!first || other.counter > l->counter)) memcpy(l, &other, sizeof other);
    else if (!first) memset(l, 0, sizeof *l);
    if (l->field > sizeof fields / sizeof *fields) l->field = 0;
    if (l->back > sizeof backs / sizeof *backs) l->back = 0;
}

static void look_store(void) {
    Look *l = &room->look;
    l->mark = LOOK_MARK; l->counter++;
    l->sum = sum(l, sizeof *l - 4);
    write_save(l, LOOK_AT(l->counter & 1), sizeof *l);
}

static u32 is_fusion(u32 card) {
    u32 s = STATS[card], type = s >> 20 & 31;
    return type != 21 && type != 22 && (s >> 18 & 3) == 2;
}

// ---- drawing ----

#define WHITE 0x0AF7
#define RED 0x0AA2
#define YELLOW 0x0AF6
#define CYAN 0x0AF5
#define TOP 22
#define ROW 11

static void say(u32 x, u32 y, u32 style, const char *t) { text(x, y, style, t); }

static char *put(char *to, const char *t) { while ((*to = *t++)) to++; return to; }
static char *number(char *to, u32 n) {
    u32 ten = 0;
    if (n >= 100) { u32 h = 0; while (n >= 100) n -= 100, h++; *to++ = '0' + h; ten = 1; }
    if (n >= 10 || ten) { u32 t = 0; while (n >= 10) n -= 10, t++; *to++ = '0' + t; }
    *to++ = '0' + n; *to = 0;
    return to;
}

static void row(u32 n, u32 chosen, const char *t) {
    if (chosen) say(8, TOP + ROW * n, YELLOW, ">");
    say(16, TOP + ROW * n, chosen ? YELLOW : WHITE, t);
}

static void size(u32 x, u32 y, u32 style, const u16 *card, u32 count) {
    char t[12]; u32 extra = 0;
    for (u32 i = 0; i < count; i++) extra += is_fusion(card[i]);
    char *p = number(t, count - extra); *p++ = '+'; number(p, extra);
    say(x, y, style, t);
}

static const char *const hub[] = { "Convergence Championship", "Deck Recipes", "Duel Field", "Card Back", "Shadow Encounters", "Duelist Cup" };
static const char *const actions[] = { "Load into a deck", "Look at the cards", "Rename", "Save one of my decks here", "Copy", "Delete" };
static const char *const keys[] = { "ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "abcdefghijklm", "nopqrstuvwxyz", "0123456789-&'" };
static const char *const ideas[] = { "Dragon Deck", "Spellcasters", "Warriors", "Fiends", "Zombies", "Machines", "Ritual Deck", "Fusion Deck",
                                     "Convergence", "Beatdown", "Control", "Tournament", "Fun Deck", "Test" };
#define COUNT(a) (sizeof(a) / sizeof *(a))

static void title(const char *t) { say(16, 6, CYAN, t); }
static void help(const char *t) { say(16, 144, CYAN, t); }

static void deck_rows(void) {
    for (u32 d = 0; d < 3; d++) {
        char t[8]; put(number(put(t, "Deck "), d + 1), "");
        row(1 + d, room->cursor[room->page] == d, t);
        size(80, TOP + ROW * (1 + d), WHITE, DECK(d), DECK_SIZE(d) > 128 ? 0 : DECK_SIZE(d));
        if (DECK_USED == d) say(120, TOP + ROW * (1 + d), WHITE, "in use");
    }
}

static void card_line(u32 y, u32 i, u32 missing) {
    char t[8]; u32 bad = missing || room->line[i].count > room->line[i].own || room->line[i].count > room->line[i].limit;
    put(number(t, room->line[i].count), "x");
    say(16, y, bad ? RED : WHITE, t);
    say(32, y, bad ? RED : WHITE, card_name(room->line[i].card, SAVE[4] & 0x7F));
}

// Fields and card backs: 0 is the original look, the others open with the victories named in fields.toml.
static const Choice *choice(u32 page, u32 n) { return page == FIELDS ? &fields[n - 1].choice : &backs[n - 1].choice; }
static u32 choices(u32 page) { return 1 + (page == FIELDS ? COUNT(fields) : COUNT(backs)); }
static u8 *chosen(u32 page) { return page == FIELDS ? &room->look.field : &room->look.back; }
static const char *choice_name(u32 page, u32 n) { return n ? choice(page, n)->name : page == FIELDS ? "As in the campaign" : "Original"; }

static u32 beaten(u32 opponent) { return SAVE[0x1412 + 4 * opponent + 1]; }
static u32 is_open(u32 page, u32 n) {
    if (!n) return 1;
    const Choice *x = choice(page, n);
    if (x->champion) return room->look.champion;
    for (u32 i = 0; i < 2; i++)
        if (x->first[i]) for (u32 o = x->first[i]; o <= x->last[i]; o++) if (!beaten(o)) return 0;
    return 1;
}

static void draw(void) {
    u32 c = room->cursor[room->page];
    Recipe *r = &room->recipe[room->now];
    char t[40];
    sheet(32, 20, 224, 160);
    switch (room->page) {
    case HUB:
        title("Championship & Customise");
        for (u32 i = 0; i < COUNT(hub); i++) row(i < 5 ? 1 + 2 * i : 5 + i, c == i, hub[i]);
        say(24, TOP + ROW * 6, WHITE, choice_name(FIELDS, room->look.field));
        say(24, TOP + ROW * 8, WHITE, choice_name(BACKS, room->look.back));
        help("A Choose   B Back");
        break;
    case LIST:
        title("Deck Recipes");
        for (u32 i = 0; i < 10; i++) {
            u32 n = room->top[LIST] + i;
            const Recipe *x = &room->recipe[n];
            number(t, n + 1);
            if (n == c) say(2, TOP + ROW * i, YELLOW, ">");
            say(n < 9 ? 15 : 10, TOP + ROW * i, n == c ? YELLOW : WHITE, t);
            say(28, TOP + ROW * i, n == c ? YELLOW : WHITE, x->cards ? x->name : "- empty -");
            if (x->cards) size(150, TOP + ROW * i, n == c ? YELLOW : WHITE, x->card, x->cards);
        }
        help(r->cards ? "A Choose   B Back" : "A Save a deck here   B Back");
        break;
    case ACTIONS:
        title(r->name);
        for (u32 i = 0; i < COUNT(actions); i++) row(1 + i, c == i, actions[i]);
        help("A Choose   B Back");
        break;
    case FROM_DECK:
        title("Save which deck?");
        deck_rows();
        if (r->cards) { say(16, 100, RED, "It replaces the recipe"); say(16, 111, WHITE, r->name); }
        help("A Save   B Cancel");
        break;
    case TO_DECK:
        title("Replace which deck?");
        deck_rows();
        say(16, 89, WHITE, "The deck's cards now are lost,");
        say(16, 100, WHITE, "unless you saved it as a recipe.");
        if (room->problems) say(16, 122, RED, "Missing cards are left out.");
        help("A Replace it   B Cancel");
        break;
    case CHECK:
        title(room->problems ? "Not everything fits" : r->name);
        say(16, TOP, WHITE, "Main Deck"); say(110, TOP, WHITE, "Fusion Deck");
        number(t, room->main); say(80, TOP, room->main < 40 || room->main > 60 ? RED : WHITE, t);
        number(t, room->fusion); say(180, TOP, room->fusion > 20 ? RED : WHITE, t);
        if (print_of(r) != r->print) say(16, 33, RED, "The game's cards have changed since.");
        for (u32 i = 0, shown = 0; i < room->lines && shown < 8; i++) {
            u32 n = room->line[i].count, own = room->line[i].own, limit = room->line[i].limit;
            if (n <= own && n <= limit) continue;
            char *p = number(t, n); *p++ = 'x'; *p = 0;
            say(16, 46 + ROW * shown, RED, t);
            say(30, 46 + ROW * shown, WHITE, card_name(room->line[i].card, SAVE[4] & 0x7F));
            if (n > limit && limit <= own) number(put(t, "limit "), limit); else number(put(t, "own "), own);
            say(180, 46 + ROW * shown++, RED, t);
        }
        if (room->problems > 8) say(16, 134, RED, "and more");
        help(room->problems ? "A Load the rest   B Cancel" : "A Choose a deck   B Cancel");
        break;
    case VIEW:
        title(r->name);
        size(170, 6, WHITE, r->card, r->cards);
        for (u32 i = 0; i < 11 && room->top[VIEW] + i < room->lines; i++) card_line(TOP + ROW * i, room->top[VIEW] + i, 0);
        help("Up/Down   red: missing   B Back");
        break;
    case RENAME:
        title("Name of the recipe");
        say(40, 28, WHITE, room->name);
        { char *p = put(t, room->name); if (p - t < NAME) *p++ = '_', *p = 0; }
        say(40, 28, YELLOW, t);
        for (u32 y = 0; y < 5; y++)
            for (u32 x = 0; x < 13; x++) {
                char k[2] = { keys[y][x], 0 };
                say(22 + 14 * x, 50 + 14 * y, x == room->key_x && y == room->key_y ? YELLOW : WHITE, k);
                if (x == room->key_x && y == room->key_y) say(22 + 14 * x, 56 + 14 * y, YELLOW, "_");
            }
        say(16, 130, WHITE, "SELECT Ideas   START Done");
        help("A Letter  R Space  B Delete");
        break;
    case DELETE:
        title("Delete this recipe?");
        row(1, 0, r->name);
        help("A Delete   B Cancel");
        break;
    case NOTE:
        say(16, 60, WHITE, room->note);
        if (room->note2) say(16, 71, WHITE, room->note2);
        help("A Continue");
        break;
    case FIELDS: case BACKS:
        title(hub[room->page == FIELDS ? 2 : 3]);
        for (u32 i = 0; i < 10 && room->top[room->page] + i < choices(room->page); i++) {
            u32 n = room->top[room->page] + i, open = is_open(room->page, n);
            if (n == c) say(8, TOP + ROW * i, YELLOW, ">");
            say(16, TOP + ROW * i, n == c ? YELLOW : WHITE, open ? choice_name(room->page, n) : "? ? ?");
            if (n == *chosen(room->page)) say(118, TOP + ROW * i, YELLOW, "chosen");
        }
        if (is_open(room->page, c)) help("A Choose   B Back");
        else { say(16, 133, WHITE, "To open it:"); help(choice(room->page, c)->how); }
        break;
    }
    sheet_show(0x06010800, 0);
}

// ---- what the keys do ----

static void go(u32 page) { room->page = page; room->dirty = 1; }

static void note(const char *a, const char *b, u32 back) { room->note = a; room->note2 = b; room->back = back; go(NOTE); }

// The recipe as lines of equal cards, main deck first, with what is owned and allowed.
static void lines(void) {
    const Recipe *r = &room->recipe[room->now];
    room->lines = room->main = room->fusion = room->problems = 0;
    for (u32 part = 0; part < 2; part++)
        for (u32 i = 0; i < r->cards; i++) {
            u32 card = r->card[i], k;
            if (is_fusion(card) != part) continue;
            if (part) room->fusion++; else room->main++;
            for (k = 0; k < room->lines && room->line[k].card != card; k++) ;
            if (k == room->lines) {
                room->lines++;
                room->line[k].card = card; room->line[k].count = 0;
                room->line[k].own = OWNED[card];
                u32 limit = LIMITS[card], twin = same_card(card) & 0xFFFF;      // two pictures of a card share its limit
                if (twin)
                    for (u32 j = 0; j < k; j++)
                        if (room->line[j].card == twin) limit = limit > room->line[j].count ? limit - room->line[j].count : 0;
                room->line[k].limit = limit;
            }
            room->line[k].count++;
        }
    for (u32 k = 0; k < room->lines; k++)
        if (room->line[k].count > room->line[k].own || room->line[k].count > room->line[k].limit) room->problems++;
}

static void default_name(char *to, u32 i) { memset(to, 0, NAME + 1); number(put(to, "Recipe "), i + 1); }

static void save_deck(u32 deck) {
    Recipe *r = &room->recipe[room->now];
    u32 n = DECK_SIZE(deck);
    if (!n || n > RECIPE_CARDS) { note(n ? "This deck has more than 80 cards." : "This deck is empty.", n ? "A recipe has room for 60 + 20." : 0, FROM_DECK); sound(3); return; }
    if (!r->cards) default_name(r->name, room->now);
    memset(r->card, 0, sizeof r->card);
    for (u32 i = 0; i < n; i++) r->card[i] = DECK(deck)[i];
    r->cards = n;
    r->print = print_of(r);
    if (recipe_store(room->now)) {
        sound(1);
        memcpy(room->name, r->name, NAME + 1);
        room->back = LIST;
        go(RENAME);
    } else note("The save memory did not accept it.", 0, LIST), sound(3);
}

static void load_deck(u32 deck) {
    u16 *to = DECK(deck); u32 n = 0;
    for (u32 k = 0; k < room->lines; k++) {
        u32 count = room->line[k].count;
        if (count > room->line[k].own) count = room->line[k].own;
        if (count > room->line[k].limit) count = room->line[k].limit;
        while (count--) to[n++] = room->line[k].card;
    }
    DECK_SIZE(deck) = n;
    while (n < 128) to[n++] = 0;
    save_game();
    sound(1);
    if (deck_bad(deck) & 0xFF) note("Loaded, but the deck is not ready:", "40 to 60 cards, 20 in the Fusion Deck.", LIST);
    else note("The recipe is in your deck now.", 0, LIST);
}

static void copy_recipe(void) {
    for (u32 i = 0; i < RECIPES; i++)
        if (!room->recipe[i].cards) {
            u32 counter = room->recipe[i].counter;
            memcpy(&room->recipe[i], &room->recipe[room->now], sizeof(Recipe));
            room->recipe[i].counter = counter;
            if (!recipe_store(i)) { note("The save memory did not accept it.", 0, LIST); sound(3); return; }
            room->now = room->cursor[LIST] = i;
            room->top[LIST] = i < 5 ? 0 : i > RECIPES - 6 ? RECIPES - 10 : i - 4;
            sound(1); go(LIST);
            return;
        }
    note("All 24 places are taken.", "Delete a recipe first.", LIST); sound(3);
}

static u32 pressed(void) {                                      // new keys; the arrows repeat while held
    u32 k = KEYS_NEW, arrows = KEYS_HELD & (UP | DOWN | LEFT | RIGHT);
    if (!arrows || k & (UP | DOWN | LEFT | RIGHT)) room->repeat = 0;
    else if (++room->repeat >= 24) room->repeat = 18, k |= arrows;
    return k;
}

static void move(u32 k, u32 count, u32 view) {
    u8 *c = &room->cursor[room->page], *top = &room->top[room->page]; u32 old = *c;
    if (k & UP) *c = *c ? *c - 1 : count - 1;
    else if (k & DOWN) *c = *c + 1 < count ? *c + 1 : 0;
    else if (view && k & (LEFT | L)) *c = *c > view ? *c - view : 0;
    else if (view && k & (RIGHT | R)) *c = *c + view < count ? *c + view : count - 1;
    if (*c == old) return;
    if (view) { if (*c < *top) *top = *c; if (*c >= *top + view) *top = *c - view + 1; }
    room->dirty = 1; sound(0);
}

static void rename_keys(u32 k) {
    u32 n = 0; while (room->name[n]) n++;
    u32 x = room->key_x, y = room->key_y; char add = 0;
    if (k & LEFT) x = x ? x - 1 : 12;
    if (k & RIGHT) x = x < 12 ? x + 1 : 0;
    if (k & UP) y = y ? y - 1 : 4;
    if (k & DOWN) y = y < 4 ? y + 1 : 0;
    if (x != room->key_x || y != room->key_y) { room->key_x = x; room->key_y = y; room->dirty = 1; sound(0); return; }
    if (k & A) add = keys[y][x]; else if (k & (R | L)) add = ' ';
    if (add) { if (n < NAME && (add != ' ' || n)) room->name[n] = add, room->name[n + 1] = 0, sound(1); else sound(3); room->dirty = 1; }
    else if (k & B) { if (n) room->name[n - 1] = 0, sound(2); else sound(3); room->dirty = 1; }
    else if (k & SELECT) {
        memset(room->name, 0, NAME + 1); put(room->name, ideas[room->idea]);
        if (++room->idea == COUNT(ideas)) room->idea = 0;
        room->dirty = 1; sound(0);
    } else if (k & START) {
        while (n && room->name[n - 1] == ' ') room->name[--n] = 0;
        Recipe *r = &room->recipe[room->now];
        if (!n) default_name(room->name, room->now);
        memset(r->name, 0, NAME + 1); put(r->name, room->name);
        if (recipe_store(room->now)) sound(1), go(room->back);
        else note("The save memory did not accept it.", 0, LIST), sound(3);
    }
}

static void keys_now(void) {
    u32 k = pressed(), c;
    if (!k) return;
    Recipe *r = &room->recipe[room->now];
    if (room->page == RENAME) { rename_keys(k); return; }
    static const u8 parent[] = { [LIST] = HUB, [ACTIONS] = LIST, [FROM_DECK] = LIST, [TO_DECK] = CHECK, [CHECK] = ACTIONS, [VIEW] = ACTIONS, [DELETE] = ACTIONS };
    if (k & B && room->page != NOTE) {
        sound(2);
        if (room->page == HUB) room->leave = 1;
        else if (room->page >= FIELDS) room->next = HUB, room->leave = 3;       // the scene's own background comes back
        else go(room->page == FROM_DECK && r->cards ? ACTIONS : parent[room->page]);
        return;
    }
    switch (room->page) {
    case HUB:
        move(k, COUNT(hub), 0); c = room->cursor[HUB];
        if (!(k & A)) return;
        if (c == 0) {
            if (deck_bad(DECK_USED) & 0xFF) { note("Your deck is not ready:", "40 to 60 cards, 20 in the Fusion Deck.", HUB); sound(3); return; }
            room->leave = 2;
        } else if (c == 1) go(LIST);
        else if (c >= 4) room->leave = c;
        else {
            u32 page = c == 2 ? FIELDS : BACKS, now = *chosen(page);
            room->cursor[page] = now; room->top[page] = now > 9 ? now - 9 : 0;
            room->next = page; room->leave = 3;
        }
        sound(1);
        return;
    case LIST:
        move(k, RECIPES, 10); room->now = c = room->cursor[LIST];
        if (!(k & A)) return;
        room->cursor[ACTIONS] = 0; room->cursor[FROM_DECK] = DECK_USED < 3 ? DECK_USED : 0;
        sound(1); go(room->recipe[c].cards ? ACTIONS : FROM_DECK);
        return;
    case ACTIONS:
        move(k, COUNT(actions), 0); c = room->cursor[ACTIONS];
        if (!(k & A)) return;
        if (c == 4) { copy_recipe(); return; }
        sound(1);
        lines(); room->top[VIEW] = 0;
        if (c == 2) { memcpy(room->name, r->name, NAME + 1); room->back = ACTIONS; }
        go((const u8[]){ CHECK, VIEW, RENAME, FROM_DECK, 0, DELETE }[c]);
        return;
    case FROM_DECK:
        move(k, 3, 0);
        if (k & A) save_deck(room->cursor[FROM_DECK]);
        return;
    case CHECK:
        if (k & A) { room->cursor[TO_DECK] = DECK_USED < 3 ? DECK_USED : 0; sound(1); go(TO_DECK); }
        return;
    case TO_DECK:
        move(k, 3, 0);
        if (k & A) load_deck(room->cursor[TO_DECK]);
        return;
    case VIEW: {
        u32 last = room->lines > 11 ? room->lines - 11 : 0, t = room->top[VIEW];
        if (k & UP && t) t--; else if (k & DOWN && t < last) t++;
        else if (k & (LEFT | L)) t = t > 10 ? t - 10 : 0; else if (k & (RIGHT | R)) t = t + 10 < last ? t + 10 : last;
        if (t != room->top[VIEW]) room->top[VIEW] = t, room->dirty = 1, sound(0);
        return;
    }
    case DELETE:
        if (!(k & A)) return;
        r->cards = 0; memset(r->name, 0, NAME + 1); memset(r->card, 0, sizeof r->card);
        if (recipe_store(room->now)) sound(1), go(LIST); else note("The save memory did not accept it.", 0, LIST), sound(3);
        return;
    case NOTE:
        if (k & (A | B)) sound(1), go(room->back);
        return;
    case FIELDS: case BACKS:
        move(k, choices(room->page), 10); c = room->cursor[room->page];
        if (!(k & A)) return;
        if (!is_open(room->page, c)) { sound(3); return; }
        *chosen(room->page) = c; look_store(); sound(1); room->dirty = 1;
        return;
    }
}

// ---- fields and card backs ----

#define PALETTE ((volatile u16 *)0x05000000)

// The page's picture takes the background, in the place of the scene's own layers. Darker behind the names.
static void picture_show(const u16 *colour, u32 colours, u32 dark) {
    for (u32 i = 0; i < 16; i++) {
        u32 c = i < colours ? colour[i] : 0;
        PALETTE[240 + i] = c;
        PALETTE[224 + i] = c >> dark & (dark ? 0x3DEF : 0x7FFF);
    }
    *(volatile u16 *)0x0400000E = 0x030B;                       // tiles at 0x8000, map at 0x1800
    *(volatile u32 *)0x0400001C = 0;
    *(volatile u16 *)0x04000000 = (*(volatile u16 *)0x04000000 & 0xF0FF) | 0x0800;
}

static void field_show(u32 f) {
    volatile u16 *tiles = (volatile u16 *)0x06008000, *map = (volatile u16 *)0x06001800;
    const u16 *p = f ? fields[f - 1].picture : ((const void *const *)0x08C4EA4C)[0];
    const u16 *tile = p + 4 + p[0] + 4;                         // 4 words of size, colours, 4 of size, tiles, 4 of size, places
    u32 count = tile[-4];
    const u16 *place = tile + 16 * count + 4;
    for (u32 i = 0; i < 16 * count; i++) tiles[i] = tile[i];
    for (u32 i = place[-4]; i; i--, place += 2)
        for (u32 y = place[0] >> 8; y < 32; y += 4)
            for (u32 x = place[0] & 255; x < 32; x += 4) map[32 * y + x] = (x < 20 ? 0xE000 : 0xF000) | (place[1] & 0xFFF);
    picture_show(p + 4, is_open(FIELDS, f) ? p[0] : 0, 1);
}

// Some cards face down: the game's own picture of 32x32 pixels, in the colours of the back.
#define BACK_TILES ((const u16 *)0x086783CC)
#define BACK_COLOURS ((const u16 *)0x0867838C)
#define BACK_FIRST 5                                            // colours 5 to 11 are the pattern's alone; card frames use the others
static void back_show(u32 b) {
    volatile u16 *tiles = (volatile u16 *)0x06008000, *map = (volatile u16 *)0x06001800;
    u16 colour[16];
    for (u32 i = 0; i < 16; i++) colour[i] = BACK_COLOURS[i];
    if (b) for (u32 i = 0; i < 7; i++) colour[BACK_FIRST + i] = backs[b - 1].colour[i];
    colour[12] = 0x2442;
    for (u32 i = 0; i < 16 * 16; i++) {                         // around the card, 0 lets the backdrop through: 12 instead
        u32 t = BACK_TILES[i];
        for (u32 k = 0; k < 16; k += 4) if (!(t >> k & 15)) t |= 12 << k;
        tiles[i] = t;
    }
    for (u32 i = 0; i < 16; i++) tiles[256 + i] = 0xCCCC;
    for (u32 y = 0; y < 32; y++)
        for (u32 x = 0; x < 32; x++)
            map[32 * y + x] = 0xF000 | (x >= 21 && x < 29 && y >= 2 && y < 18 && is_open(BACKS, b) ? (y - 2) % 4 * 4 + (x - 21) % 4 : 16);
    picture_show(colour, 16, 0);
}

static void preview(void) {
    if (room->page == FIELDS) field_show(room->cursor[FIELDS]);
    if (room->page == BACKS) back_show(room->cursor[BACKS]);
}

// 0x0807A254, whenever the duel's screen is set up: colours the card backs, and says which picture lies behind the mat.
// `number`: what the game wants (by campaign Level).
const void *field_picture(u32 number) {
    Look look; look_load(&look);
    if (look.back) for (u32 i = 0; i < 7; i++)                 // on the field, and in the hands
        PALETTE[16 + BACK_FIRST + i] = PALETTE[256 + BACK_FIRST + i] = backs[look.back - 1].colour[i];
    const u16 *mat;
    const void *place = shadow_place(&mat);                     // a Shadow Encounter has a place of its own
    if (place) { for (u32 i = 0; i < 16; i++) PALETTE[80 + i] = mat[i]; return place; }
    u32 f = look.field;
    if (!f) return ((const void *const *)0x08C4EA4C)[number];
    mat = fields[f - 1].mat;
    if (mat) for (u32 i = 0; i < 16; i++) PALETTE[80 + i] = mat[i];
    return fields[f - 1].picture;
}

// The sprites' colours, 16 = full brightness. 0x0802743C: the opponent's hand comes out of the dark;
// 0x0807A3DC: back from a card's own page.
void back_fade(const u16 *from, u32 bright) {
    Look look; look_load(&look);
    u16 colour[16];
    for (u32 i = 0; i < 16; i++) colour[i] = look.back && i >= BACK_FIRST && i < BACK_FIRST + 7 ? backs[look.back - 1].colour[i - BACK_FIRST] : from[i];
    dimmed(colour, 0, bright);
}

// ---- the first deck of a new campaign ----

static const struct { u32 mark; u16 card[3][RECIPE_CARDS]; } starter = { 0x4B1D4B29, { { 0 } } };      // make_patch.py: starter_decks.toml

// Instead of the decks that the game has just drawn: their cards leave the trunk again, these come. A place without a list keeps its own.
void starter_deck(void) {
    for (u32 d = 0; d < 3; d++) {
        const volatile u16 *card = starter.card[d];             // filled in after compiling
        u16 *deck = DECK(d);
        if (!card[0]) continue;
        for (u32 i = 0; i < DECK_SIZE(d); i++) { OWNED[deck[i]]--; deck[i] = 0; }
        u32 n = 0;
        for (; n < RECIPE_CARDS && card[n]; n++) { deck[n] = card[n]; OWNED[card[n]]++; }
        DECK_SIZE(d) = n;
    }
}

// ---- the mode ----

// The two copies of the Championship's block say it: titles won, or the reward of a title that an older version noted.
static void champion_seen(void) {
    for (u32 at = SAVE_AT + 0x2000; at <= SAVE_AT + 0x2100 && !room->look.champion; at += 0x100) {
        u32 block[16]; const u8 *b = (const u8 *)block;
        read_save(at, block, sizeof block);
        if (block[0] != 0x48435643 || sum(block, 60) != block[15]) continue;    // "CVCH"
        if (b[58] || b[23]) { room->look.champion = 1; look_store(); }
    }
}

u32 mode(void) {
    switch (MODE_STEP) {
    case 0:
        memset(room, 0, sizeof *room);
        for (u32 i = 0; i < RECIPES; i++) recipe_load(i);
        look_load(&room->look); champion_seen();
        MODE_STEP = 1;
        break;
    case 1:                                                     // the picture is dark
        scene();
        preview();
        draw(); room->dirty = 0; room->leave = 0;
        MODE_STEP = 2;
        break;
    case 2:
        if (room->page < FIELDS) scene_back();
        scene_text();
        if (fade_in(4) & 0xFFFF) MODE_STEP = 3;
        break;
    case 3:
        if (room->page < FIELDS) scene_back();
        scene_text();
        keys_now();
        if (room->dirty) { preview(); draw(); room->dirty = 0; }
        if (room->leave) MODE_STEP = 4;
        break;
    case 4:
        if (!(fade_out(4) & 0xFFFF)) break;
        scene_end();
        if (room->leave == 1) to_options();
        else if (room->leave == 2) switch_mode(champion_mode);
        else if (room->leave == 4) shadow_list();
        else if (room->leave == 5) cup_open();
        else { room->page = room->next; MODE_STEP = 1; }
        break;
    }
    return 0;
}

u32 launch(void) { switch_mode((u32)mode | 1); return 0; }      // chosen in the options, which have faded out

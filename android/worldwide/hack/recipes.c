// Deck Recipes: 24 decks with a name, in a part of the save the game leaves empty (from 0x2800 on), each in two copies. Part of screen.c.
// Cards are moved only by the game's own routines, from the trunk into the deck and back, so nothing can appear or get lost; and nothing is swapped for another card.

#define RECIPES 24
#define RECIPE_MARK 0x4452                                          // "RD"
#define RECIPE_AT(i, copy) (0x0E002800 + 0x1500 * (copy) + sizeof(Recipe) * (i))
#define NAME 15
enum { MAIN_MOST = 60, SIDE_MOST = 15, FUSION_MOST = 20, RECIPE_CARDS = MAIN_MOST + SIDE_MOST + FUSION_MOST };
typedef struct {
    u16 mark; u8 version, spare; u32 counter;                       // the higher one of the two copies counts
    char name[NAME + 1];
    u8 part[3], cards;                                              // how many in the Main Deck, the Side Deck, the Fusion Deck, and all; 0: an empty place
    u16 card[RECIPE_CARDS], zero;                                   // in this order
    u32 sum;
} Recipe;
_Static_assert(sizeof(Recipe) == 224 && RECIPES * sizeof(Recipe) == 0x1500, "size");
typedef struct { u16 card; u8 part, n, got, spare; } Line;          // part: 0 to 2 monsters, Spells, Traps of the Main Deck, 3 Fusion Deck, 4 Side Deck
typedef struct {
    Recipe r;
    char name[NAME + 1];
    u8 now, lines, x, y, idea, what, fresh, top;                    // now: which recipe; what: P_SURE is about; fresh: just saved, now it gets its name
    u16 missing, left;
    Line line[RECIPE_CARDS];
} Recipes;
#define rc ((Recipes *)0x0202D600)                                  // free: added_cards.py's lists end at 0x0202B600, progress.h begins at 0x0202DA00
_Static_assert(sizeof(Recipes) <= 0x400, "progress.h is behind it");

F(to_trunk, 0x8AF18, void, u32);
F(from_trunk, 0x8B094, void, u32);
F(to_main, 0x8AF6C, void, u32);                                     // these three do nothing if the rules or the space are against it
F(to_side, 0x8AFD0, void, u32);
F(to_fusion, 0x8B034, void, u32);
F(from_main, 0x8B0E4, void, u32);
F(from_side, 0x8B170, void, u32);
F(from_fusion, 0x8B1FC, void, u32);
F(copies_allowed, 0x8ABD8, u32, u32);
F(save_game, 0x88EB8, void, void);

// ---- the store ----

static u32 recipe_good(const Recipe *r) {
    if (r->mark != RECIPE_MARK || r->version != 1 || sum_bytes(r, sizeof *r - 4) != r->sum) return 0;
    if (r->part[0] > MAIN_MOST || r->part[1] > SIDE_MOST || r->part[2] > FUSION_MOST || r->part[0] + r->part[1] + r->part[2] != r->cards || r->name[NAME]) return 0;
    for (u32 i = 0; i < r->cards; i++) if (!r->card[i] || r->card[i] > LAST_CARD) return 0;
    return 1;
}
static void recipe_read(u32 i, u32 copy) { volatile u8 *f = (volatile u8 *)RECIPE_AT(i, copy), *t = (volatile u8 *)&rc->r; for (u32 k = 0; k < sizeof(Recipe); k++) t[k] = f[k]; }
static u32 recipe_counter(u32 i, u32 copy) { volatile u8 *f = (volatile u8 *)RECIPE_AT(i, copy); return f[4] | f[5] << 8 | f[6] << 16 | f[7] << 24; }
static void recipe_load(u32 i) {                                    // -> rc->r; cards = 0 if there is none
    u32 newer = recipe_counter(i, 1) > recipe_counter(i, 0);
    recipe_read(i, newer); if (recipe_good(&rc->r)) return;
    recipe_read(i, !newer); if (recipe_good(&rc->r)) return;
    memset(&rc->r, 0, sizeof rc->r);
}
static u32 recipe_store(u32 i) {                                    // over the older copy, so the one before stays whole. -> 1 if it can be read back
    Recipe *r = &rc->r;
    r->mark = RECIPE_MARK; r->version = 1; r->counter++; r->zero = 0; r->spare = 0;
    r->sum = sum_bytes(r, sizeof *r - 4);
    volatile u8 *t = (volatile u8 *)RECIPE_AT(i, r->counter & 1);
    for (u32 k = 0; k < sizeof *r; k++) t[k] = ((u8 *)r)[k];
    for (u32 k = 0; k < sizeof *r; k++) if (t[k] != ((u8 *)r)[k]) { recipe_load(i); return 0; }
    return 1;
}

// ---- deck and recipe ----

static u32 in_part(u32 word, u32 part) { return word >> (10 + 2 * part) & 3; }                                // 0 Main Deck, 1 Side Deck, 2 Fusion Deck
static u32 recipe_from_deck(void) {                                 // -> 1, or 0 if the deck is empty
    Recipe *r = &rc->r; u32 n = 0;
    memset(r->card, 0, sizeof r->card);
    for (u32 p = 0; p < 3; p++) {
        u32 before = n;
        for (u32 i = 1; i <= LAST_CARD; i++) for (u32 k = in_part(TRUNK(i), p); k && n < RECIPE_CARDS; k--) r->card[n++] = i;
        r->part[p] = n - before;
    }
    return r->cards = n;
}
static u32 kind_of_line(u32 i) {                                    // of card i of the recipe
    const Recipe *r = &rc->r; u32 type = STAT(r->card[i]) >> 20 & 31;
    return i >= r->part[0] + r->part[1] ? 3u : i >= r->part[0] ? 4u : type == 22 ? 1u : type == 21 ? 2u : 0u;
}
static void recipe_lines(void) {                                    // equal cards together, and how many of them can be had
    const Recipe *r = &rc->r;
    rc->lines = 0; rc->missing = 0;
    for (u32 part = 0; part < 5; part++) for (u32 i = 0; i < r->cards; i++) {
        if (kind_of_line(i) != part) continue;
        Line *l = rc->line + rc->lines;
        if (rc->lines && l[-1].card == r->card[i] && l[-1].part == part) l--;
        else { rc->lines++; l->card = r->card[i]; l->part = part; l->n = l->got = 0; }
        l->n++;
    }
    for (u32 i = 0; i < rc->lines; i++) {
        Line *l = rc->line + i; u32 t = TRUNK(l->card), own = (t & 1023) + in_part(t, 0) + in_part(t, 1) + in_part(t, 2), most = copies_allowed(l->card);
        if (most > own) most = own;
        for (u32 k = 0; k < i; k++) if (rc->line[k].card == l->card) most -= rc->line[k].got;
        l->got = l->n < most ? l->n : most;
        rc->missing += l->n - l->got;
    }
}
static void deck_from_recipe(void) {
    static void (*const out[])(u32) = {(void *)0x0808B0E5, (void *)0x0808B171, (void *)0x0808B1FD}, (*const in[])(u32) = {(void *)0x0808AF6D, (void *)0x0808AFD1, (void *)0x0808B035};
    const Recipe *r = &rc->r;
    for (u32 i = 1; i <= LAST_CARD; i++) for (u32 p = 0; p < 3; p++) for (u32 k = in_part(TRUNK(i), p); k; k--) { out[p](i); to_trunk(i); }
    rc->left = 0;
    for (u32 i = 0; i < r->cards; i++) {
        u32 c = r->card[i], p = i < r->part[0] ? 0 : i < r->part[0] + r->part[1] ? 1 : 2, before = in_part(TRUNK(c), p);
        if (!(TRUNK(c) & 1023)) { rc->left++; continue; }
        in[p](c);
        if (in_part(TRUNK(c), p) > before) from_trunk(c); else rc->left++;              // against the rules: it stays in the trunk
    }
    save_game();
}

// ---- the pages ----

static const char *const LETTERS[] = {"ABCDEFGHIJKLM", "NOPQRSTUVWXYZ", "abcdefghijklm", "nopqrstuvwxyz", "0123456789-&'"};
static const char *const IDEA[] = {"Dragon Deck", "Spellcasters", "Warriors", "Fiends", "Zombies", "Machines", "Ritual Deck", "Fusion Deck", "Convergence", "Beatdown", "Control", "Tournament", "God Deck", "Test"};
#define IDEAS (sizeof IDEA / sizeof *IDEA)
enum { R_LOAD, R_LOOK, R_NAME, R_SAVE, R_COPY, R_DELETE, R_ACTIONS };
enum { ON_SAVE, ON_DELETE, SAID_LOADED, SAID_EMPTY, SAID_FULL, SAID_BAD };                                  // what P_SURE says
static u32 name_length(const char *t) { u32 n = 0; while (t[n]) n++; return n; }
static void show_page(u32 page) { room->page = page; room->cursor = 0; rc->top = 0; room->dirty = 1; }
static void show_recipe(void) { recipe_load(rc->now); show_page(rc->r.cards ? P_RECIPE : P_RECIPES); if (room->page == P_RECIPES) room->cursor = rc->now; }
static void sure(u32 what) { rc->what = what; show_page(P_SURE); }
static u32 recipe_rows(void) { return room->page == P_RECIPES ? RECIPES : room->page == P_RECIPE ? R_ACTIONS : room->page == P_CONTENT ? rc->lines : 0; }
static u32 parts_text(u32 x, u32 y, u32 c) {
    x = number(x, y, c, rc->r.part[0]);
    if (rc->r.part[2]) { x = text(x, y, c, "+"); x = number(x, y, c, rc->r.part[2]); }
    if (rc->r.part[1]) { x = text(x + 3, y, c, "("); x = number(x, y, c, rc->r.part[1]); x = text(x, y, c, ")"); }
    return x;
}
static void draw_line(u32 y, const Line *l, u32 c) {
    static const char *const PART[] = {"Monster", "Magic", "Trap", "Fusion", "Side"};
    text(10, y, GREY, PART[l->part]); u32 x = number(56, y, c, l->n); text(x, y, c, "x");
    text(74, y, c, economy->card[l->card]);
    if (l->got < l->n) { x = text(206, y, RED, "-"); number(x, y, RED, l->n - l->got); }
}
static void draw_recipes(void) {
    static const char *const ACTION[] = {"Load into my deck", "Look at the cards", "Rename", "Save my deck here", "Copy", "Delete"};
    u32 here = room->cursor, all = recipe_rows(), top = here < ROWS - 1 || all <= ROWS ? 0 : here + 2 > all ? all - ROWS : here + 2 - ROWS, x;
    Recipe *r = &rc->r;
    title(room->page == P_RECIPES || !r->cards ? "DECK RECIPES" : r->name);
    if (room->page != P_RECIPES && r->cards) text_right(234, 2, GREY, "Deck Recipes");
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    if (top) text(228, 16, GREY, "^");
    if (top + ROWS < all) text(228, 113, GREY, "v");
    switch (room->page) {
    case P_RECIPES:
        for (u32 i = top; i < top + ROWS; i++) {
            u32 y = 19 + 11 * (i - top), c = i == here ? YELLOW : WHITE;
            recipe_load(i);
            if (i == here) text(8, y, YELLOW, ">");
            number(i < 9 ? 24 : 18, y, GREY, i + 1);
            if (r->cards) { text(38, y, c, r->name); parts_text(160, y, i == here ? YELLOW : GREY); } else text(38, y, i == here ? YELLOW : GREY, "- empty -");
        }
        recipe_load(rc->now = here);
        text(10, 126, WHITE, "Your deck now:"); { u32 n[3] = {0, 0, 0}; for (u32 i = 1; i <= LAST_CARD; i++) for (u32 p = 0; p < 3; p++) n[p] += in_part(TRUNK(i), p);
            x = number(94, 126, WHITE, n[0]); x = text(x + 3, 126, GREY, "Main,"); x = number(x + 5, 126, WHITE, n[2]); x = text(x + 3, 126, GREY, "Fusion,"); x = number(x + 5, 126, WHITE, n[1]); text(x + 3, 126, GREY, "Side"); }
        text(10, 136, GREY, "A recipe takes no cards away from you.");
        help(r->cards ? "A Choose     B Back" : "A Save my deck here     B Back");
        break;
    case P_RECIPE:
        for (u32 i = 0; i < R_ACTIONS; i++) {
            if (i == here) text(8, 22 + 12 * i, YELLOW, ">");
            text(18, 22 + 12 * i, i == here ? YELLOW : WHITE, ACTION[i]);
        }
        text(150, 22, GREY, "Main Deck"); text(150, 34, GREY, "Fusion Deck"); text(150, 46, GREY, "Side Deck");
        for (u32 i = 0; i < 3; i++) number(214, 22 + 12 * i, WHITE, r->part[i ? 3 - i : 0]);
        if (rc->missing) { x = number(10, 131, RED, rc->missing); text(x + 3, 131, RED, rc->missing == 1 ? "card is missing or not allowed." : "cards are missing or not allowed."); }
        else text(10, 131, GREEN, "You have every card for it.");
        help("A Choose     B Back");
        break;
    case P_CONTENT:
        for (u32 i = top; i < all && i < top + ROWS; i++) draw_line(19 + 11 * (i - top), rc->line + i, i == here ? YELLOW : WHITE);
        x = number(10, 131, WHITE, r->cards); text(x + 3, 131, GREY, "cards.  Red: so many are missing.");
        help("Up, Down     B Back");
        break;
    case P_LOAD: {
        u32 y = 19, n = 0;
        if (!rc->missing) { text(10, 24, WHITE, "Your deck is replaced by this recipe."); text(10, 36, WHITE, "Its cards go back into your trunk."); text(10, 60, GREY, "If you want to keep the deck as it is,"); text(10, 72, GREY, "save it as a recipe first."); }
        else {
            for (u32 i = 0; i < rc->lines; i++) if (rc->line[i].got < rc->line[i].n && n++ < 7) { draw_line(y, rc->line + i, WHITE); y += 11; }
            if (n > 7) text(10, y, GREY, "and more"); else text(10, y + 3, GREY, "These are left out, nothing takes their place.");
            text(10, 109, WHITE, "Your deck now goes back into the trunk.");
        }
        if (rc->missing) { x = text(10, 131, RED, "Missing or not allowed:"); number(x + 4, 131, RED, rc->missing); } else text(10, 131, GREEN, "You have every card for it.");
        help(rc->missing ? "A Load the rest     B Cancel" : "A Load     B Cancel");
        break; }
    case P_NAME:
        x = text(18, 24, YELLOW, rc->name); if (name_length(rc->name) < NAME) text(x, 24, YELLOW, "-");
        for (u32 j = 0; j < 5; j++) for (u32 i = 0; i < 13; i++) {
            u32 on = i == rc->x && j == rc->y;
            if (on) fill(15 + 16 * i, 40 + 15 * j, 13, 12, LINE);
            letter(18 + 16 * i, 42 + 15 * j, on ? YELLOW : WHITE, LETTERS[j][i]);
        }
        text(10, 126, GREY, "R Space     SELECT Suggestion"); text(10, 136, WHITE, "START Done");
        help("A Letter     B Delete");
        break;
    case P_SURE: {
        static const char *const LINE1[] = {"Your deck replaces this recipe:", "Delete this recipe?", "The recipe is in your deck now.", "Your deck is empty.", "All 24 places are taken.", "The save memory did not accept it."};
        text(18, 40, WHITE, LINE1[rc->what]);
        if (rc->what <= ON_DELETE) { text(18, 56, YELLOW, r->name); text(18, 72, GREY, rc->what == ON_SAVE ? "The cards it had before are forgotten." : "Your deck and cards stay as they are."); }
        if (rc->what == SAID_LOADED && rc->left) { x = number(18, 56, RED, rc->left); text(x + 3, 56, RED, rc->left == 1 ? "card was left out." : "cards were left out."); }
        if (rc->what == SAID_LOADED && DECK_SIZE < 40) { x = number(18, 72, RED, DECK_SIZE); text(x + 3, 72, RED, "cards in the Main Deck, 40 are needed."); }
        if (rc->what == SAID_FULL) text(18, 56, GREY, "Delete a recipe first.");
        help(rc->what == ON_SAVE ? "A Replace it     B Cancel" : rc->what == ON_DELETE ? "A Delete     B Cancel" : "A Go on");
        break; }
    }
}

// ---- the keys ----

static void first_name(void) { char *t = rc->r.name; const char *f = "Recipe "; memset(t, 0, NAME + 1); while (*f) *t++ = *f++; u32 n = rc->now + 1; if (n > 9) *t++ = '0' + (n >= 20 ? 2 : 1), n -= n >= 20 ? 20 : 10; *t = '0' + n; }
static void ask_name(u32 fresh) { memcpy(rc->name, rc->r.name, NAME + 1); rc->x = rc->y = 0; rc->fresh = fresh; show_page(P_NAME); }
static void save_deck(void) {
    u32 fresh = !rc->r.cards;
    if (!recipe_from_deck()) { recipe_load(rc->now); sound(3); sure(SAID_EMPTY); return; }
    if (fresh) first_name();
    if (!recipe_store(rc->now)) { sound(3); sure(SAID_BAD); return; }
    sound(1); recipe_lines();
    if (fresh) ask_name(1); else show_page(P_RECIPE);
}
static void copy_recipe(void) {
    Recipe *r = &rc->r;
    for (u32 i = 0; i < RECIPES; i++) {
        recipe_load(i); if (r->cards) continue;
        u32 a = recipe_counter(i, 0), b = recipe_counter(i, 1), high = a + 1 > b + 1 ? a : b;                 // empty memory reads as 0xFFFFFFFF: 0 then
        recipe_load(rc->now); r->counter = high + 1 ? high : 0;
        if (!recipe_store(i)) { recipe_load(rc->now); sound(3); sure(SAID_BAD); return; }
        sound(1); show_page(P_RECIPES); room->cursor = rc->now = i; return;
    }
    recipe_load(rc->now); sound(3); sure(SAID_FULL);
}
static void name_keys(u32 k) {
    u32 n = name_length(rc->name); char add = 0;
    room->dirty = 1;
    if (k & (UP | DOWN | LEFT | RIGHT)) {
        if (k & LEFT) rc->x = rc->x ? rc->x - 1 : 12;
        if (k & RIGHT) rc->x = rc->x < 12 ? rc->x + 1 : 0;
        if (k & UP) rc->y = rc->y ? rc->y - 1 : 4;
        if (k & DOWN) rc->y = rc->y < 4 ? rc->y + 1 : 0;
        sound(0); return;
    }
    if (k & A) add = LETTERS[rc->y][rc->x]; else if (k & (R_KEY | L)) add = ' ';
    if (add) { if (n < NAME && (add != ' ' || n)) { rc->name[n] = add; rc->name[n + 1] = 0; sound(1); } else sound(3); }
    else if (k & B) { if (n) rc->name[n - 1] = 0, sound(2); else sound(3); }
    else if (k & SELECT) { const char *f = IDEA[rc->idea]; char *t = rc->name; memset(t, 0, NAME + 1); while (*f) *t++ = *f++; if (++rc->idea >= IDEAS) rc->idea = 0; sound(0); }
    else if (k & START) {
        while (n && rc->name[n - 1] == ' ') rc->name[--n] = 0;
        memset(rc->r.name, 0, NAME + 1);
        if (n) memcpy(rc->r.name, rc->name, n); else first_name();
        if (!recipe_store(rc->now)) { sound(3); sure(SAID_BAD); return; }
        sound(1); if (rc->fresh) { show_page(P_RECIPES); room->cursor = rc->now; } else { recipe_lines(); show_page(P_RECIPE); room->cursor = R_NAME; }
    }
}
static void recipe_keys(u32 k) {                                    // every page but the way out of the first one changes at once, without the screen going dark
    u32 c = room->cursor, all = recipe_rows();
    if (room->page == P_NAME) { name_keys(k); return; }
    if (k & B) {
        sound(2);
        switch (room->page) {
        case P_RECIPES: room->leave = DO_BACK; return;
        case P_RECIPE: show_page(P_RECIPES); room->cursor = rc->now; return;
        }
        show_recipe(); if (room->page == P_RECIPE) recipe_lines(); return;
    }
    if (all && k & (UP | DOWN | LEFT | RIGHT)) {
        if (k & UP) c = c ? c - 1 : all - 1;
        else if (k & DOWN) c = c + 1 < all ? c + 1 : 0;
        else if (k & LEFT) c = c > 8 ? c - 8 : 0;
        else c = c + 8 < all ? c + 8 : all - 1;
        if (c != room->cursor) { room->cursor = c; sound(0); room->dirty = 1; }
        return;
    }
    if (!(k & A)) return;
    switch (room->page) {
    case P_RECIPES: rc->now = c; recipe_load(c); if (rc->r.cards) { sound(1); recipe_lines(); show_page(P_RECIPE); } else save_deck(); return;
    case P_RECIPE:
        if (c == R_COPY) { copy_recipe(); return; }
        sound(1);
        switch (c) {
        case R_LOAD: show_page(P_LOAD); return;
        case R_LOOK: show_page(P_CONTENT); return;
        case R_NAME: ask_name(0); return;
        case R_SAVE: sure(ON_SAVE); return;
        case R_DELETE: sure(ON_DELETE); return;
        }
        return;
    case P_LOAD: deck_from_recipe(); sound(1); sure(SAID_LOADED); return;
    case P_SURE:
        if (rc->what == ON_SAVE) { save_deck(); return; }
        sound(1);
        if (rc->what == ON_DELETE) { u32 n = rc->r.counter; memset(&rc->r, 0, sizeof rc->r); rc->r.counter = n; if (!recipe_store(rc->now)) { sure(SAID_BAD); return; } }
        show_recipe(); if (room->page == P_RECIPE) recipe_lines();
    }
}
static u32 recipes_saved(void) { u32 n = 0; for (u32 i = 0; i < RECIPES; i++) { recipe_load(i); n += rc->r.cards != 0; } return n; }

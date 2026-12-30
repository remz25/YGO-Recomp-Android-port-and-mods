// Our own screens: one picture of 240x160 pixels in 15 colours, drawn with the game's small letters. Included by wwe.c.

#define FONT ((const u8 *)0x08359600)                               // 8x8, one bit a pixel; in the order of the Japanese character set
enum { NONE, WHITE, YELLOW, RED, BLUE, GREEN, GREY, PANEL, LINE, DARK, SHADE };
static const u16 COLOUR[] = {0x2C62, 0x7FFF, 0x23FF, 0x295F, 0x7F2C, 0x2FEA, 0x5EF7, 0x40C4, 0x6E6B, 0x1C41, 0x0821};
#define REG(o) (*(volatile u16 *)(0x04000000 + (o)))

#define NOTE ((volatile u32 *)0x06014200)                            // 128 x 16 pixels of the map's sprites that it uses on no day, and 16 more ten rows below: the marks; the note
static void pixel(u32 x, u32 y, u32 c) {
    if (x >= (room->target ? 128 : 240) || y >= 160) return;
    volatile u32 *row = room->target ? NOTE + ((y >> 3) * 32 + (y & 16 ? -64 : 320) + (s32)(x >> 3)) * 8 + (y & 7) : SCREEN + ((y >> 3) * 30 + (x >> 3) + 1) * 8 + (y & 7);
    u32 s = 4 * (x & 7);
    *row = (*row & ~(15u << s)) | c << s;
}
static void fill(u32 x, u32 y, u32 w, u32 h, u32 c) {
    u32 all = c * 0x11111111;
    for (u32 j = y; j < y + h; j++)
        for (u32 i = x; i < x + w;) {
            if (!(i & 7) && i + 8 <= x + w) { SCREEN[((j >> 3) * 30 + (i >> 3) + 1) * 8 + (j & 7)] = all; i += 8; }
            else pixel(i++, j, c);
        }
}
static void frame(u32 x, u32 y, u32 w, u32 h) { fill(x, y, w, h, LINE); fill(x + 1, y + 1, w - 2, h - 2, PANEL); }
static s32 glyph(u32 ch) {
    static const char SIGN[] = ",.:;?!-/'()+=<>%&#*";
    static const u8 PLACE[] = {0x9D, 0x9C, 0x9A, 0x99, 0x98, 0x97, 0x83, 0x82, 0x7A, 0x77, 0x76, 0x65, 0x5F, 0x5D, 0x5C, 0x4D, 0x4B, 0x4C, 0x4A};
    if (ch >= 'a') return ch;
    if (ch >= '0' && ch <= '9') return ch - 1;
    if (ch >= 'A' && ch <= 'Z') return ch - 1;
    for (u32 i = 0; SIGN[i]; i++) if ((u8)SIGN[i] == ch) return -(s32)PLACE[i];
    return ' ';
}
static u32 letter(u32 x, u32 y, u32 c, u32 ch) {                    // -> width
    const u8 *g = FONT + 8 * glyph(ch);
    u32 any = 0, left = 0, right = 7;
    if (ch == ' ') return 4;
    if (ch == ',') y += 2;                                          // the Japanese one hangs higher
    for (u32 i = 0; i < 8; i++) any |= g[i];
    if (!any) return 4;
    while (!(any >> (7 - left) & 1)) left++;
    while (!(any >> (7 - right) & 1)) right--;
    if (c) for (u32 j = 0; j < 8; j++) for (u32 i = left; i <= right; i++) if (g[j] >> (7 - i) & 1) pixel(x + i - left, y + j, c);
    return right - left + 2;
}
static u32 text(u32 x, u32 y, u32 c, const char *t) { while (*t) x += letter(x, y, c, (u8)*t++); return x; }
static void text_right(u32 x, u32 y, u32 c, const char *t) { u32 w = 0; for (const char *s = t; *s;) w += letter(0, 0, 0, (u8)*s++); text(x - w + 1, y, c, t); }
static u32 number(u32 x, u32 y, u32 c, u32 n) {
    char t[10]; u32 i = 9;
    t[9] = 0;
    do { if (i == 6 || i == 2) t[--i] = ','; u32 q = __aeabi_uidiv(n, 10); t[--i] = '0' + n - 10 * q; n = q; } while (n);
    return text(x, y, c, t + i);
}

static void begin_screen(void) {
    REG(0) = 0x80;                                                  // white until it is ready
    G(0x40E, u16) = 1;                                              // what the game copies in every picture: only the sprites, as its own screens begin; else its text covers ours after loading
    for (u32 i = 0; i < sizeof COLOUR / 2; i++) ((volatile u16 *)0x05000000)[i] = COLOUR[i];
    for (u32 i = 0; i < 601 * 8; i++) SCREEN[i] = 0;
    volatile u16 *map = (volatile u16 *)0x0600F800;
    for (u32 y = 0; y < 32; y++) for (u32 x = 0; x < 32; x++) map[32 * y + x] = x < 30 && y < 20 ? 30 * y + x + 1 : 0;
    REG(8) = 0x1F00;
    REG(0x10) = REG(0x12) = 0;
    REG(0x4C) = 0; REG(0x50) = 0xE1; REG(0x54) = 16;
}

static const char *const DAY[] = {"Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"};
static const char *const DAYS[] = {"SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY"};
enum { DO_CUP = 1, DO_BOSS, DO_AGAIN, DO_BACK, DO_DUEL };

static void title(const char *t) { fill(0, 0, 240, 12, DARK); text(6, 2, YELLOW, t); }
static void help(const char *t) { fill(0, 149, 240, 11, DARK); text(6, 151, GREY, t); }

static const char *event(u32 w, u32 d, u32 *colour) {               // what the old game has on that day
    u32 cup = old_cup(w), last = w > 1 && d == 0 ? old_cup(w - 1) : 0;
    *colour = WHITE;
    if (last) return last == 1 ? "Challenge Cup: final" : "K.C. Cup: final";
    if (cup && d == 5) return cup == 1 ? "Challenge Cup: round 1" : "K.C. Cup: round 1";
    if (cup && d == 6) return cup == 1 ? "Challenge Cup: round 2" : "K.C. Cup: round 2";
    if (d == 6) return "Duel Tournament";
    *colour = GREY;
    if (d == 0 && w >= 8 && !modulo(w - 8, 3)) return "Ghouls arrive";
    if (d == 0 && w >= 9 && !modulo(w - 9, 3)) return "Ghouls leave";
    if (d == 1 && !modulo(w, 5)) return "Target Week begins";
    if (d == 1 && w > 1 && !modulo(w - 1, 5)) return "Target Week ends";
    if (d == 2) return "Duelist Weekly";
    return "";
}
static void add(u32 what) { room->item[room->items++] = what; }
static void draw_economy(void);
static u32 marked(u32 y, u32 what) {                                // colour of a line the player can choose
    u32 here = room->items && room->item[room->cursor] == what;
    if (here) text(8, y, YELLOW, ">");
    return here ? YELLOW : WHITE;
}
#define P_BOSSES P_FIRST
#include "city.c"
#include "recipes.c"
#include "catalogue.c"
static void begin_with(u32 what, u32 words);
#include "events.c"

static void draw_week(void) {
    Block *b = b_;
    u32 w = week(), today = weekday(), c;
    title("WEEK"); number(38, 2, YELLOW, w); text(70, 2, WHITE, DAYS[today]);
    text_right(234, 2, GREY, "Weekly Overview");
    frame(4, 15, 232, 74);
    for (u32 d = 0; d < 7; d++) {
        u32 y = 18 + 10 * d;
        const char *e = event(w, d, &c);
        if (d == today) fill(5, y - 1, 230, 10, LINE);
        text(10, y, d < today ? GREY : d == today ? YELLOW : WHITE, DAY[d]);
        text(36, y, d < today ? GREY : d == today ? WHITE : c, e);
        if (d < today) text_right(230, y, GREY, "over");
        else if (d == today) text_right(230, y, YELLOW, "TODAY");
    }
    frame(4, 92, 232, 54);
    c = marked(95, DO_CUP);
    text(18, 95, c, "Grand Championship");
    if (cup_running()) {
        u32 left = 6 - today;
        if (!left) text_right(230, 95, RED, "last day!");
        else { u32 x = number(170, 95, GREEN, left); text(x + 3, 95, GREEN, left == 1 ? "day left" : "days left"); }
    } else {
        u32 n = __aeabi_uidiv(w, data->weeks) + 1;
        if (cup_week(n) <= w) n++;
        if (n > 1 && cup_week(n - 1) > w) n--;
        u32 x = text(140, 95, GREY, b->cup_number == cup_today() && b->cup == CUP_OVER ? "over, next: week" : "next: week");
        number(x + 3, 95, GREY, cup_week(n));
    }
    c = marked(105, DO_BOSS);
    text(18, 105, c, "Shadow Encounter");
    if (b->pending) text_right(230, 105, RED, data->boss[b->pending - 1].name);
    else { u32 x = number(140, 105, GREY, wins_needed() - b->wins); text(x + 3, 105, GREY, wins_needed() - b->wins == 1 ? "win to go" : "wins to go"); }
    c = marked(115, DO_AGAIN);
    text(18, 115, c, "Beaten bosses");
    u32 n = 0; for (u32 i = 0; i < data->bosses; i++) n += b->beaten >> i & 1;
    { u32 x = number(140, 115, GREY, n); x = text(x, 115, GREY, "/"); number(x, 115, GREY, data->bosses); }
    c = marked(125, DO_RECIPES);
    text(18, 125, c, "Deck Recipes"); { u32 x = number(140, 125, GREY, recipes_saved()); text(x + 3, 125, GREY, "saved"); }
    c = marked(135, DO_CITY);
    text(18, 135, c, "Battle City"); text(140, 135, GREY, city->rank[rank()].name);
    help(room->items ? "A Choose     B Map" : "B Map");
}

static const char *who(u32 place) { u32 k = b_->who[place]; return k ? data->duelist[k] : "YOU"; }
static void draw_table(u32 group, u32 x) {
    u8 t[4];
    table(group, t);
    text(x + 4, 18, YELLOW, group ? "GROUP B" : "GROUP A");
    text_right(x + 110, 18, GREY, "Pts");
    for (u32 i = 0; i < 4; i++) {
        u32 place = 4 * group + t[i], y = 30 + 10 * i, p = half_points(group, t[i]);
        text(x + 4, y, !place ? YELLOW : i < 2 ? WHITE : GREY, who(place));
        number(x + 100, y, WHITE, p);
    }
}
static void draw_cup(void) {
    Block *b = b_;
    title("GRAND CHAMPIONSHIP");
    text_right(234, 2, WHITE, b->cup == CUP_OPEN ? "Entry" : b->cup == CUP_GROUPS ? "Group matches" : b->cup == CUP_SEMI ? "Semi-finals" : b->cup == CUP_FINAL ? "Final" : "Result");
    if (b->cup <= CUP_GROUPS) {
        frame(4, 15, 115, 58); frame(121, 15, 115, 58);
        draw_table(0, 4); draw_table(1, 121);
        frame(4, 76, 232, 70);
        u32 r = b->cup == CUP_OPEN ? 0 : b->cup_round;
        if (r) {
            text(10, 80, GREY, "Results of round"); number(98, 80, GREY, r);
            for (u32 g = 0; g < 2; g++) for (u32 m = 0; m < 2; m++) {
                u32 y = 91 + 10 * (2 * g + m), x = b->result[g][r - 1][m], one = 4 * g + PAIR[r - 1][m][0], two = 4 * g + PAIR[r - 1][m][1];
                text(10, y, x == FIRST ? GREEN : x == EVEN ? WHITE : GREY, who(one));
                text(112, y, GREY, x == EVEN ? "=" : ":");
                text(124, y, x == SECOND ? GREEN : x == EVEN ? WHITE : GREY, who(two));
            }
        } else {
            text(10, 80, WHITE, "Eight duelists, two groups. Everybody");
            text(10, 90, WHITE, "meets everybody in their group, the first");
            text(10, 100, WHITE, "two go on. One duel a match, the final is");
            text(10, 110, WHITE, "best of three. Level on points: their own");
            text(10, 120, WHITE, "match decides, then the lot.");
        }
        u32 x = text(10, 134, YELLOW, "Your next opponent: ");
        text(x, 134, YELLOW, who(cup_opponent()));
    } else {
        frame(4, 15, 232, 131);
        if (b->cup == CUP_SEMI) {
            text(14, 24, GREY, "Semi-final 1"); text(24, 38, YELLOW, "YOU"); text(110, 38, GREY, ":"); text(124, 38, WHITE, who(b->semi[0]));
            text(14, 62, GREY, "Semi-final 2"); text(24, 76, WHITE, who(b->finalist[0])); text(110, 76, GREY, ":"); text(124, 76, WHITE, who(b->finalist[1]));
            text(14, 110, WHITE, "One duel. A draw is played again.");
        } else if (b->cup == CUP_FINAL) {
            text(14, 24, GREY, "The final: first to win two duels");
            text(24, 50, YELLOW, "YOU"); number(94, 50, YELLOW, b->final[0]); text(110, 50, GREY, ":"); number(124, 50, WHITE, b->final[1]); text(140, 50, WHITE, who(b->finalist[1]));
            text(14, 80, WHITE, "The champion chooses a pack.");
        } else {
            text(14, 40, GREY, "Champion:"); text(80, 40, YELLOW, who(b->champion));
        }
    }
    help(cup_running() ? (DECK_SIZE < 40 ? "Your deck is not ready.     B Back" : "A Duel     B Back (the state is saved)") : "B Back");
}
static void draw_bosses(void) {
    title("BEATEN BOSSES");
    frame(4, 15, 232, 131);
    for (u32 i = 0; i < data->bosses; i++) {
        u32 y = 20 + 13 * i, open = b_->beaten >> i & 1, here = room->cursor == i;
        if (here) text(10, y, YELLOW, ">");
        text(20, y, here ? YELLOW : open ? WHITE : GREY, open ? data->boss[i].name : "? ? ?");
        if (open) { text(130, y, GREY, data->boss[i].title); }
    }
    if (b_->beaten >> room->cursor & 1) { u32 x = text(10, 136, GREY, "Beaten"); number(x + 4, 136, WHITE, b_->times[room->cursor]); text(80, 136, GREY, data->boss[room->cursor].pack); }
    help(DECK_SIZE < 40 ? "Your deck is not ready.     B Back" : "A Duel again (takes the day)     B Back");
}
static void draw_warning(void) {
    title("ATTENTION");
    frame(20, 40, 200, 72);
    text(32, 48, WHITE, "This ends the day, and today is");
    text(32, 59, WHITE, room->answer ? "the only day for your round of" : "the last day of the");
    text(32, 70, YELLOW, room->answer ? "the cup." : "Grand Championship.");
    text(32, 92, WHITE, "Go on anyway?");
    help("A Go on     B Back to the map");
}

static void draw(void) {
    fill(0, 0, 240, 160, NONE);
    switch (room->page) {
    case P_WEEK: draw_week(); break;
    case P_CUP: draw_cup(); break;
    case P_BOSSES: draw_bosses(); break;
    case P_WARNING: draw_warning(); break;
    case P_QUESTS: draw_quests(); break;
    case P_QUEST: draw_quest(); break;
    case P_THEMED: draw_themed(); break;
    case P_TRIAL: draw_trial(); break;
    case P_MASTERS: draw_masters(); break;
    case P_STAKE: draw_stake(); break;
    case P_RISE: draw_rise(); break;
    case P_RECIPES: case P_RECIPE: case P_CONTENT: case P_LOAD: case P_NAME: case P_SURE: draw_recipes(); break;
    default: if (room->page >= P_EVENTS) draw_eventful(); else if (room->page >= P_CATALOGUE) draw_catalogue(); else if (room->page >= P_RECORDS) draw_progress(); else if (room->page > P_BACK || room->page == P_PLACES) draw_economy(); else draw_city();
    }
}

static void begin_duel(u32 what);
static void duel_page(u32 page) {                                   // keeps what begin_duel has laid down
    u32 deck = DUEL_DECK, info = DUEL_INFO, match = DUEL_MATCH;
    go(page);
    DUEL_DECK = deck; DUEL_INFO = info; DUEL_MATCH = match;
}
static void to_the_duel(void) { duel_page(b_->playing == MASTER && city->master[room->ware].how & MASTER_RISES ? P_RISE : P_DUEL); }
static void economy_leave(void);
static void begin_with(u32 what, u32 words) {                       // a duel, after what the opponent has to say
    begin_duel(what);
    u32 deck = DUEL_DECK, info = DUEL_INFO, match = DUEL_MATCH;
    if (words) { room->after = TO_DUEL; go(P_SAY); room->step = 1; MESSAGE = words; } else go(P_DUEL);
    DUEL_DECK = deck; DUEL_INFO = info; DUEL_MATCH = match;
}
static void leave(void) {
    Block *b = b_;
    if (room->page == P_RISE) { duel_page(P_DUEL); return; }
    if (room->page == P_MASTERS || room->page == P_STAKE) { masters_leave(); return; }
    if (room->page >= P_EVENTS) { eventful_leave(); return; }
    if (room->page >= P_CATALOGUE) { go(P_CITY); room->cursor = M_CATALOGUE; return; }
    if (room->page >= P_RECIPES) { go(P_WEEK); return; }
    if (room->page == P_QUEST) { quest_leave(); return; }
    if (room->page == P_TRIAL) { trial_leave(); return; }
    if (room->page == P_THEMED) {
        if (room->leave != DO_THEMED) { go(P_CITY); room->cursor = M_THEMED; return; }
        room->ware = room->cursor; begin_with(THEMED, SPEECH + 6 * city->duel[room->ware].say); return;
    }
    if (room->page >= P_RECORDS) { progress_leave(); return; }
    if (room->page > P_QUESTS) { economy_leave(); return; }
    switch (room->leave) {
    case DO_BACK: if (room->page > P_CITY) { u32 c = room->page - P_CITY - 1; go(P_CITY); room->cursor = c; } else if (room->page == P_BOSSES || room->page == P_CITY || room->page == P_CUP) go(P_WEEK); else new_mode(MAP_NEW_DAY); break;
    case DO_CUP: go(P_CUP); break;
    case DO_AGAIN: go(P_BOSSES); break;
    case DO_CITY: go(P_CITY); break;
    case DO_RECIPES: go(P_RECIPES); break;
    case DO_PAGE: go(room->cursor == M_MASTERS ? P_MASTERS : room->cursor == M_PROFILE ? P_PROFILE : room->cursor == M_THEMED ? P_THEMED : room->cursor == M_CATALOGUE ? P_CATALOGUE : room->cursor == M_EVENTS ? P_EVENTS : room->cursor == M_TASKS ? P_TASKS : room->cursor == M_TRIALS ? P_TRIALS : P_CITY + 1 + room->cursor); break;
    case DO_TRIAL: go(P_TRIAL); break;                              // he may be challenged again
    case DO_RECALL: say(city->quest[room->cursor].ever, TO_MAP); break;
    case DO_CHALLENGE: b->challenge = room->cursor; begin_with(CHALLENGE, greeting_of(city->challenge[b->challenge].duelist, 1)); break;
    case DO_LADDER: b->rematch = 2; room->boss = city->order[b->ladder]; begin_with(BOSS, SPEECH + 6 * (S_BOSS + LINES * room->boss + AGAIN)); break;
    case DO_BOSS: b->rematch = 0; room->boss = b->pending - 1; go(P_DUEL); begin_duel(BOSS); break;
    case DO_DUEL:
        if (room->page == P_WARNING) {                              // on with what was chosen
            u32 kind = map_kind();                                  // the map's memory is still as it was
            b->warned = TODAY + 1; store();
            if (rival_meets(kind) || vagabond_meets(kind)) break;
            u32 keep = days_events(TODAY);
            new_mode(MAP_NEW_DAY);
            G(0x486C, u32) = keep; EVENT = 0x19; EVENT_STEP = 0;
            break;
        }
        if (room->page == P_BOSSES) { b->rematch = 1; room->boss = room->cursor; begin_with(BOSS, SPEECH + 6 * (S_BOSS + LINES * room->boss + AGAIN)); break; }
        if (b->cup == CUP_OPEN) { b->cup = CUP_GROUPS; b->cup_round = 0; }
        { u32 greeting = b->cup == CUP_FINAL && (b->final[0] | b->final[1]) ? 0 : greeting_of(b->who[cup_opponent()], 1);
          begin_with(CUP, greeting); }
        break;
    }
}
static void keys(void) {
    Block *b = b_;
    u32 k = KEYS_NEW, old = room->cursor;
    if (!k) return;
    if (room->page >= P_CATALOGUE && room->page < P_EVENTS) { catalogue_keys(k); return; }
    if (room->page >= P_RECIPES && room->page < P_EVENTS) { recipe_keys(k); return; }
    if (k & B || (room->page == P_WEEK && k & SELECT)) { sound(2); room->leave = DO_BACK; return; }
    u32 last = room->page == P_WEEK ? room->items : room->page == P_BOSSES ? data->bosses : rows();
    if (last) {
        if (k & UP) room->cursor = old ? old - 1 : last - 1;
        if (k & DOWN) room->cursor = old + 1 < last ? old + 1 : 0;
        if (room->cursor != old) { sound(0); room->dirty = 1; return; }
    }
    if (room->page == P_QUEST && k & L && here(stage_of(room->ware)->place)) { sound(1); room->leave = DO_SHOP; return; }
    if (room->page == P_TRIAL && k & L && !attempt_runs() && here(city->pharaoh->place)) { sound(1); room->leave = DO_SHOP; return; }
    if (!(k & A)) return;
    u32 want = DO_DUEL;
    if (room->page >= P_CITY) {
        if (room->page == P_GOALS || room->page == P_PLACES || room->page == P_RECORDS) return;
        want = city_choice();
        if (!want) { sound(3); return; }
        sound(1);
        if (want == 99) room->dirty = 1; else room->leave = want;
        return;
    }
    if (room->page == P_WEEK) { if (!room->items) return; want = room->item[room->cursor]; }
    if (room->page == P_CUP && !cup_running()) return;
    if (room->page == P_BOSSES && !(b->beaten >> room->cursor & 1)) { sound(3); return; }
    if ((want == DO_DUEL && room->page != P_WARNING) || want == DO_BOSS) if (DECK_SIZE < 40) { sound(3); return; }
    sound(1);
    room->leave = want;
}
static void screen(void) {
    switch (room->step) {
    case 0:
        begin_screen();
        room->items = 0;
        if (room->page == P_WEEK) {
            if (cup_running() || (b_->cup == CUP_OVER && b_->cup_number == cup_today())) add(DO_CUP);
            if (b_->pending) add(DO_BOSS);
            if (b_->beaten) add(DO_AGAIN);
            add(DO_RECIPES);
            add(DO_CITY);
        }
        if (room->page >= P_CITY) room->different = different();
        if (room->page >= P_CATALOGUE && room->page < P_EVENTS) catalogue_begin();
        draw();
        REG(0) = room->page == P_RISE && !in_shadow() ? 0x0300 : room->page == P_MAT || room->page == P_BACK ? 0x0300 : 0x0100;
        room->light = 16; room->step = 1;
        break;
    case 1:
        REG(0x54) = room->light;
        if (room->light) room->light -= 2; else room->step = 2;
        break;
    case 2:
        if (room->page == P_RISE) rise(); else keys();
        if (room->dirty) draw(), room->dirty = 0;
        if (room->leave) room->step = 3;
        break;
    case 3:
        REG(0x54) = room->light;
        if (room->light < 16) room->light += 2;
        else { REG(0) = 0x80; REG(0x50) = 0; REG(0x54) = 0; leave(); }
        break;
    }
}

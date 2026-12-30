// Card Masters: ../masters.toml, laid down by make_wwe.py. Part of economy.c. Won duels in which the player brought a certain card into play are counted (progress.c);
// with enough of them somebody calls the player out, once, and waits from then on in Battle City. The victory, its cards and the bit in More are one store().

static u32 master_called(u32 i) { return mo->masters_told >> i & 1; }
static u32 master_won(u32 i) { return mo->masters >> i & 1; }
static u32 master_missing(u32 i) { u32 n = 0; for (const u16 *c = city->master[i].duel.reward; *c; c++) n += copies(*c) < 3; return n; }
static const ThemedDuel *master_duel(u32 i) { const Master *m = &city->master[i]; return m->before && !(mo->finals >> i & 1) ? m->before : &m->duel; }
static u32 is_masters(u32 i, u32 n) {                               // each picture has a number of its own; and those that count as well
    const u16 *c = city->master[i].card;
    for (u32 k = 0; k < 2; k++, c++) for (; *c; c++) if (*c == n) return 1;
    return 0;
}
static u32 master_in_deck(u32 i) {                                  // Main or Fusion Deck, where that is all it takes
    const u16 *c = city->master[i].card;
    if (city->master[i].how & MASTER_DECK) for (u32 k = 0; k < 2; k++, c++) for (; *c; c++) if (TRUNK(*c) >> 10 & 3 || TRUNK(*c) >> 14 & 3) return 1;
    return 0;
}
static const void *dark_field(void) { return city->own_field[0]; }
static const void *night_city(void) { return city->own_field[1]; }
static u32 in_shadow(void) { return city->master[room->ware].how & MASTER_SHADOW; }          // the duel is a Shadow Game: a dark field, and the Ring glows before it
static u32 at_stake(u32 i) { u32 n = 0; for (const u16 *c = city->master[i].card; *c; c++) n += copies(*c); return n; }
static u32 master_done(u32 i) { return master_won(i) && city->master[i].how & MASTER_ONCE; }
static void master_takes(u32 i) {                                   // every copy, wherever it is; and he has to be called again
    static void (*const out[])(u32) = {(void *)0x0808B0E5, (void *)0x0808B171, (void *)0x0808B1FD}, (*const less)(u32) = (void *)0x0808B095;        // recipes.c: the game's own ways, they keep its lists
    for (const u16 *c = city->master[i].card; *c; c++) {
        for (u32 p = 0; p < 3; p++) for (u32 k = TRUNK(*c) >> (10 + 2 * p) & 3; k; k--) out[p](*c);
        for (u32 k = TRUNK(*c) & 1023; k; k--) less(*c);
    }
    mo->masters_told &= ~(1 << i);
    pg->card_wins[i] = 0; progress_store();                         // first: switched off between the two stores, the duel is merely still to be fought
}
static u32 master_fits(u32 i) {                                     // the Main Deck
    const u16 *c = city->master[i].card;
    for (u32 k = 0; k < (city->master[i].how & MASTER_ANY ? 2 : 1); k++, c++) for (; *c; c++) if (TRUNK(*c) >> 10 & 3) return 1;
    return 0;
}

static u32 master_news(void) {
    for (u32 i = 0; i < city->masters; i++) if (!master_called(i) && pg->card_wins[i] >= city->master[i].need) {
        mo->masters_told |= 1 << i; store();
        room->ware = i; say(city->master[i].opens, TO_MASTER);
        return 1;
    }
    return 0;
}
static void master_over(u32 how) {                                  // 1 won, 2 lost, 3 draw
    Block *b = b_;
    u32 i = room->ware;
    const ThemedDuel *d = master_duel(i);
    if (city->master[i].before) {                                   // a competition: on to the final, or all over again. A draw is played again
        u32 semi = d == city->master[i].before;
        if (semi && how == 1) { mo->finals |= 1 << i; end_day(); store(); song(0x18); say(d->won, TO_MASTER); return; }
        if (how != 3) mo->finals &= ~(1 << i);
    }
    if (how == 1) {
        u32 first = !master_won(i), n = 0;
        earn(first ? city->challenge_first : city->challenge_again); pay_dp(first ? DP_CHALLENGE_FIRST : DP_CHALLENGE_AGAIN);
        if (first || master_missing(i)) {
            memset(b->card, 0, sizeof b->card); memset(mo->more, 0, sizeof mo->more);
            for (const u16 *c = d->reward; *c; c++) if (first || copies(*c) < 3) { if (n < PACK) b->card[n++] = *c; else mo->more[n++ - PACK] = *c; }
            b->reward = OWED; b->reward_from = n > PACK ? MANY : SINGLE;
        }
        mo->masters |= 1 << i;
    }
    if (how == 2 && city->master[i].how & MASTER_TAKES) master_takes(i);
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? d->won : d->lost, b->reward == OWED ? TO_PACK : TO_MAP);
}
static void draw_masters(void) {
    title("CARD MASTERS"); balance();
    frame(4, 15, 232, 52); frame(4, 70, 232, 76);
    u32 here = room->cursor, x;
    for (u32 i = 0, top = here < 4 ? 0 : here - 3; i < 4 && top + i < city->masters; i++) {
        u32 k = top + i, y = 19 + 11 * i, open = master_called(k);
        if (k == here) text(8, y, YELLOW, ">");
        text(18, y, k == here ? YELLOW : open ? WHITE : GREY, open ? city->master[k].duel.name : "? ? ?");
        if (mo->finals >> k & 1) text_right(230, y, YELLOW, "final"); else if (master_won(k)) text_right(230, y, GREEN, "won"); else if (open) text_right(230, y, YELLOW, "waits");
        else if (pg->card_wins[k]) part(210, y, GREY, pg->card_wins[k], city->master[k].need);
    }
    const Master *m = &city->master[here];
    if (!master_called(here)) {
        if (pg->card_wins[here]) { x = text(10, 76, GREY, "Victories with"); text(x + 4, 76, WHITE, m->name); text(10, 89, GREY, "Somebody has begun to count them."); }
        else { text(10, 76, GREY, "Win again and again with a famous card."); text(10, 89, GREY, "Somebody may notice."); }
        help("B Back"); return;
    }
    const ThemedDuel *d = master_duel(here);
    x = text(10, 76, GREY, !m->before ? "Opponent:" : d == &m->duel ? "Final:" : "Semi-final:"); text(x + 4, 76, WHITE, data->duelist[d->duelist]);
    text(10, 88, WHITE, d->text);
    x = text(10, 103, GREY, "In your deck:"); text(x + 4, 103, master_fits(here) ? GREEN : RED, m->name);
    if (!master_won(here)) { x = text(10, 118, GREY, "Victory:"); text(x + 4, 118, YELLOW, m->duel.prize); if (DECK_SIZE >= 40 && master_fits(here) && !(m->how & MASTER_TAKES)) text(56, 131, YELLOW, "and a duel mat and card back"); }
    else if (master_done(here)) text(10, 118, GREEN, "He will not challenge you again.");
    else if (master_missing(here)) text(10, 118, GREY, "Again: one more of each card, up to three.");
    else text(10, 118, GREEN, "You own three copies of everything.");
    if (master_done(here)) { help("B Back"); return; }
    if (DECK_SIZE < 40) text(10, 133, RED, "Your deck is not ready.");
    else if (!master_fits(here)) text(10, 133, RED, m->how & MASTER_ANY ? "Your deck has none of them." : "Your deck lacks this card.");
    else if (m->how & MASTER_TAKES) { x = text(10, 133, RED, "If you lose, he takes the card:"); text(x + 4, 133, RED, "all copies!"); }
    help("A Duel (takes the day)     B Back");
}
static void draw_stake(void) {
    const Master *m = &city->master[room->ware];
    title("ATTENTION");
    frame(12, 32, 216, 90);
    text(22, 39, WHITE, "If you lose, your opponent takes your");
    text(22, 51, YELLOW, m->name);
    text(22, 63, WHITE, "Every copy, in your deck and trunk.");
    u32 x = text(22, 81, WHITE, "You would lose:"); number(x + 4, 81, RED, at_stake(room->ware)); text(x + 20, 81, RED, "for good");
    text(22, 103, WHITE, "Do you accept the duel?");
    help("A Accept the duel     B Not now");
}
// The card of the duel in a flare of its light, for a moment, after what the opponent has said: any key goes on.
#define RISE_X 84
#define RISE_Y 28
#define RISE_FRAMES 110
static void art(u32 on);
// The Millennium Ring: a circle, the triangle with its eye, five pointers below.
static void thick(s32 x, s32 y, s32 to_x, s32 to_y, u32 c) {
    for (s32 i = 0; i <= 64; i++) { s32 px = x + ((to_x - x) * i >> 6), py = y + ((to_y - y) * i >> 6); for (u32 k = 0; k < 4; k++) pixel(px + (k & 1), py + (k >> 1), c); }
}
static void draw_ring(void) {
    volatile u16 *colour = (volatile u16 *)0x05000000;
    static const s8 tip[5][4] = {{-40, 22, -54, 42}, {-24, 38, -31, 63}, {0, 45, 0, 72}, {24, 38, 31, 63}, {40, 22, 54, 42}};
    for (s32 y = -50; y <= 50; y++) for (s32 x = -50; x <= 50; x++) {
        s32 d = x * x + y * y;
        if (d <= 45 * 45 && d >= 38 * 38) pixel(120 + x, 66 + y, d >= 44 * 44 || d <= 39 * 39 ? RED : YELLOW);
        else if (d <= 49 * 49 && d > 47 * 47 && (x + y) & 1) pixel(120 + x, 66 + y, RED);              // its glow
    }
    thick(120, 36, 94, 82, YELLOW); thick(120, 36, 146, 82, YELLOW); thick(94, 82, 146, 82, YELLOW);
    for (s32 x = -14; x <= 14; x++) { s32 h = (196 - x * x) * 7 / 196; for (s32 y = -h; y <= h; y++) pixel(120 + x, 68 + y, x * x + y * y <= 9 ? DARK : x * x + y * y <= 25 ? RED : YELLOW); }
    for (u32 k = 0; k < 5; k++) {                                   // each narrows towards its tip
        s32 dx = tip[k][2] - tip[k][0], dy = tip[k][3] - tip[k][1];
        for (s32 i = 0; i <= 32; i++) { s32 w = (32 - i) >> 3, px = 120 + tip[k][0] + (dx * i >> 5), py = 66 + tip[k][1] + (dy * i >> 5); for (s32 q = -w; q <= w; q++) pixel(px + q, py, q == -w || q == w ? RED : YELLOW); }
    }
    text(120 - 41, 144, WHITE, "The Millennium Ring glows...");
    colour[NONE] = 0x1402; colour[DARK] = 0x0C01;
    colour[YELLOW] = 0x12BD; colour[RED] = 0x0D54;
}
static void draw_rise(void) {
    volatile u16 *colour = (volatile u16 *)0x05000000;
    if (in_shadow()) { draw_ring(); return; }
    for (u32 k = 0; k < 48; k++) {                                  // 48 rays from the middle of the picture to the edge of the screen
        s32 at = 20 * k, x = at < 240 ? at : at < 400 ? 239 : at < 640 ? 639 - at : 0, y = at < 240 ? 0 : at < 400 ? at - 240 : at < 640 ? 159 : at < 800 ? 799 - at : -1;
        if (y < 0) break;
        for (s32 i = 20; i < 120; i++) {
            s32 px = 120 + ((x - 120) * i * 546 >> 16), py = 68 + ((y - 68) * i * 546 >> 16);
            if (px >= RISE_X - 3 && px < RISE_X + 75 && py >= RISE_Y - 3 && py < RISE_Y + 83) continue;
            for (s32 w = 0; w <= i >> 5; w++) pixel(px + w, py, k & 1 ? YELLOW : RED);
        }
    }
    for (u32 i = 0; i < 78; i++) pixel(RISE_X - 3 + i, RISE_Y - 3, WHITE), pixel(RISE_X - 3 + i, RISE_Y + 82, WHITE);
    for (u32 i = 0; i < 86; i++) pixel(RISE_X - 3, RISE_Y - 3 + i, WHITE), pixel(RISE_X + 74, RISE_Y - 3 + i, WHITE);
    fill(0, 128, 240, 16, DARK);
    const char *t = economy->card[city->master[room->ware].card[0]];
    u32 w = 0;
    for (const char *c = t; *c;) w += letter(0, 0, 0, (u8)*c++);
    text(120 - (w >> 1), 132, WHITE, t);
    sh->card = city->master[room->ware].card[0]; sh->art = 0;
    art(1);
    REG(0x14) = (8 - RISE_X) & 511; REG(0x16) = (16 - RISE_Y) & 511;
    colour[NONE] = 0x1402; colour[DARK] = 0x0C01;                   // purple, nearly black
    colour[YELLOW] = 0x12BD; colour[RED] = 0x0D54;                  // two tones of gold
}
static void rise(void) {
    volatile u16 *colour = (volatile u16 *)0x05000000;
    u32 t = ++room->cursor, up = t & 16 ? 15 - (t & 15) : t & 15;   // the light swells and fades
    colour[YELLOW] = (0x15 + (up >> 1)) | (0x11 + (up >> 1)) << 5 | (2 + (up >> 1)) << 10;
    colour[RED] = (0x1C - (up >> 1)) | (0x13 - (up >> 1)) << 5 | 3 << 10;
    if (t == 1) sound(1);
    if (t >= RISE_FRAMES || (t > 8 && KEYS_NEW)) room->leave = DO_DUEL;
}
static u32 master_ready(u32 i) { return master_called(i) && !master_done(i) && master_fits(i) && DECK_SIZE >= 40 && b_->reward == NOTHING; }
static void masters_leave(void) {
    if (room->page == P_STAKE) { u32 i = room->ware; if (room->leave != DO_DUEL) { go(P_MASTERS); room->cursor = i; return; } }
    else if (room->leave != DO_DUEL) { go(P_CITY); room->cursor = M_MASTERS; return; }
    else { room->ware = room->cursor; if (city->master[room->ware].how & MASTER_TAKES) { go(P_STAKE); return; } }
    begin_with(MASTER, SPEECH + 6 * master_duel(room->ware)->say);
}

// The themed duelists: ../themed.toml, laid down by make_wwe.py. Part of economy.c. Each opens with a number of campaign wins and can be played again at any time.
// The save keeps one bit for each that was beaten; how many of its cards are still to come follows from what the player owns, so nothing is counted twice.

static u32 themed_open(u32 i) { return b_->victories >= city->duel[i].wins; }
static u32 themed_won(u32 i) { return b_->themed >> i & 1; }
static u32 copies(u32 n) { u32 t = TRUNK(n); return (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3); }
static u32 themed_missing(u32 i) { u32 n = 0; for (const u16 *c = city->duel[i].reward; *c; c++) n += copies(*c) < 3; return n; }

// "Somebody wants to duel you": once for all that have opened since the last time.
static u32 themed_news(void) {
    u32 n = 0;
    while (n < city->duels && themed_open(n)) n++;                  // they open in the order of the list
    if (n <= (b_->told >> 3 & 15)) return 0;
    b_->told = (b_->told & 7) | n << 3; store();
    say(city->duel_opens, TO_MAP);
    return 1;
}
static void themed_over(u32 how) {                                  // 1 won, 2 lost, 3 draw. Victory, reward and the end of the day in one store()
    Block *b = b_;
    const ThemedDuel *d = &city->duel[room->ware];
    if (how == 1) {
        u32 first = !themed_won(room->ware), n = 0;
        earn(first ? city->challenge_first : city->challenge_again); pay_dp(first ? DP_CHALLENGE_FIRST : DP_CHALLENGE_AGAIN);
        if (first || themed_missing(room->ware)) {
            memset(b->card, 0, sizeof b->card);
            for (const u16 *c = d->reward; *c; c++) if (first || copies(*c) < 3) b->card[n++] = *c;
            b->reward = OWED; b->reward_from = SINGLE;
        }
        b->themed |= 1 << room->ware;
    }
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? d->won : d->lost, b->reward == OWED ? TO_PACK : TO_MAP);
}
static void draw_themed(void) {
    title("THEMED DUELISTS"); balance();
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    for (u32 i = 0; i < city->duels; i++) {
        const ThemedDuel *d = &city->duel[i];
        u32 y = 19 + 11 * i, open = themed_open(i), here = i == room->cursor;
        if (here) text(8, y, YELLOW, ">");
        text(18, y, here ? YELLOW : open ? WHITE : GREY, open ? d->name : "? ? ?");
        if (open) { text(122, y, GREY, data->duelist[d->duelist]); if (themed_won(i)) text_right(230, y, GREEN, "won"); }
        else { u32 x = part(170, y, GREY, b_->victories, d->wins); text(x + 4, y, GREY, "wins"); }
    }
    const ThemedDuel *d = &city->duel[room->cursor];
    if (!themed_open(room->cursor)) { text(10, 131, GREY, "Win more duels in the campaign."); help("B Back"); return; }
    text(10, 126, WHITE, d->text);
    if (DECK_SIZE < 40) text(10, 136, RED, "Your deck is not ready.");
    else if (!themed_won(room->cursor)) { u32 x = text(10, 136, GREY, "Victory:"); text(x + 4, 136, YELLOW, d->prize); }
    else if (themed_missing(room->cursor)) text(10, 136, GREY, "Again: one more of each card, up to three.");
    else text(10, 136, GREEN, "You own three copies of everything.");
    help("A Duel (takes the day)     B Back");
}

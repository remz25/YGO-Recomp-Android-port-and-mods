// Card Masters: ../masters.toml, laid down by make_wwe.py. Part of economy.c. Won duels in which the player brought a certain card into play are counted (progress.c);
// with enough of them somebody calls the player out, once, and waits from then on in Battle City. The victory, its cards and the bit in More are one store().

static u32 master_called(u32 i) { return mo->masters_told >> i & 1; }
static u32 master_won(u32 i) { return mo->masters >> i & 1; }
static u32 master_missing(u32 i) { u32 n = 0; for (const u16 *c = city->master[i].duel.reward; *c; c++) n += copies(*c) < 3; return n; }
static u32 is_masters(u32 i, u32 n) { for (const u16 *c = city->master[i].card; *c; c++) if (*c == n) return 1; return 0; }        // each picture has a number of its own
static u32 master_fits(u32 i) { for (const u16 *c = city->master[i].card; *c; c++) if (TRUNK(*c) >> 10 & 3) return 1; return 0; }    // the Main Deck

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
    const ThemedDuel *d = &city->master[i].duel;
    if (how == 1) {
        u32 first = !master_won(i), n = 0;
        earn(first ? city->challenge_first : city->challenge_again); pay_dp(first ? DP_CHALLENGE_FIRST : DP_CHALLENGE_AGAIN);
        if (first || master_missing(i)) {
            memset(b->card, 0, sizeof b->card);
            for (const u16 *c = d->reward; *c; c++) if (first || copies(*c) < 3) b->card[n++] = *c;
            b->reward = OWED; b->reward_from = SINGLE;
        }
        mo->masters |= 1 << i;
    }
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
        if (master_won(k)) text_right(230, y, GREEN, "won"); else if (open) text_right(230, y, YELLOW, "waits");
        else if (pg->card_wins[k]) part(210, y, GREY, pg->card_wins[k], city->master[k].need);
    }
    const Master *m = &city->master[here];
    if (!master_called(here)) {
        if (pg->card_wins[here]) { x = text(10, 76, GREY, "Victories with"); text(x + 4, 76, WHITE, m->name); text(10, 89, GREY, "Somebody has begun to count them."); }
        else { text(10, 76, GREY, "Win again and again with a famous card."); text(10, 89, GREY, "Somebody may notice."); }
        help("B Back"); return;
    }
    x = text(10, 76, GREY, "Opponent:"); text(x + 4, 76, WHITE, data->duelist[m->duel.duelist]);
    text(10, 88, WHITE, m->duel.text);
    x = text(10, 103, GREY, "Must be in your deck:"); text(x + 4, 103, master_fits(here) ? GREEN : RED, m->name);
    if (!master_won(here)) { x = text(10, 118, GREY, "Victory:"); text(x + 4, 118, YELLOW, m->duel.prize); }
    else if (master_missing(here)) text(10, 118, GREY, "Again: one more of each card, up to three.");
    else text(10, 118, GREEN, "You own three copies of everything.");
    if (DECK_SIZE < 40) text(10, 133, RED, "Your deck is not ready.");
    else if (!master_fits(here)) text(10, 133, RED, "Your deck lacks this card.");
    help("A Duel (takes the day)     B Back");
}
static u32 master_ready(u32 i) { return master_called(i) && master_fits(i) && DECK_SIZE >= 40 && b_->reward == NOTHING; }
static void masters_leave(void) {
    if (room->leave != DO_DUEL) { go(P_CITY); room->cursor = M_MASTERS; return; }
    room->ware = room->cursor; begin_with(MASTER, SPEECH + 6 * city->master[room->ware].duel.say);
}

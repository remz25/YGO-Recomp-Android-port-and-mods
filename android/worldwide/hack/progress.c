// Lifetime counters, milestones, Duelist Records. Part of economy.c. See ../progress.toml and progress.h.
// Counted is what the player does in a duel against the computer. It stays in memory until that duel's result is known, so nothing of a duel that was switched off counts.

// ---- in the duel ----

static void count(u32 what) { if (cd->mark == COUNTING && cd->live && cd->now[what] < 0xFFFF) cd->now[what]++; }
static void fold(void) {                                            // a duel is over: what it brought goes to its match. Nothing if the player gave up.
    for (u32 i = 0; i < COUNTS; i++) { if (!cd->gave_up) cd->match[i] += cd->now[i]; cd->now[i] = 0; }
    if (cd->gave_up) cd->match[C_GIVEN_UP]++; else cd->match[C_DUELS]++;
    cd->gave_up = 0;
}
static void counting_starts(void) {                                 // the computer's deck is made: a duel begins
    if (cd->mark == COUNTING && cd->live && (DUEL_MATCH & 3) > 1) fold();     // the match goes on
    else { memset((void *)cd, 0, sizeof *cd); cd->mark = COUNTING; }
    cd->live = 1; cd->tributed = 0;
}
// Every command of the duel passes here before it is queued; bit 15: the computer's.
void seen_order(u32 what, u32 a) {
    switch (what & 0xFFFF) {
    case 0x72: {                                                    // a card is activated
        u32 n = a & 0x7FF, type = STAT(n) >> 20 & 31;
        if (n <= LAST_CARD && type > 20) count(type == 22 ? C_SPELLS : C_TRAPS);
        break; }
    case 0x33: case 0x34: count(C_ATTACKS); break;                  // an attack at a monster, or directly
    case 0x40: cd->gave_up = 1; break;                              // "Surrender" in the menu of the duel, nothing else
    }
}
static void counted_arrival(u32 p, u32 how) {                       // from arrived(): 5 Normal Summon, 6 Flip Summon, 7 Special Summon, 8 Set
    if (p || how == 8) return;
    count(C_SUMMONS);
    if (how == 5 && cd->tributed) count(C_TRIBUTES);
    if (how == 6) count(C_FLIPS);
    if (how == 7) count(C_SPECIALS);
    cd->tributed = 0;
}
void summon_from_hand(u32 p, u32 at, u32 z, u32 tributes, u32 up) { if (!p) cd->tributed = tributes != 0; normal_summon(p, at, z, tributes, up); }
void fusion_summon(u32 p, const u32 *c, u32 a, u32 b) { if (!p) count(C_FUSIONS); special_summon(p, c, a, b); }          // Polymerization, Fusion Gate

// ---- in the save ----

static u32 progress_good(const Progress *p) { return p->mark == PROGRESS_MARK && p->sum == sum_bytes(p, sizeof *p - 4); }
static void progress_read(u32 at, Progress *p) { volatile u8 *f = (volatile u8 *)at, *t = (volatile u8 *)p; for (u32 i = 0; i < sizeof *p; i++) t[i] = f[i]; }
static void progress_store(void) {
    pg->mark = PROGRESS_MARK; pg->version = 1; pg->counter++;
    pg->sum = sum_bytes(pg, sizeof *pg - 4);
    volatile u8 *t = (volatile u8 *)PROGRESS_AT(pg->counter & 1);
    for (u32 i = 0; i < sizeof *pg; i++) t[i] = ((u8 *)pg)[i];
}
static void progress_load(void) {
    u32 other[4];
    for (u32 i = 0; i < 16; i++) ((u8 *)other)[i] = ((volatile u8 *)PROGRESS_AT(1))[i];
    progress_read(PROGRESS_AT(0), pg);
    u32 first = progress_good(pg), counter = pg->counter;
    if (!first || (other[0] == PROGRESS_MARK && other[1] > counter)) {
        progress_read(PROGRESS_AT(1), pg);
        if (!progress_good(pg)) {
            if (first) progress_read(PROGRESS_AT(0), pg);
            else { memset(pg, 0, sizeof *pg); pg->earned = b_->taken; }        // none yet: an older save, or a new game
        }
    }
}
// Two blocks, two stores: this one says what was ever earned, the other one what of it was handed over. Whenever they differ, the difference is still to be paid.
static void hand_over(void) {
    if (pg->earned <= b_->taken) return;
    gain_dp(pg->earned - b_->taken); b_->taken = pg->earned; store();
}
static void add_counts(const volatile u16 *n) {
    const struct Progression *t = city->progress;
    for (u32 i = 0; i < COUNTS; i++) pg->total[i] = pg->total[i] + n[i] > 999999 ? 999999 : pg->total[i] + n[i];
    pg->earned += n[C_DUELS] * t->duel;
    for (u32 i = 0; i < t->ladders; i++) {
        const Ladder *l = &t->ladder[i];
        while (pg->paid[i] < l->steps && pg->total[l->count] >= l->step[pg->paid[i]][0]) { u32 dp = l->step[pg->paid[i]++][1]; pg->earned += dp; pg->milestones += dp; }
    }
}
static void settle_counts(void) {                                   // as settle_owed() does with DP
    u32 any = 0;
    for (u32 i = 0; i < COUNTS; i++) any |= pg->promised[i];
    if (any) {
        if (pg->promised_day <= SAVED_DAY) add_counts(pg->promised);
        else if (pg->promised_day <= TODAY) return;
        memset(pg->promised, 0, sizeof pg->promised); progress_store();
    }
    hand_over();
}
// A duel or a match has its result. ours: one of our own duels, whose result is saved already; else the game saves it only later.
static void counting_ends(u32 won, u32 ours, u32 duelist) {
    if (cd->mark != COUNTING || !cd->live) return;
    fold();
    cd->live = 0;
    if (won) cd->match[C_WINS]++;
    settle_counts();
    if (cd->match[C_DUELS]) pg->met |= 1u << (duelist & 31);
    if (ours) add_counts(cd->match);
    else { pg->promised_day = TODAY; for (u32 i = 0; i < COUNTS; i++) pg->promised[i] += cd->match[i]; }
    progress_store();
    hand_over();
}

// ---- the pages ----

static u32 untold(void) { for (u32 i = 0; i < city->progress->ladders; i++) if (pg->told[i] < pg->paid[i]) return 1; return 0; }
static void draw_records(void) {
    const struct Progression *t = city->progress;
    title("DUELIST RECORDS"); balance();
    frame(4, 15, 232, 131);
    for (u32 i = 0; i < t->ladders; i++) {
        const Ladder *l = &t->ladder[i];
        u32 y = 18 + 16 * i, n = pg->total[l->count], at = pg->paid[i], done = at >= l->steps, need = l->step[done ? l->steps - 1 : at][0], from = at ? l->step[at - 1][0] : 0;
        text(10, y, WHITE, l->name);
        if (done) { number(122, y, GREEN, n); text_right(230, y, GREEN, "complete"); }
        else { part(122, y, GREY, n, need); u32 x = dp_text(188, y, YELLOW, l->step[at][1]); (void)x; }
        fill(10, y + 9, 220, 3, DARK);
        u32 w = done ? 220 : n <= from ? 0 : __aeabi_uidiv(220 * (n - from), need - from);
        if (w) fill(10, y + 9, w > 220 ? 220 : w, 3, done ? GREEN : BLUE);
    }
    u32 x = text(10, 134, GREY, "From milestones:"); x = dp_text(x + 4, 134, WHITE, pg->milestones); x = text(x + 14, 134, GREY, "Duels won:"); part(x + 4, 134, WHITE, pg->total[C_WINS], pg->total[C_DUELS]);
    help("B Back");
}
#define NEWS_ROWS 9
static void draw_news(void) {                                       // milestones the player has not seen yet; leaving the page says they are seen
    const struct Progression *t = city->progress;
    u32 row = 0;
    title("MILESTONE REACHED"); balance();
    frame(4, 15, 232, 131);
    for (u32 i = 0; i < t->ladders; i++) for (u32 k = pg->told[i]; k < pg->paid[i] && row < NEWS_ROWS; k++, row++) {
        u32 y = 21 + 13 * row, x;
        text(10, y, YELLOW, t->ladder[i].name); number(130, y, WHITE, t->ladder[i].step[k][0]);
        x = text(180, y, GREEN, "+"); dp_text(x, y, GREEN, t->ladder[i].step[k][1]);
    }
    help("A Go on");
}
static void news_seen(void) {
    u32 row = 0;
    for (u32 i = 0; i < city->progress->ladders; i++) while (pg->told[i] < pg->paid[i] && row < NEWS_ROWS) pg->told[i]++, row++;
    progress_store();
}

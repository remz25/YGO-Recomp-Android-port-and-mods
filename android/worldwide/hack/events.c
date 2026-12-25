// Events, weekly tasks and boss trials, and their pages. Part of screen.c. ../events.toml says what there is.

static u32 challenge_won(u32 i) { return (i < 16 ? b_->challenges >> i : mo->challenges >> (i - 16)) & 1; }
static void challenge_done(u32 i) { if (i < 16) b_->challenges |= 1 << i; else mo->challenges |= 1u << (i - 16); }
static u32 challenges_won(void) { return bits(b_->challenges) + bits(mo->challenges); }

// ---- events ----

static u32 event_of(u32 w) {                                        // the event of a week: fixed for good
    u32 n = 0, c = 0, slot = 1 + (w & 3);
    for (u32 i = 0; i < events->weekly; i++) n += events->event[i].weekly == slot;
    for (u32 turn = modulo(w >> 2, n), i = 0; i < events->weekly; i++) if (events->event[i].weekly == slot && c++ == turn) return i;
    return 0;
}
static void event_week(void) { if (mo->week != week()) { mo->week = week(); mo->stage = mo->state = 0; } }             // written with whatever is written next
static u32 event_prize(u32 i, u32 w) {                              // of several, the next one each time it comes back
    const Event *e = &events->event[i]; u32 n = 0, every = 0;
    if (!e->weekly) return e->prize[0];
    for (u32 k = 0; k < events->weekly; k++) every += events->event[k].weekly == e->weekly;
    while (e->prize[n]) n++;
    return e->prize[modulo(__aeabi_uidiv(w >> 2, every), n)];
}
static u32 event_stage(u32 i) { const Event *e = &events->event[i]; return e->weekly ? mo->stage : mo->once_stage[e->once]; }
static u32 event_state(u32 i) {
    const Event *e = &events->event[i];
    if (!e->weekly && mo->once >> e->once & 1) return E_CLAIMED;
    if (b_->victories < e->wins) return E_LOCKED;
    if (e->weekly) {
        if (event_of(week()) != i) return E_UPCOMING;
        if (mo->state) return mo->state == W_WON ? E_CLAIMED : E_LOST;
    }
    return event_stage(i) ? E_RUNNING : E_AVAILABLE;
}
static u32 event_field(void) { return events->event[room->ware].field; }
static const Bout *bout_now(void) { const Event *e = &events->event[room->ware]; u32 s = event_stage(room->ware); return &e->bout[s < e->bouts ? s : 0]; }
static u32 event_news(void) {                                       // once when the weekly ones open, once for each other one
    event_week();
    u32 now = mo->told;
    for (u32 i = 0; i < events->all; i++) if (b_->victories >= events->event[i].wins) { if (i < events->weekly) mo->week_told = 1; else now |= 1u << events->event[i].once; }
    if (now == mo->told && mo->week_told == mo->week_was_told) return 0;
    mo->told = now; mo->week_was_told = mo->week_told; store();
    say(events->begins, TO_MAP);
    return 1;
}
static void event_over(u32 how) {                                   // 1 won, 2 lost, 3 draw. Result, reward and the end of the day in one store()
    const Event *e = &events->event[room->ware]; u32 next = TO_MAP;
    u8 *stage = e->weekly ? &mo->stage : &mo->once_stage[e->once];
    if (how == 1) {
        if (++*stage < e->bouts) next = TO_EVENT;                   // straight on, the same day
        else {
            earn(city->challenge_first); gain_dp(e->dp);
            draw_pack(city->shop[e->pack].cards, event_prize(room->ware, week()), city->shop[e->pack].look, EVENT_);
            if (e->weekly) { mo->state = W_WON; if (mo->cleared < 9999) mo->cleared++; } else mo->once |= 1u << e->once;
            next = TO_PACK;
        }
    } else if (e->knockout && how == 2) mo->state = W_LOST;
    if (next != TO_EVENT) end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    go(P_SAY);
    room->after = next; room->step = 1;
    MESSAGE = line_of(room->opponent, how + 2);
}

static const char *const EVENT_STATE[] = {"locked", "upcoming", "open", "begun", "lost", "claimed"};
static const u8 EVENT_COLOUR[] = {GREY, BLUE, YELLOW, YELLOW, RED, GREEN};
static u32 event_line(u32 row) { return row < 2 ? event_of(week() + row) : events->weekly + row - 2; }
static u32 event_row_state(u32 row) { return row == 1 ? b_->victories < events->event[event_line(1)].wins ? E_LOCKED : E_UPCOMING : event_state(event_line(row)); }
static u32 events_open(void) { u32 n = 0; for (u32 r = 0; r < 2 + events->once; r++) { u32 s = event_row_state(r); n += s == E_AVAILABLE || s == E_RUNNING; } return n; }
static u32 rule_line(u32 y, u32 rule, u32 what) {                   // -> 1: the deck may play
    u32 wrong = against(rule, what);
    if (DECK_SIZE < 40) { text(10, y, RED, "Your deck is not ready."); return 0; }
    if (wrong) { u32 x = number(10, y, RED, wrong); text(x + 3, y, RED, wrong == 1 ? "card of your deck is against the rule." : "cards of your deck are against the rule."); return 0; }
    if (rule) text(10, y, GREEN, "Your deck fits.");
    return 1;
}
static void draw_events(void) {
    title("EVENTS"); balance();
    frame(4, 15, 232, 24); frame(4, 41, 232, 81); frame(4, 125, 232, 21);
    for (u32 r = 0; r < 2 + events->once; r++) {
        const Event *e = &events->event[event_line(r)]; u32 y = r < 2 ? 18 + 10 * r : 24 + 10 * r, s = event_row_state(r), here = r == room->cursor, x = 18;
        if (here) text(8, y, YELLOW, ">");
        if (r < 2) x = text(18, y, GREY, r ? "Next week:" : "This week:") + 4;
        text(x, y, here ? YELLOW : s == E_LOCKED && r > 1 ? GREY : WHITE, s == E_LOCKED && r > 1 ? "? ? ?" : e->name);
        if (s == E_LOCKED) { u32 p = part(180, y, GREY, b_->victories, e->wins); text(p + 3, y, GREY, "wins"); } else text_right(231, y, EVENT_COLOUR[s], EVENT_STATE[s]);
    }
    const Event *e = &events->event[event_line(room->cursor)];
    if (room->cursor > 1 && event_row_state(room->cursor) == E_LOCKED) text(10, 131, GREY, "Win more duels in the campaign.");
    else { text(10, 126, WHITE, e->text); u32 x = text(10, 136, GREY, "Prize:"); text(x + 4, 136, YELLOW, economy->card[event_prize(event_line(room->cursor), week() + (room->cursor == 1))]); }
    help("A Look     B Back");
}
static void draw_event(void) {
    u32 r = room->boss, i = event_line(r), s = event_row_state(r), at = r == 1 ? 0 : event_stage(i), x; const Event *e = &events->event[i];
    title(e->name); balance();
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    text(10, 19, WHITE, e->text);
    text(10, 32, GREY, e->bouts > 1 ? "Duels, one after the other:" : "The duel:");
    for (u32 k = 0; k < e->bouts; k++) {
        const Bout *d = &e->bout[k]; u32 y = 43 + 11 * k, won = s == E_CLAIMED || k < at;
        x = number(14, y, GREY, k + 1); text(x + 4, y, won ? GREY : WHITE, data->duelist[d->duelist]);
        if (d->foe) { x = number(116, y, GREY, d->foe); text(x + 3, y, GREY, "LP"); }
        if (d->you) { x = text(160, y, GREY, "you:"); number(x + 3, y, GREY, d->you); }
        if (won) text_right(230, y, GREEN, "won"); else if (k == at && (s == E_AVAILABLE || s == E_RUNNING)) text_right(230, y, YELLOW, "next");
    }
    text(10, 79, GREY, e->knockout ? "A lost duel ends it for this week." : e->weekly ? "A lost duel can be tried again this week." : "A lost duel can be tried again any day.");
    x = text(10, 92, GREY, "Prize:"); text(x + 4, 92, YELLOW, economy->card[event_prize(i, week() + (r == 1))]);
    x = text(10, 102, GREY, "and four cards of"); x = text(x + 4, 102, WHITE, city->shop[e->pack].name); 
    x = text(10, 112, GREY, "and"); x = dp_text(x + 4, 112, GREEN, e->dp); text(x + 4, 112, GREY, e->weekly ? "once this week" : "once");
    text(10, 128, EVENT_COLOUR[s], s == E_LOCKED ? "Win more duels in the campaign." : s == E_UPCOMING ? "It begins next Sunday." : s == E_CLAIMED ? "Won, and the reward claimed." : s == E_LOST ? "Lost. Another one comes next week." : "Open now.");
    if (s == E_AVAILABLE || s == E_RUNNING) { rule_line(137, e->rule, e->what); help("A Duel (takes the day)     B Back"); } else help("B Back");
}
static u32 event_ready(void) {
    u32 i = event_line(room->boss), s = event_row_state(room->boss); const Event *e = &events->event[i];
    return room->boss != 1 && (s == E_AVAILABLE || s == E_RUNNING) && DECK_SIZE >= 40 && !against(e->rule, e->what) && b_->reward == NOTHING;
}

// ---- boss trials ----

static u32 trial_ready(u32 i) { return b_->beaten >> i & 1 && DECK_SIZE >= 40 && !against(events->trial[i].rule, events->trial[i].what) && b_->reward == NOTHING; }
static void draw_trials(void) {
    u32 here = room->cursor; const Trial *t = &events->trial[here];
    title("BOSS TRIALS"); balance();
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    for (u32 i = 0; i < data->bosses; i++) {
        u32 y = 19 + 11 * i, open = b_->beaten >> i & 1;
        if (i == here) text(8, y, YELLOW, ">");
        text(18, y, i == here ? YELLOW : open ? WHITE : GREY, open ? data->boss[i].name : "? ? ?");
        if (mo->trials >> i & 1) text_right(230, y, GREEN, "won"); else dp_text(190, y, GREY, events->trial[i].dp);
    }
    if (!(b_->beaten >> here & 1)) text(10, 131, GREY, "Beat this boss in a Shadow Encounter first.");
    else { text(10, 126, WHITE, t->text); if (!rule_line(136, t->rule, t->what)) ; else if (!t->rule) text(10, 136, GREY, mo->trials >> here & 1 ? "Won already: it counts as a rematch." : "The DP are paid once."); }
    help("A Duel (takes the day)     B Back");
}

// ---- weekly tasks. They are kept in the block of the lifetime counters, which knows what was counted ----

static const Task *task_of(u32 part_, u32 w) {
    u32 n = 0, c = 0;
    for (u32 i = 0; i < events->tasks; i++) n += events->task[i].part == part_;
    for (u32 turn = modulo(w + part_, n), i = 0; i < events->tasks; i++) if (events->task[i].part == part_ && c++ == turn) return &events->task[i];
    return events->task;
}
static u32 tasks_done(void) { return bits(pg->tasks & 7); }
static u32 tasks_look(void) {                                       // pays what is done of the week the counters stand for. -> 1 if there was something
    u32 any = 0;
    if (!pg->task_week || pg->quiet) return 0;
    for (u32 k = 0; k < 3; k++) {
        const Task *t = task_of(k, pg->task_week);
        if (pg->tasks >> k & 1 || pg->total[t->count] - pg->task_from[k] < t->need) continue;
        pg->tasks |= 1 << k; any = 1; bring(t->dp, 0); if (pg->tasks_ever < 60000) pg->tasks_ever++;
    }
    return any;
}
static u32 tasks_begin(void) {                                      // a new week, after what the old one still brought
    if (pg->task_week == week()) return 0;
    pg->task_week = week(); pg->tasks = 0;
    for (u32 k = 0; k < 3; k++) pg->task_from[k] = pg->total[task_of(k, pg->task_week)->count];
    return 1;
}
static void draw_tasks(void) {
    u32 x, left = 7 - weekday(), all = 0;
    title("WEEKLY TASKS"); balance();
    frame(4, 15, 232, 92); frame(4, 110, 232, 36);
    for (u32 k = 0; k < 3; k++) {
        const Task *t = task_of(k, pg->task_week); u32 y = 21 + 29 * k, n = pg->total[t->count] - pg->task_from[k], done = pg->tasks >> k & 1;
        if (n > t->need || done) n = t->need;
        text(10, y, done ? GREEN : WHITE, t->text); dp_text(192, y, done ? GREEN : YELLOW, t->dp);
        if (done) text(10, y + 10, GREEN, "done"); else part(10, y + 10, GREY, n, t->need);
        bar(y + 20, n, t->need, done ? GREEN : BLUE); all += t->dp;
    }
    x = text(10, 114, GREY, "New ones in"); x = number(x + 4, 114, WHITE, left); text(x + 4, 114, GREY, left == 1 ? "day" : "days");
    x = text(10, 124, GREY, "This week in all:"); dp_text(x + 4, 124, WHITE, all);
    x = text(10, 134, GREY, "Tasks done so far:"); number(x + 4, 134, WHITE, pg->tasks_ever);
    help("Every finished duel counts.     B Back");
}
static void draw_eventful(void) {
    event_week();
    switch (room->page) { case P_EVENTS: draw_events(); break; case P_EVENT: draw_event(); break; case P_TRIALS: draw_trials(); break; default: draw_tasks(); }
}
static void eventful_leave(void) {
    u32 page = room->page, c = room->cursor, r = room->boss;
    if (room->leave == DO_BACK) {
        if (page == P_EVENT) { go(P_EVENTS); room->cursor = r; }
        else { go(P_CITY); room->cursor = page == P_EVENTS ? M_EVENTS : page == P_TRIALS ? M_TRIALS : M_TASKS; }
    } else if (page == P_EVENTS) { go(P_EVENT); room->boss = c; }
    else if (page == P_EVENT) { room->ware = event_line(r); begin_with(EVENT_, greeting_of(bout_now()->duelist, 1)); }
    else { b_->rematch = 3; room->boss = c; begin_with(BOSS, SPEECH + 6 * (S_BOSS + LINES * c + AGAIN)); }
}

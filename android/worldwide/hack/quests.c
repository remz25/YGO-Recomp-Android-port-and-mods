// The Egyptian God quests: ../quests.toml, laid down by make_wwe.py. Part of economy.c, whose map marks and places they share.
// A quest is a row of stages, each at a place of the map: somebody to speak to, or a duel. What the save keeps is how many of them are done. It opens with a number
// of campaign wins, never ends by itself, and waits for no other quest. With the victory in its last duel the God's card is owed, in the very same store().

static u32 quest_open(u32 q) { return b_->victories >= city->quest[q].wins; }
static u32 quest_done(u32 q) { return b_->quest[q] >= city->quest[q].stages; }
static u32 quest_runs(u32 q) { return quest_open(q) && !quest_done(q); }
static const Stage *stage_of(u32 q) { return &city->quest[q].stage[b_->quest[q]]; }
static u32 quest_here(u32 place) { for (u32 q = 0; q < city->quests; q++) if (quest_runs(q) && stage_of(q)->place == place) return q + 1; return 0; }
static u32 quest_shine(u32 q) { static const u8 C[] = {RED, BLUE, YELLOW}; return C[q]; }

// What there is to say about quests when a day begins or the map comes back. -> 1 if something is
static u32 quest_news(void) {
    for (u32 q = 0; q < city->quests; q++)
        if (quest_open(q) && !(b_->told >> q & 1)) { b_->told |= 1 << q; store(); say(city->quest[q].opens, TO_MAP); return 1; }
    return 0;
}
// One stage more; the last one brings the card. The caller stores it.
static void quest_step(u32 q) {
    Block *b = b_;
    if (quest_done(q)) return;
    b->quest[q]++;
    if (!quest_done(q)) return;
    memset(b->card, 0, sizeof b->card);
    b->card[0] = city->quest[q].card; b->reward = OWED; b->reward_from = SINGLE;
}
static void quest_talked(void) { quest_step(room->ware); store(); room->toast = 200; new_mode(MAP_NEW_DAY); }
static void quest_over(u32 how) {                                   // 1 won, 2 lost, 3 draw
    const Stage *s = stage_of(room->ware);
    if (how == 1) quest_step(room->ware);
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? s->won : s->lost, b_->reward == OWED ? TO_PACK : TO_MAP);
}

static const char *const NUMERAL[] = {"Stage 1 of", "Stage 2 of", "Stage 3 of", "Stage 4 of", "Stage 5 of", "Stage 6 of"};
static void quest_card(u32 q, u32 y) {                              // stage, what to do, where
    const Stage *s = stage_of(q);
    u32 x = text(10, y, GREY, NUMERAL[b_->quest[q]]); number(x + 4, y, GREY, city->quest[q].stages);
    text(10, y + 13, WHITE, s->goal[0]); text(10, y + 23, WHITE, s->goal[1]);
    x = text(10, y + 36, GREY, "Where:"); x = text(x + 4, y + 36, YELLOW, economy->place[s->place]); x = text(x, y + 36, GREY, ", "); text(x, y + 36, WHITE, s->who);
}
static void draw_invitation(void) {                                 // the last line of the page
    if (!invited()) { text(10, 70, GREY, "Sealed."); text(10, 83, WHITE, "Opens once all three Gods follow you."); help("B Back"); return; }
    if (legacy()) { text(10, 70, GREEN, "The Pharaoh's Legacy is yours."); text(10, 83, WHITE, "Atem would gladly duel you again."); help("A Challenge him again     B Back"); return; }
    text(10, 70, WHITE, "Four trials in a row, and behind them Atem."); text(10, 83, WHITE, "Prepare your deck: there is no way back.");
    u32 x = text(10, 106, GREY, "Where:"); text(x + 4, 106, YELLOW, economy->place[city->pharaoh->place]);
    text(10, 134, GREY, "Look at that place on the map, press L."); help("B Back");
}
static void draw_quests(void) {
    title("GOD CARD QUESTS"); balance();
    frame(4, 15, 232, 47); frame(4, 65, 232, 81);
    for (u32 q = 0; q < city->quests; q++) {
        const Quest *t = &city->quest[q];
        u32 y = 18 + 11 * q, open = quest_open(q);
        if (q == room->cursor) text(8, y, YELLOW, ">");
        text(18, y, q == room->cursor ? YELLOW : open ? WHITE : GREY, open ? t->name : "? ? ?");
        if (quest_done(q)) text_right(230, y, GREEN, "completed");
        else if (open) part(210, y, quest_shine(q), b_->quest[q], t->stages);
        else { u32 x = part(170, y, GREY, b_->victories, t->wins); text(x + 4, y, GREY, "wins"); }
    }
    u32 q = room->cursor, y = 18 + 11 * city->quests, mine = q == city->quests;
    if (mine) text(8, y, YELLOW, ">");
    text(18, y, mine ? YELLOW : invited() ? WHITE : GREY, invited() ? "The Pharaoh's Challenge" : "? ? ?");
    if (legacy()) text_right(230, y, GREEN, "completed"); else if (invited()) text_right(230, y, WHITE, "waits"); else { u32 x = part(170, y, GREY, gods_won(), city->quests); text(x + 4, y, GREY, "Gods"); }
    if (mine) { draw_invitation(); return; }
    const Quest *t = &city->quest[q];
    if (!quest_open(q)) { text(10, 70, GREY, "Sealed."); u32 x = text(10, 83, WHITE, "Opens after"); x = number(x + 4, 83, WHITE, t->wins); text(x + 4, 83, WHITE, "victories in the campaign."); help("B Back"); return; }
    if (quest_done(q)) { text(10, 70, GREEN, "Quest completed."); u32 x = text(10, 83, WHITE, "Reward:"); text(x + 4, 83, YELLOW, economy->card[t->card]); help("A Remember     B Back"); return; }
    quest_card(q, 70);
    text(10, 134, GREY, "Look at that place on the map, press L.");
    help("B Back");
}
static void draw_quest(void) {                                      // standing before whoever waits there
    u32 q = room->ware, other = here(stage_of(q)->place);
    title(city->quest[q].name);
    frame(4, 15, 232, 60); frame(4, 78, 232, 68);
    quest_card(q, 21);
    text(10, 84, YELLOW, stage_of(q)->who);
    if (!stage_of(q)->cards) text(10, 97, WHITE, "wants to speak to you.");
    else { text(10, 97, WHITE, "is ready to duel."); text(10, 110, GREY, "The duel takes the day, nothing more."); }
    if (stage_of(q)->cards && DECK_SIZE < 40) text(10, 130, RED, "Your deck is not ready.");
    else if (other) { u32 x = text(10, 130, GREY, "Also here (L):"); text(x + 4, 130, WHITE, economy->merchant[other - 1].name); }
    help(stage_of(q)->cards ? "A Duel     B Map" : "A Speak     B Map");
}
static void quest_leave(void) {
    const Stage *s = stage_of(room->ware);
    if (room->leave == DO_SHOP) { room->merchant = here(s->place) - 1; visit(0); return; }
    if (room->leave != DO_QUEST) { new_mode(MAP_NEW_DAY); return; }
    if (s->cards) begin_with(QUEST, SPEECH + 6 * s->say);
    else say(s->say, TO_TALKED);
}

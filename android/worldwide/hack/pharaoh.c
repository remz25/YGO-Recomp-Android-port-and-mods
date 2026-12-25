// The Pharaoh's Challenge: ../pharaoh.toml, laid down by make_wwe.py. Part of economy.c. Four duels in one day, without the map in between.
// The save knows in Block.themed whether an attempt runs, at which trial, and whether all four were ever won. A victory and the step to the next trial, or the reward, are
// one store(). Switched off between two duels or within one: that trial is played again. A defeat ends the attempt and costs nothing but the day.
enum { TRIAL_SHIFT = 9, TRIAL_MASK = 3 << TRIAL_SHIFT, ATTEMPT = 1 << 11, LEGACY = 1 << 12, INVITED = 0x80, TRIALS = 4 };                       // INVITED: of Block.told
static u32 trial(void) { return b_->themed >> TRIAL_SHIFT & 3; }
static u32 attempt_runs(void) { return b_->themed & ATTEMPT; }
static u32 legacy(void) { return (b_->themed & LEGACY) != 0; }
static u32 gods_won(void) { u32 n = 0; for (u32 q = 0; q < city->quests; q++) n += quest_done(q); return n; }
static u32 invited(void) { return gods_won() >= city->quests && b_->told & INVITED; }
static u32 pharaoh_waits(void) { return invited() && !legacy(); }   // his sign is on the map
static const ThemedDuel *trial_duel(void) { return &city->pharaoh->trial[trial()]; }

static u32 pharaoh_news(void) {
    if (gods_won() < city->quests || b_->told & INVITED) return 0;
    b_->told |= INVITED; store();
    say(city->pharaoh->opens, TO_MAP);
    return 1;
}
static u32 trial_resumes(void) {                                     // the game was switched off in an attempt. -> 1: it goes on
    u32 within = b_->playing == PHARAOH;
    if (within) b_->playing = NOBODY, store();
    if (!attempt_runs()) return 0;
    if (within) say(city->pharaoh->interrupted, TO_TRIAL); else go(P_TRIAL);
    return 1;
}
static void pharaoh_over(u32 how) {                                 // 1 won, 2 lost, 3 draw
    Block *b = b_;
    const ThemedDuel *d = trial_duel();
    u32 last = trial() == TRIALS - 1, first = 0, words = how == 1 ? d->won : how == 2 ? d->lost : city->pharaoh->draw;
    if (how == 1 && !last) b->themed += 1 << TRIAL_SHIFT;
    else if (how != 3) {
        if (how == 1) {
            first = !legacy();
            earn(first ? city->challenge_first : city->challenge_again); pay_dp(first ? DP_CHALLENGE_FIRST : DP_CHALLENGE_AGAIN);
            if (first) {
                for (u32 i = 0; i < PACK; i++) b->card[i] = city->pharaoh->pack[i];
                b->reward = OWED; b->reward_from = PHARAOH; b->reward_look = city->pharaoh->look;
            }
            b->themed |= LEGACY;
        }
        b->themed &= ~(ATTEMPT | TRIAL_MASK);
        end_day();
    }
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(words, attempt_runs() ? TO_TRIAL : first ? TO_ENDING : TO_MAP);
}
static void draw_trial(void) {
    u32 now = trial(), runs = attempt_runs() != 0;
    title("THE PHARAOH'S CHALLENGE");
    frame(4, 15, 232, 61); frame(4, 79, 232, 67);
    for (u32 i = 0; i < TRIALS; i++) {
        const ThemedDuel *d = &city->pharaoh->trial[i];
        u32 y = 20 + 13 * i, here = runs && i == now, done = runs && i < now;
        if (here) text(8, y, YELLOW, ">");
        text(18, y, here ? YELLOW : done ? GREY : WHITE, d->name);
        text_right(230, y, done ? GREEN : GREY, done ? "passed" : i == TRIALS - 1 ? "Atem" : data->duelist[d->duelist]);
    }
    if (runs) {
        text(10, 84, WHITE, trial_duel()->text);
        text(10, 100, GREY, "A defeat ends the attempt. Your Gods stay.");
        text(10, 111, GREY, "Switched off: this duel begins anew.");
        help("A Go on");
        return;
    }
    text(10, 84, YELLOW, "Four duels, one after the other!");
    text(10, 95, WHITE, "You will not return to the map in between.");
    text(10, 106, WHITE, "One defeat ends the attempt. It costs");
    text(10, 116, WHITE, "the day, nothing else.");
    if (DECK_SIZE < 40) text(10, 132, RED, "Your deck is not ready.");
    else if (legacy()) text(10, 132, GREEN, "Passed. You bear the Pharaoh's Legacy.");
    else text(10, 132, GREY, "Prepare your deck before you begin.");
    help("A Begin     B Map");
}
static void trial_leave(void) {
    if (room->leave == DO_SHOP) { room->merchant = here(city->pharaoh->place) - 1; visit(0); return; }
    if (room->leave != DO_TRIAL) { if (!attempt_runs()) new_mode(MAP_NEW_DAY); else go(P_TRIAL); return; }
    if (!attempt_runs()) b_->themed = (b_->themed & ~TRIAL_MASK) | ATTEMPT;
    begin_with(PHARAOH, SPEECH + 6 * trial_duel()->say);            // stores it
}

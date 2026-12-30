// The Nameless Duelist: ../rival.toml, laid down by make_wwe.py. Part of economy.c. After every fifth finished duel he stands where the map shows somebody to talk to (kind 2 of a
// place's choices); the player learns it only by going there. A victory, its reward and the next stage are one store().
#define PASSER_BY 2
static const ThemedDuel *rival_duel(void) { u32 n = mo->rival; return &city->rival[n < city->rivals ? n : city->rivals - 1]; }
static u32 rival_due(void) { return (s32)(pg->total[C_DUELS] - mo->rival_at) >= (s32)city->rival_every && DECK_SIZE >= 40 && b_->reward == NOTHING; }
static u32 rival_meets(u32 kind) {                                  // instead of what was chosen on the map
    if (kind != PASSER_BY || !rival_due()) return 0;
    begin_with(RIVAL, SPEECH + 6 * rival_duel()->say);
    return 1;
}
static void rival_over(u32 how) {                                   // 1 won, 2 lost, 3 draw
    Block *b = b_;
    const ThemedDuel *d = rival_duel();
    mo->rival_at = pg->total[C_DUELS] + 1;                          // this duel is counted right after this
    if (how == 1) {
        u32 first = mo->rival < city->rivals, n = 0;
        earn(first ? city->challenge_first : city->challenge_again); gain_dp(first ? d->wins * 50 : city->rival_again);
        if (first) {
            memset(b->card, 0, sizeof b->card); memset(mo->more, 0, sizeof mo->more);
            for (const u16 *c = d->reward; *c; c++) b->card[n++] = *c;
            b->reward = OWED; b->reward_from = SINGLE; mo->rival++;
        }
    }
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? d->won : d->lost, b->reward == OWED ? TO_PACK : TO_MAP);
}

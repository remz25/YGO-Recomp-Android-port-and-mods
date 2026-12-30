// The Nameless Duelist: ../rival.toml, laid down by make_wwe.py. Part of economy.c. After every fifth finished duel he stands where the map shows somebody to talk to (kind 2 of a
// place's choices); the player learns it only by going there. A victory, its reward and the next stage are one store(). The stages are his story; which of his decks he plays is drawn
// when he appears, each with the same chance (behind the stages in the same list), and kept in the save. Every victory gives three of the cards of his decks.
#define PASSER_BY 2
static const ThemedDuel *rival_duel(void) { u32 n = mo->rival; return &city->rival[n < city->rivals ? n : city->rivals - 1]; }
static const ThemedDuel *rival_deck(void) { return &city->rival[city->rivals + mo->rival_deck % city->rival_decks]; }
static u32 rival_due(void) { return (s32)(pg->total[C_DUELS] - mo->rival_at) >= (s32)city->rival_every && DECK_SIZE >= 40 && b_->reward == NOTHING; }
static u32 rival_meets(u32 kind) {                                  // instead of what was chosen on the map
    if (kind != PASSER_BY || !rival_due()) return 0;
    mo->rival_deck = random_of(city->rival_decks);
    begin_with(RIVAL, SPEECH + 6 * rival_duel()->say);
    return 1;
}
static void three_of(const u16 *list, Block *b) {                   // three different ones, first of those there are the fewest of; also vagabonds.c
    memset(b->card, 0, sizeof b->card); memset(mo->more, 0, sizeof mo->more);
    for (u32 n = 0; n < 3; n++) {
        u32 fewest = 9999, fit = 0, has;
        for (const u16 *c = list; *c; c++) {
            if (*c == b->card[0] || *c == b->card[1] || (has = TRUNK(*c), has = (has & 1023) + (has >> 10 & 3) + (has >> 12 & 3) + (has >> 14 & 3)) > fewest) continue;
            if (has < fewest) fewest = has, fit = 0;
            if (!random_of(++fit)) b->card[n] = *c;
        }
    }
    b->reward = OWED; b->reward_from = SINGLE;
}
static void rival_over(u32 how) {                                   // 1 won, 2 lost, 3 draw
    Block *b = b_;
    const ThemedDuel *d = rival_duel();
    mo->rival_at = pg->total[C_DUELS] + 1;                          // this duel is counted right after this
    if (how == 1) {
        u32 first = mo->rival < city->rivals;
        earn(first ? city->challenge_first : city->challenge_again); gain_dp(first ? d->wins * 50 : city->rival_again);
        three_of(city->rival_pool, b); mo->rival += first;
    }
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? d->won : d->lost, b->reward == OWED ? TO_PACK : TO_MAP);
}

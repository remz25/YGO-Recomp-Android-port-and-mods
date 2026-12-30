// The Vagabonds: ../vagabonds.toml, laid down by make_wwe.py. Part of economy.c. They stand on the game's own map as one of its own people does: a star, a tile with the
// face, a name, victories and defeats. A place's choices are a list of kinds (0 ends it) at MAP + 0xABA + 8 x place; theirs is a kind of its own, in the third row, which
// only the special encounters of some days use: whoever would stand there has something else to do on such a day.
#define VAGABOND_KIND 5
#define ROW 2
#define LEADER 6
#define JADEN 7                                                     // no Vagabond, but he stands on the map as they do: once the player has Convergence Summoned five times, for good
#define HIS_FIVE 5
#define KINDS(p) (MAP + 0xABA + 8 * (p))
static u32 all_six(void) { for (u32 i = 0; i < LEADER; i++) if (!mo->won[i]) return 0; return 1; }
static u32 jaden_here(void) { return city->vagabonds > JADEN && pg->total[C_CONVERGED] >= HIS_FIVE; }
static u8 *wins_over(u32 i) { return i == JADEN ? &mo->hero_won : &mo->won[i]; }
static u8 *losses_to(u32 i) { return i == JADEN ? &mo->hero_lost : &mo->lost[i]; }
static u32 place_today(u32 i) {                                     // eight of the fourteen places, all different
    static const u8 STEP[] = {1, 3, 5, 9, 11, 13};
    u32 day = TODAY;
    return modulo(day * 5 + week() * 3 + i * STEP[modulo(day, 6)], PLACES);
}
static u32 vagabond_at(u32 p) {                                     // -> number + 1
    for (u32 i = 0; i < city->vagabonds; i++) if (place_today(i) == p) return i < LEADER || (i == JADEN ? jaden_here() : all_six()) ? i + 1 : 0;
    return 0;
}
static u32 whom_at(u32 p) { return p < PLACES && KINDS(p)[ROW] == VAGABOND_KIND ? vagabond_at(p) : 0; }
void places_filled(void) {                                          // 0x08006710: who is where today
    ((void (*)(void))0x08006711)();
    load();
    for (u32 p = 0; p < PLACES; p++) if (KINDS(p)[1] && !KINDS(p)[ROW] && vagabond_at(p)) {
        KINDS(p)[ROW] = VAGABOND_KIND; KINDS(p)[ROW + 1] = 0;
        *(volatile u16 *)(KINDS(p) - 2) |= 4;                       // the third star
    }
}
void place_name(u32 p, const char **a, const char **b) {            // 0x08005238: what the chosen row is called; MAP + 0xB65, bit 0: no victories and defeats
    u32 i = (MAP[0xB29] & 7) == ROW + 1 ? whom_at(p & 255) : 0;
    room->facing = i;
    if (!i) { ((void (*)(u32, const char **, const char **))0x08005239)(p, a, b); return; }
    *a = city->vagabond[i - 1].duel.name; *b = 0;
    MAP[0xB65] &= ~1;
}
void place_record(const char *a, const char *b, u32 won, u32 lost) { // 0x080066B4: writes all that
    u32 i = room->facing;
    if (i) won = *wins_over(i - 1), lost = *losses_to(i - 1);
    ((void (*)(const char *, const char *, u32, u32))0x080066B5)(a, b, won, lost);
}
void place_faces(u32 p) {                                           // 0x08006D0C: the pictures of the rows
    ((void (*)(u32))0x08006D0D)(p);
    u32 i = whom_at(p & 255);
    if (!i) return;
    const u16 *f = city->vagabond[i - 1].face;                      // 16 colours, then 4 rows of 4 tiles
    volatile u16 *to = (volatile u16 *)(0x05000340 + 32 * ROW);
    for (u32 k = 0; k < 16; k++) to[k] = *f++;
    for (u32 y = 0; y < 4; y++) { to = (volatile u16 *)(0x06014080 + 128 * ROW + 0x400 * y); for (u32 k = 0; k < 64; k++) to[k] = *f++; }
}
static u32 vagabond_opens(void) { return city->vagabond[JADEN].opens; }
static const Vagabond *vagabond(void) { return &city->vagabond[room->ware]; }
static u32 vagabond_meets(u32 kind) {
    u32 i = whom_at(area_now() & 0xFF);
    if (kind != VAGABOND_KIND) return 0;
    if (!i || DECK_SIZE < 40 || b_->reward != NOTHING) { sound(3); new_mode(MAP_NEW_DAY); return 1; }
    room->ware = i - 1;
    begin_with(VAGABOND, SPEECH + 6 * (*wins_over(i - 1) | *losses_to(i - 1) ? vagabond()->again : vagabond()->duel.say));
    return 1;
}
static void vagabond_over(u32 how) {                                // 1 won, 2 lost, 3 draw
    u32 i = room->ware;
    const ThemedDuel *d = &vagabond()->duel;
    Block *b = b_;
    if (how == 1) {
        u32 first = !*wins_over(i);
        earn(first ? city->challenge_first : city->challenge_again); gain_dp(first ? city->vagabond_first : city->vagabond_again);
        if (*wins_over(i) < 255) ++*wins_over(i);
        if (i == JADEN) {                                           // a pack that opens: five different ones of his deck, first those never owned
            memset(b->card, 0, sizeof b->card);
            for (u32 k = 0; k < PACK; k++) b->card[k] = pick(vagabond()->pool, k, 1);
            b->reward = OWED; b->reward_from = SHOP; b->reward_look = vagabond()->look;
        } else three_of(d->cards + 1, b);                                  // of the deck just beaten; its first entry is how to play it
    }
    if (how == 2 && *losses_to(i) < 255) ++*losses_to(i);
    end_day();
    store();
    song(how == 1 ? 0x18 : 0x19);
    say(how == 1 ? d->won : d->lost, b->reward == OWED ? TO_PACK : TO_MAP);
}
static u32 jaden_news(void) {                                       // he comes to the city, and says so once
    if (mo->hero_told || !jaden_here()) return 0;
    mo->hero_told = 1; store();
    say(vagabond_opens(), TO_MAP);
    return 1;
}

// Lifetime counters, milestones, levels, titles, feats, collection rewards, and their pages. Part of economy.c. See ../progress.toml and progress.h.
// Counted is what the player does in a duel against the computer. It stays in memory until that duel's result is known, so nothing of a duel that was switched off counts.

#define progress (city->progress)
static u32 bit(const u8 *b, u32 n) { return b[n >> 3] >> (n & 7) & 1; }

// ---- in the duel ----

static void count(u32 what) { if (cd->mark == COUNTING && cd->live && cd->now[what] < 0xFFFF) cd->now[what]++; }
static void forget(void) { cd->tributed = cd->lost = cd->gave_up = cd->many = cd->played = 0; cd->battle = 0; cd->hitter = 0; cd->low = 0xFFFF; }
static void fold(void) {                                            // a duel is over: what it brought goes to its match. Nothing if the player gave up.
    for (u32 i = 0; i < COUNTS; i++) { if (!cd->gave_up) cd->match[i] += cd->now[i]; cd->now[i] = 0; }
    if (cd->gave_up) cd->match[C_GIVEN_UP]++; else cd->match[C_DUELS]++;
}
static u32 deck_fits(void) {                                        // the main deck; Attribute, Type and rarity of the Fusion Deck too
    u32 fits = PURE | COMMONS | ELEMENT | TRIBE, monsters = 0, attribute = 0, type = 0;
    for (u32 i = 1; i <= LAST_CARD; i++) {
        u32 t = TRUNK(i), s = STAT(i), kind = s >> 20 & 31, main = t >> 10 & 3;
        if (!(main | (t >> 14 & 3))) continue;
        if (!bit(progress->common, i)) fits &= ~COMMONS;
        if (kind > 20) { fits &= ~PURE; continue; }
        monsters += main;
        if (attribute && attribute != s >> 29) fits &= ~ELEMENT;
        if (type && type != kind) fits &= ~TRIBE;
        attribute = s >> 29; type = kind;
    }
    if (monsters >= 30) fits |= HORDE;
    return monsters ? fits : fits & ~(ELEMENT | TRIBE);
}
static void counting_starts(void) {                                 // the computer's deck is made: a duel begins
    if (cd->mark == COUNTING && cd->live && (DUEL_MATCH & 3) > 1) fold();     // the match goes on
    else { memset((void *)cd, 0, sizeof *cd); cd->mark = COUNTING; }
    forget(); cd->live = 1; cd->deck = deck_fits();
}
enum { LAST_STAND, UNTOUCHABLE, COMEBACK, HEAVY, BREAKER, FRENZY, TRIBUTER, DELIVERY, ONE_MONSTER, SPELLBOUND, TACTICIAN, EMPTY, PURE_, HORDE_, COMMON_, ELEMENT_, TRIBE_,
       IMPOSSIBLE, NO_MAGIC, NO_TRAP, LONG, SUMMONER, LAST_CARD_, EYE,
       STORM, FLIPPER, RITUAL, LIBRARY, SWIFT, DEMOLITION, OVERKILL, PATIENT };
static u32 feats_of(void) {                                         // the duel is won: what was done in it?
    const volatile u16 *n = cd->now;
    u32 plain = n[C_SUMMONS] - n[C_TRIBUTES] - n[C_FLIPS] - n[C_SPECIALS], f = 0;
#define DONE(i, is) if (is) f |= 1u << (i)
    DONE(LAST_STAND, SIDE(0, 0, u16) <= 1000); DONE(UNTOUCHABLE, !cd->lost); DONE(COMEBACK, cd->low < 1000); DONE(HEAVY, cd->battle >= 4000);
    DONE(BREAKER, n[C_DESTROYED] >= 5); DONE(FRENZY, n[C_FUSIONS] >= 3); DONE(TRIBUTER, n[C_TRIBUTES] >= 3); DONE(DELIVERY, n[C_SPECIALS] >= 5);
    DONE(ONE_MONSTER, cd->battle && !cd->many); DONE(SPELLBOUND, !plain && !n[C_TRIBUTES]); DONE(TACTICIAN, n[C_TRAPS] >= 3); DONE(EMPTY, !SIDE(0, HAND, u8));
    DONE(PURE_, cd->deck & PURE); DONE(HORDE_, cd->deck & HORDE); DONE(COMMON_, cd->deck & COMMONS); DONE(ELEMENT_, cd->deck & ELEMENT); DONE(TRIBE_, cd->deck & TRIBE);
    DONE(IMPOSSIBLE, cd->low <= 100); DONE(NO_MAGIC, !n[C_SPELLS]); DONE(NO_TRAP, !n[C_TRAPS]); DONE(LONG, *(volatile u16 *)0x0201AAF0 + 1 >= 30);
    DONE(SUMMONER, plain && n[C_TRIBUTES] && n[C_FLIPS] && n[C_SPECIALS]); DONE(LAST_CARD_, SIDE(0, 3, u8) <= 1);
    DONE(STORM, n[C_SPELLS] >= 7); DONE(FLIPPER, n[C_FLIPS] >= 3); DONE(RITUAL, n[C_RITUALS]); DONE(LIBRARY, DECK_SIZE >= 60); DONE(SWIFT, *(volatile u16 *)0x0201AAF0 + 1 <= 8);
    DONE(DEMOLITION, n[C_DESTROYED] >= 10); DONE(OVERKILL, cd->battle >= 8000); DONE(PATIENT, n[C_ATTACKS] <= 3);
    return f;
}
static u32 is_masters(u32 i, u32 n), master_in_deck(u32 i);                                // masters.c
static void played(u32 n) { if (cd->mark == COUNTING && cd->live) for (u32 i = 0; i < city->masters; i++) if (is_masters(i, n)) cd->played |= 1 << i; }
#define FOUGHT(o, t) (*(volatile t *)(0x02018150 + (o)))            // the battle being fought: zone of the turn player's monster, damage of each side
// Every command of the duel passes here before it is queued; bit 15: the computer's.
static void themed_order(u32 what, u32 a), themed_tributes(u32 p, u32 tributes), themed_fusion(u32 p);      // themed.c
void seen_order(u32 what, u32 a, u32 b) {
    themed_order(what & 0xFFFF, a);
    if (cd->mark != COUNTING || !cd->live) return;
    u32 now = SIDE(0, 0, u16);
    if (now && now < cd->low) cd->low = now;                        // 0 before the duel has begun; and who has none left does not win
    switch (what & 0xFFFF) {
    case 0x72: {                                                    // a card is activated
        u32 n = a & 0x7FF, type = STAT(n) >> 20 & 31;
        if (n <= LAST_CARD && type > 20 && !(what & 0x8000)) played(n);
        if (n <= LAST_CARD && type > 20) count(type == 22 ? C_SPELLS : C_TRAPS);
        break; }
    case 0x33: case 0x34: count(C_ATTACKS); break;                  // an attack at a monster, or directly
    case 0x31: case 0x8031: {                                       // the battle is fought
        u32 hurt = FOUGHT(0x1E, u16), hitter = 0x100 | ((what & 0x8000 ? FOUGHT(1, u8) >> 1 : FOUGHT(0, u16) >> 6) & 7);
        if (FOUGHT(0x12, u16)) cd->lost = 1;
        if (!hurt) break;
        hitter = hitter << 4 ^ (FOUGHT(0xA, u16) & 0xFFF);          // zone and card
        if (cd->battle && cd->hitter != hitter) cd->many = 1;
        cd->battle += hurt; cd->hitter = hitter;
        break; }
    case 0x43: if (b) cd->lost = 1; break;                          // Life Points change by other means
    case 0x40: cd->gave_up = 1; break;                              // "Surrender" in the menu of the duel, nothing else
    case 0x04:                                                      // the result: 0 won, 1 lost, 2 draw
        if (a || cd->gave_up) break;
        count(C_WINS);
        for (u32 i = 0; i < city->masters; i++) if (cd->played >> i & 1 || master_in_deck(i)) cd->card_wins[i]++;
        if (progress->strength <= data->strength[DUEL_INFO >> 12 & 31] || (ours() && b_->playing == BOSS)) count(C_STRONG);
        cd->feats |= feats_of();
        break;
    }
}
static void counted_arrival(u32 p, u32 how, u32 card) {                       // from arrived(): 5 Normal Summon, 6 Flip Summon, 7 Special Summon, 8 Set
    if (p || how == 8) return;
    count(C_SUMMONS); played(card);
    if (how == 5 && cd->tributed) count(C_TRIBUTES);
    if (how == 6) count(C_FLIPS);
    if (how == 7) count(C_SPECIALS);
    cd->tributed = 0;
}
static u32 shows(u32 at);                                           // mai.c
void summon_from_hand(u32 p, u32 at, u32 z, u32 tributes, u32 up) { themed_tributes(p & 1, tributes); if (!p) cd->tributed = tributes != 0; else if (!tributes && !up && shows(at)) up = 1; normal_summon(p, at, z, tributes, up); }
void fusion_summon(u32 p, const u32 *c, u32 a, u32 b) { themed_fusion(p & 1); if (!p) count(C_FUSIONS); special_summon(p, c, a, b); }          // Polymerization, Fusion Gate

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
    u32 other[2];
    for (u32 i = 0; i < 8; i++) ((u8 *)other)[i] = ((volatile u8 *)PROGRESS_AT(1))[i];
    progress_read(PROGRESS_AT(0), pg);
    u32 first = progress_good(pg), counter = pg->counter;
    if (first && (other[0] != PROGRESS_MARK || other[1] < counter)) return;
    progress_read(PROGRESS_AT(1), pg);
    if (progress_good(pg)) return;
    if (first) { progress_read(PROGRESS_AT(0), pg); return; }
    memset(pg, 0, sizeof *pg);                                      // none: a new game, an older save - or both are damaged, then what is reached already must not be paid again
    pg->earned = b_->taken; pg->packs = b_->packs_taken; pg->quiet = b_->taken != 0;
}
// Two blocks, two stores: this one says what was ever earned, the other one what of it was handed over. Whenever they differ, the difference is still to be paid.
static void hand_over(void) {
    if (pg->earned <= b_->taken) return;
    gain_dp(pg->earned - b_->taken); b_->taken = pg->earned; store();
}

// ---- what is reached, and what it brings ----

static u32 level(void) {
    u32 n = 1, xp = pg->xp;
    for (u32 need; n < TOP_LEVEL && xp >= (need = progress->first + progress->more * n); n++) xp -= need;
    return n;
}
static u32 level_xp(u32 *need) {                                    // -> XP since the last level, and how many the next one takes
    u32 n = 1, xp = pg->xp;
    for (; n < TOP_LEVEL && xp >= (*need = progress->first + progress->more * n); n++) xp -= *need;
    return xp;
}
static void more_xp(u32 n) {
    u32 old = level();
    if (pg->quiet) return;
    pg->xp = pg->xp + n > 999999 ? 999999 : pg->xp + n;
    if (level() > old) room->level = level();
}
static void look_through(void) {                                    // what of the collection the game has saved
    memset((void *)held, 0, sizeof *held);
    for (u32 i = 1; i <= LAST_CARD; i++) {
        volatile u8 *t = (volatile u8 *)(0x0E000008 + 4 * i);
        if (!(t[0] | t[1])) continue;
        held->unique++;
        u32 s = STAT(i), type = s >> 20 & 31;
        if (type <= 20 && bit(progress->pool, i)) held->attribute[s >> 29]++, held->type[type]++;
    }
}
static u32 saved_card(u32 n) { volatile u8 *t = (volatile u8 *)(0x0E000008 + 4 * n); return (t[0] | t[1]) != 0; }
static u32 value(const Track *t) {
    switch (t->kind) {
    case T_COUNT: return pg->total[t->what];
    case T_LEVEL: return level();
    case T_UNIQUE: return held->unique;
    case T_ATTRIBUTE: return held->attribute[t->what];
    case T_TYPE: return held->type[t->what];
    }
    u32 n = 0;
    for (const u16 *c = t->cards; *c; c++) n += saved_card(*c);
    return n;
}
static u32 complete(u32 i) { return pg->paid[i] >= progress->track[i].steps; }
static void bring(u32 dp, u32 pack) {
    if (pg->quiet) return;
    pg->earned += dp; pg->milestones += dp;
    if (pack && (u16)(pg->packs - b_->packs_taken) < QUEUE) { pg->queue[pg->packs % QUEUE] = pack - 1; pg->packs++; }
}
static u32 new_feats(u32 f, u32 from) {                             // from: 0 or 32
    u32 *has = from ? &pg->feats_2 : &pg->feats, *told = from ? &pg->feats_2_told : &pg->feats_told;
    f &= ~*has;
    for (u32 i = 0; i < 32 && from + i < progress->feats; i++) if (f >> i & 1) {
        const Feat *t = &progress->feat[from + i];
        *has |= 1u << i; bring(t->dp, t->pack); more_xp(progress->xp[t->tier >= GOLD ? XP_MAJOR : XP_CHALLENGE]);
        if (pg->quiet) *told |= 1u << i;
    }
    return f != 0;
}
// The feats behind the first 32, in the order of ../progress.toml: the Vagabonds.
static u32 beaten_vagabonds(u32 times, u32 of) { u32 n = 0; for (u32 i = 0; i < of; i++) n += mo->won[i] >= times; return n; }
static u32 vagabond_feats(void) {
    u32 six = beaten_vagabonds(1, 6), wins = 0;
    for (u32 i = 0; i < 7; i++) wins += mo->won[i];
    return (six > 0) | (six > 2) << 1 | (six > 5) << 2 | (mo->won[6] > 0) << 3 | (wins >= 20) << 4 | (beaten_vagabonds(3, 7) > 6) << 5;
}
static u32 counted_kind(u32 kind) { u32 n = 0; for (u32 i = 0; i < progress->tracks; i++) n += progress->track[i].kind == kind && complete(i); return n; }
static u32 is_reached(const Title *t) {
    switch (t->by) {
    case BY_LEVEL: return level() >= t->need;
    case BY_COUNT: return pg->total[t->what] >= t->need;
    case BY_CHAMPION: return b_->titles != 0;
    case BY_TOURNAMENTS: return pg->total[C_TOURNAMENTS] >= t->need;
    case BY_DRAGONS: for (u32 i = 0; i < progress->tracks; i++) if (progress->track[i].kind == T_TYPE && progress->track[i].what == 1) return complete(i); return 0;
    case BY_BOSSES: return bits(b_->beaten) >= data->bosses;
    case BY_UNIQUE: for (u32 i = 0; i < progress->tracks; i++) if (progress->track[i].kind == T_UNIQUE) return pg->paid[i] && progress->track[i].step[pg->paid[i] - 1].at >= t->need; return 0;
    case BY_ATTRIBUTES: return counted_kind(T_ATTRIBUTE) >= t->need;
    case BY_TYPES: return counted_kind(T_TYPE) >= t->need;
    case BY_PHARAOH: return legacy();
    case BY_RIVAL: return mo->rival >= t->need;
    case BY_VAGABOND: return mo->won[t->need - 1] > 0;
    case BY_MASTER: return mo->masters >> (t->need - 1) & 1;
    }
    return 0;
}
static u32 gone_up(u8 *seen, u32 now, u32 xp) {                     // XP for what the first block knows
    if (now <= *seen) return 0;
    more_xp((now - *seen) * progress->xp[xp]); *seen = now;
    return 1;
}
// Pays all that is reached and not paid. all: with the collection. -> 1 if there was something
static u32 reward_all(u32 all) {
    const struct Progression *t = progress;
    u32 any = 0, n = 0;
    any |= gone_up(&pg->bosses, bits(b_->beaten), XP_BOSS);
    if (b_->titles > pg->champion) pg->total[C_TOURNAMENTS] += b_->titles - pg->champion;
    any |= gone_up(&pg->champion, b_->titles, XP_TOURNAMENT);
    any |= gone_up(&pg->challenges, challenges_won() + bits(b_->themed & THEMED_WON) + bits(mo->masters), XP_CHALLENGE);
    for (u32 q = 0; q < city->quests; q++) n += b_->quest[q] >= city->quest[q].stages;
    n += legacy();
    any |= gone_up(&pg->quests, n, XP_QUEST);
    if (all) look_through();
    any |= tasks_look();
    if (all) any |= tasks_begin();
    u32 again = 1;
    while (again) {                                                 // a completed set is a feat, a feat brings XP, XP a level
        again = 0;
        for (u32 i = 0; i < t->tracks; i++) {
            const Track *k = &t->track[i];
            if (k->kind >= T_UNIQUE && !all) continue;
            if (complete(i)) continue;
            for (u32 v = value(k); pg->paid[i] < k->steps && v >= k->step[pg->paid[i]].at; pg->paid[i]++, again = 1) bring(k->step[pg->paid[i]].dp, k->step[pg->paid[i]].pack);
            if (pg->quiet) pg->told[i] = pg->paid[i];
        }
        if (b_->sets || counted_kind(T_SET)) again |= new_feats(1u << EYE, 0);
        again |= new_feats(vagabond_feats(), 32);
        any |= again;
    }
    for (u32 i = 0; i < t->titles; i++) if (!(pg->titles >> i & 1) && is_reached(&t->title[i])) { pg->titles |= 1u << i; any = 1; if (pg->quiet) pg->titles_told |= 1u << i; }
    if (all && pg->quiet) pg->quiet = 0, any = 1;
    return any;
}
static void add_counts(const volatile u16 *n, u32 feats) {
    const struct Progression *t = progress;
    for (u32 i = 0; i < COUNTS; i++) pg->total[i] = pg->total[i] + n[i] > 999999 ? 999999 : pg->total[i] + n[i];
    pg->earned += n[C_DUELS] * t->duel;
    more_xp(n[C_DUELS] * t->xp[XP_DUEL] + n[C_WINS] * t->xp[XP_WIN] + n[C_STRONG] * t->xp[XP_STRONG] + n[C_TOURNAMENTS] * t->xp[XP_TOURNAMENT]);
    new_feats(feats, 0);
    reward_all(0);
}
static void add_card_wins(const volatile u8 *n) { for (u32 i = 0; i < 8; i++) pg->card_wins[i] = pg->card_wins[i] + n[i] > 250 ? 250 : pg->card_wins[i] + n[i]; }
static void settle_counts(void) {                                   // as settle_owed() does with DP
    u32 any = pg->promised_feats;
    for (u32 i = 0; i < COUNTS; i++) any |= pg->promised[i];
    if (any) {
        if (pg->promised_day <= SAVED_DAY) add_card_wins(pg->card_promised), add_counts(pg->promised, pg->promised_feats);
        else if (pg->promised_day <= TODAY) return;
        memset(pg->promised, 0, sizeof pg->promised); memset(pg->card_promised, 0, sizeof pg->card_promised); pg->promised_feats = 0; progress_store();
    }
    hand_over();
}
static void progress_today(void) { settle_counts(); if (reward_all(1)) progress_store(); hand_over(); }                  // a day begins, or the map comes back
// A duel or a match has its result. ours: one of our own duels, whose result is saved already; else the game saves it only later.
static void counting_ends(u32 ours, u32 tournament, u32 duelist) {
    if (cd->mark != COUNTING || !cd->live) return;
    fold();
    cd->live = 0;
    if (tournament) cd->match[C_TOURNAMENTS]++;
    settle_counts();
    if (cd->match[C_DUELS] && duelist) pg->met |= 1u << (duelist & 31);
    if (ours) add_card_wins(cd->card_wins), add_counts(cd->match, cd->feats);
    else { pg->promised_day = TODAY; for (u32 i = 0; i < COUNTS; i++) pg->promised[i] += cd->match[i]; for (u32 i = 0; i < 8; i++) pg->card_promised[i] += cd->card_wins[i]; pg->promised_feats |= cd->feats; }
    progress_store();
    hand_over();
}
// An exclusive pack is waiting: drawn and taken from the queue in one store of the first block, as every other pack. Cards the player does not own come first.
static u32 pack_waits(void) {
    Block *b = b_;
    if (b->reward != NOTHING || pg->packs == b->packs_taken) return 0;
    const Exclusive *p = &progress->pack[pg->queue[b->packs_taken % QUEUE]];
    memset(b->card, 0, sizeof b->card);
    for (u32 i = 0; i < PACK; i++) b->card[i] = pick(p->cards, i, 1);
    b->reward = OWED; b->reward_from = SHOP; b->reward_look = p->look; b->packs_taken++;
    store();
    return 1;
}

// ---- the pages ----

static void bar(u32 y, u32 part_, u32 all, u32 colour) {
    fill(10, y, 220, 3, DARK);
    u32 w = all ? __aeabi_uidiv(220 * part_, all) : 220;
    if (w) fill(10, y, w > 220 ? 220 : w, 3, colour);
}
static const char *worn(void) { return pg->title && pg->title <= progress->titles ? progress->title[pg->title - 1].name : 0; }
static u32 feat_untold(u32 i) { return (i < 32 ? pg->feats & ~pg->feats_told : pg->feats_2 & ~pg->feats_2_told) >> (i & 31) & 1; }
static u32 feats_known(void) { u32 n = 0; for (u32 i = 0; i < progress->feats; i++) n += progress->feat[i].tier != HIDDEN || has_feat(i); return n; }
static u32 feat_at(u32 row) { for (u32 i = 0; i < progress->feats; i++) if ((progress->feat[i].tier != HIDDEN || has_feat(i)) && !row--) return i; return 0; }
#define FIRST_SET (progress->ladders + 1)                           // the first track of the collection; the level is before it
#define SUBPAGES 4
static u32 progress_rows(void) { return room->page == P_PROFILE ? SUBPAGES : room->page == P_TITLES ? progress->titles : room->page == P_FEATS ? feats_known() : room->page == P_TRACKS ? progress->tracks - FIRST_SET : 0; }

static void draw_profile(void) {
    static const char *const SUB[] = {"Titles", "Feats", "Collection Rewards", "Duelist Records"};
    const struct Progression *t = progress;
    u32 l = level(), need = 1, xp = level_xp(&need), x, visible = 0, hidden = 0, all = 0;
    for (u32 i = 0; i < t->feats; i++) { u32 h = t->feat[i].tier == HIDDEN, d = has_feat(i); all += !h; visible += d && !h; hidden += d && h; }
    title("DUELIST PROFILE"); balance();
    frame(4, 15, 232, 84); frame(4, 102, 232, 44);
    x = text(10, 19, GREY, "Level"); number(x + 4, 19, YELLOW, l);
    text_right(230, 19, worn() ? YELLOW : GREY, worn() ? worn() : "no title");
    bar(29, l == TOP_LEVEL ? 1 : xp, l == TOP_LEVEL ? 1 : need, l == TOP_LEVEL ? GREEN : BLUE);
    if (l == TOP_LEVEL) { text(10, 35, GREEN, "The highest level there is"); }
    else { x = text(10, 35, GREY, "XP"); part(x + 4, 35, WHITE, xp, need); }
    const Track *k = &t->track[t->ladders];
    if (!complete(t->ladders)) { const Step *s = &k->step[pg->paid[t->ladders]]; x = text(104, 35, GREY, "Level"); x = number(x + 3, 35, GREY, s->at); x = text(x, 35, GREY, ":"); x = dp_text(x + 4, 35, GREEN, s->dp); if (s->pack) text(x + 3, 35, GREEN, "+ pack"); }
    x = text(10, 48, GREY, "Duels"); number(66, 48, WHITE, pg->total[C_DUELS]);
    text(124, 48, GREY, "won"); number(190, 48, WHITE, pg->total[C_WINS]);
    text(10, 58, GREY, "Tournaments"); number(80, 58, WHITE, pg->total[C_TOURNAMENTS]);
    text(124, 58, GREY, "Met"); part(190, 58, WHITE, bits(pg->met), DUELISTS);
    text(10, 68, GREY, "Feats"); part(66, 68, WHITE, visible, all);
    text(124, 68, GREY, "Hidden feats"); number(190, 68, WHITE, hidden);
    text(10, 78, GREY, "Cards"); number(66, 78, WHITE, held->unique);
    text(124, 78, GREY, "Attributes"); part(190, 78, WHITE, counted_kind(T_ATTRIBUTE), 6);
    text(10, 88, GREY, "Rewards"); dp_text(66, 88, WHITE, pg->milestones);
    text(124, 88, GREY, "Types"); part(190, 88, WHITE, counted_kind(T_TYPE), 20);
    for (u32 i = 0; i < SUBPAGES; i++) { u32 y = 105 + 10 * i, c = i == room->cursor ? YELLOW : WHITE; if (i == room->cursor) text(10, y, YELLOW, ">"); text(20, y, c, SUB[i]); }
    part(170, 105, GREY, bits(pg->titles), t->titles); part(170, 115, GREY, visible, all);
    help("A Choose     B Back");
}
static void draw_records(void) {
    const struct Progression *t = progress;
    title("DUELIST RECORDS"); balance();
    frame(4, 15, 232, 131);
    for (u32 i = 0; i < t->ladders; i++) {
        const Track *l = &t->track[i];
        u32 y = 18 + 16 * i, n = value(l), at = pg->paid[i], done = complete(i), need = l->step[done ? l->steps - 1 : at].at, from = at ? l->step[at - 1].at : 0;
        text(10, y, WHITE, l->name);
        if (done) { number(122, y, GREEN, n); text_right(230, y, GREEN, "complete"); }
        else { part(122, y, GREY, n, need); dp_text(188, y, YELLOW, l->step[at].dp); }
        bar(y + 9, done ? 1 : n <= from ? 0 : n - from, done ? 1 : need - from, done ? GREEN : BLUE);
    }
    u32 x = text(10, 134, GREY, "Rewards in all:"); x = dp_text(x + 4, 134, WHITE, pg->milestones); x = text(x + 14, 134, GREY, "Duels won:"); part(x + 4, 134, WHITE, pg->total[C_WINS], pg->total[C_DUELS]);
    help("B Back");
}
static void draw_list(void) {                                       // titles, feats, collection
    static const char *const TIER[] = {"Bronze", "Silver", "Gold", "hidden"};
    static const u8 METAL[] = {RED, GREY, YELLOW, BLUE};
    const struct Progression *t = progress;
    u32 page = room->page, here = room->cursor, all = progress_rows(), top = here < ROWS - 1 || all <= ROWS ? 0 : here + 2 > all ? all - ROWS : here + 2 - ROWS, x;
    title(page == P_TITLES ? "TITLES" : page == P_FEATS ? "FEATS" : "COLLECTION REWARDS"); balance();
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    for (u32 row = top; row < all && row < top + ROWS; row++) {
        u32 y = 19 + 11 * (row - top), at = row == here;
        if (at) text(8, y, YELLOW, ">");
        if (page == P_TITLES) {
            u32 open = pg->titles >> row & 1;
            text(18, y, at ? YELLOW : open ? WHITE : GREY, t->title[row].name);
            text_right(230, y, row + 1 == pg->title ? GREEN : GREY, row + 1 == pg->title ? "worn" : open ? "earned" : "locked");
        } else if (page == P_FEATS) {
            u32 i = feat_at(row), done = has_feat(i); const Feat *f = &t->feat[i];
            text(18, y, at ? YELLOW : done ? WHITE : GREY, f->name);
            text(150, y, METAL[f->tier], TIER[f->tier]);
            if (done) text_right(230, y, GREEN, "done"); else dp_text(192, y, GREY, f->dp);
        } else {
            u32 i = row + FIRST_SET, n = value(&t->track[i]), done = complete(i); const Track *k = &t->track[i];
            text(18, y, at ? YELLOW : done ? WHITE : GREY, k->name);
            if (done) { number(130, y, GREEN, n); text_right(230, y, GREEN, "complete"); }
            else { part(130, y, GREY, n, k->step[pg->paid[i]].at); if (k->step[pg->paid[i]].dp) dp_text(188, y, GREY, k->step[pg->paid[i]].dp); }
        }
    }
    if (top) text(228, 16, GREY, "^");
    if (top + ROWS < all) text(228, 113, GREY, "v");
    if (page == P_TITLES) { text(10, 131, pg->titles >> here & 1 ? GREEN : WHITE, t->title[here].text); help("A Wear or take off     B Back"); }
    else if (page == P_FEATS) {
        u32 i = feat_at(here), hidden = 0;
        for (u32 k = 0; k < t->feats; k++) hidden += t->feat[k].tier == HIDDEN && !has_feat(k);
        text(10, 126, WHITE, t->feat[i].text);
        if (hidden) { x = text(10, 136, GREY, "Not discovered yet:"); number(x + 4, 136, GREY, hidden); }
        help("Once each, against anybody.     B Back");
    } else {
        u32 i = here + FIRST_SET; const Track *k = &t->track[i]; const Step *s = &k->step[pg->paid[i]];
        if (complete(i)) text(10, 131, GREEN, "Every step is paid.");
        else {
            if (k->kind == T_SET) { const u16 *c = k->cards; while (*c && saved_card(*c)) c++; if (*c) { x = text(10, 126, GREY, "Missing:"); text(x + 4, 126, WHITE, economy->card[*c]); } }
            else { x = text(10, 126, GREY, "Next at"); x = number(x + 4, 126, WHITE, s->at); if (k->kind == T_UNIQUE) text(x + 4, 126, GREY, "different cards"); else { x = text(x, 126, GREY, ", of"); number(x + 4, 126, WHITE, k->step[k->steps - 1].at); text(x + 28, 126, GREY, "that can be won"); } }
            if (s->pack) { x = text(10, 136, GREY, "With a pack:"); text(x + 4, 136, YELLOW, t->pack[s->pack - 1].name); }
            else if (!s->dp) text(10, 136, GREY, "Battle City's Collections pay this one.");
        }
        help("B Back");
    }
}

// What is new since the last time; leaving the page says it was seen. Row by row, so that nothing gets lost if there is more than one page of it.
#define NEWS_ROWS 11
static u32 news(u32 draw, u32 rows) {                               // draw: 1 on the screen, 0 mark as seen. -> rows used
    const struct Progression *t = progress;
    u32 row = 0, x;
    for (u32 i = 0; i < t->titles && row < rows; i++) if ((pg->titles & ~pg->titles_told) >> i & 1) {
        if (draw) { x = text(10, 20 + 11 * row, GREY, "New title:"); text(x + 4, 20 + 11 * row, YELLOW, t->title[i].name); } else pg->titles_told |= 1u << i;
        row++;
    }
    for (u32 i = 0; i < t->feats && row < rows; i++) if (feat_untold(i)) {
        const Feat *f = &t->feat[i];
        if (draw) { x = text(10, 20 + 11 * row, f->tier == HIDDEN ? BLUE : GREY, f->tier == HIDDEN ? "Found:" : "Feat:"); text(x + 4, 20 + 11 * row, WHITE, f->name); if (f->dp) { x = text(180, 20 + 11 * row, GREEN, "+"); dp_text(x, 20 + 11 * row, GREEN, f->dp); } else text(180, 20 + 11 * row, GREEN, "+ pack"); }
        else if (i < 32) pg->feats_told |= 1u << i;
        else pg->feats_2_told |= 1u << (i - 32);
        row++;
    }
    for (u32 i = 0; i < t->tracks; i++) for (u32 k = pg->told[i]; k < pg->paid[i] && row < rows; k++, row++) {
        const Step *s = &t->track[i].step[k];
        u32 y = 20 + 11 * row;
        if (!draw) { pg->told[i]++; continue; }
        text(10, y, WHITE, t->track[i].name); number(114, y, WHITE, s->at);
        if (s->dp) { x = text(141, y, GREEN, "+"); dp_text(x, y, GREEN, s->dp); }
        if (s->pack) text_right(230, y, GREEN, "+ pack");
    }
    return row;
}
static u32 untold(void) {
    if (pg->titles & ~pg->titles_told || pg->feats & ~pg->feats_told || pg->feats_2 & ~pg->feats_2_told) return 1;
    for (u32 i = 0; i < progress->tracks; i++) if (pg->told[i] < pg->paid[i]) return 1;
    return 0;
}
static void draw_news(void) { title("WELL DONE!"); balance(); frame(4, 15, 232, 131); news(1, NEWS_ROWS); help("A Go on"); }
static void draw_progress(void) {
    switch (room->page) {
    case P_PROFILE: draw_profile(); break;
    case P_RECORDS: draw_records(); break;
    case P_NEWS: draw_news(); break;
    default: draw_list();
    }
}
static u32 progress_choice(void) {
    u32 i = room->cursor;
    switch (room->page) {
    case P_NEWS: case P_PROFILE: return DO_DONE;
    case P_TITLES: if (!(pg->titles >> i & 1)) return 0; pg->title = pg->title == i + 1 ? 0 : i + 1; progress_store(); return 99;
    }
    return 0;
}
static void progress_leave(void) {
    static const u8 PAGE[] = {P_TITLES, P_FEATS, P_TRACKS, P_RECORDS};
    if (room->page == P_NEWS) { news(0, NEWS_ROWS); progress_store(); new_mode(MAP_NEW_DAY); }
    else if (room->page != P_PROFILE) { u32 c = 0; while (PAGE[c] != room->page) c++; go(P_PROFILE); room->cursor = c; }
    else if (room->leave == DO_BACK) { go(P_CITY); room->cursor = M_PROFILE; }
    else { look_through(); go(PAGE[room->cursor]); }
}

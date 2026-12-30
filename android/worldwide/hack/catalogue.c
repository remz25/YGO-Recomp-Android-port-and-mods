enum { E_LOCKED, E_UPCOMING, E_AVAILABLE, E_RUNNING, E_LOST, E_CLAIMED };                                 // events.c
static u32 event_state(u32 i), event_prize(u32 i, u32 w);
// The card catalogue: every card, owned or not, with search and filters, its page, and where it can be had. Part of screen.c. Nothing here changes a card, a deck or DP.

// ---- what the save remembers ----

static u32 owned_good(const Owned *o) { return o->mark == COLLECTION_MARK && o->version == 1 && o->sum == sum_bytes(o, sizeof *o - 4); }
static void owned_read(u32 copy) { volatile u8 *f = (volatile u8 *)COLLECTION_AT(copy), *t = (volatile u8 *)&sh->own; for (u32 i = 0; i < sizeof(Owned); i++) t[i] = f[i]; }
static void owned_store(void) {
    Owned *o = &sh->own;
    o->mark = COLLECTION_MARK; o->version = 1; o->counter++;
    o->sum = sum_bytes(o, sizeof *o - 4);
    volatile u8 *t = (volatile u8 *)COLLECTION_AT(o->counter & 1);
    for (u32 i = 0; i < sizeof *o; i++) t[i] = ((u8 *)o)[i];
}
static void owned_load(void) {
    owned_read(1);
    u32 second = owned_good(&sh->own) ? sh->own.counter : 0;
    owned_read(0);
    if (owned_good(&sh->own) && sh->own.counter > second) return;
    owned_read(1);
    if (!second) memset(&sh->own, 0, sizeof sh->own);
}
static u32 favourite(u32 n) { return bit(sh->own.marked, n); }
// Cards owned for the first time go to the newest ones. A save that has none of this yet: what is owned already is not new.
static void collection_today(void) {
    Owned *o = &sh->own;
    owned_load();
    u32 any = !o->mark, fresh = any;
    for (u32 i = 1; i <= LAST_CARD; i++) {
        if (!card_owned(i) || bit(o->seen, i)) continue;
        o->seen[i >> 3] |= 1 << (i & 7); any = 1;
        if (fresh) continue;
        u32 at = modulo(o->news++, NEWEST);
        if (o->news >= 60000) o->news -= 40000;                     // a multiple of NEWEST
        o->newest[at].card = i; o->newest[at].day = TODAY;
    }
    if (any) owned_store();
}

// ---- where a card can be had ----

enum { NOW, REPEAT, LATER, LOCKED, CLAIMED };                      // NOW: once, and still to be had; REPEAT: again and again; LATER: open, but not today; LOCKED: something must be done first; CLAIMED: had already
static const char *const STATE[] = {"now", "now", "later", "locked", "claimed"};
static const u8 SHADES[] = {GREEN, GREEN, YELLOW, RED, GREY};
static u32 everybody(u32 n) { return ((u32 (*)(u32))0x08008F49)(n); }                                       // the game's: every duelist beaten n times
static u32 booster_open(const Booster *b) {                         // as the game decides at 0x76BA8
    u32 won = P(0x215F, u8) >> 1 & 15;
    switch (b->rule) {
    case ALWAYS: return REPEAT;
    case OWNS: return card_owned(b->what) ? REPEAT : LOCKED;
    case POINTS_: return POINTS >= b->what ? REPEAT : LOCKED;
    case EVERYBODY: return everybody(1) && won && (P(0x215F, u8) & 0x60) == 0x60 ? REPEAT : LOCKED;
    case EVERYBODY_10: return everybody(10) ? REPEAT : LOCKED;
    case SATURDAYS: return won >= b->what ? REPEAT : LOCKED;
    case SPECIAL_10: { u32 n = 0; for (u32 i = 0; i < catalogue->boosters; i++) { const Booster *q = &catalogue->booster[i]; n += q->type >= 11 && q->type <= 26 && booster_open(q) == REPEAT; } return n > 9 ? REPEAT : LOCKED; }
    case IN_A_ROW: return (P(0x215F, u8) >> 7 | (P(0x2160, u8) & 1) << 1) > 2 ? REPEAT : LATER;
    case ON_MONDAY: return weekday() == 1 && TODAY != 1 && modulo(TODAY, 28) != 1 ? REPEAT : LATER;
    case COPIES: return owned() >= b->what ? REPEAT : LOCKED;
    case HALF: { u32 n = 0; for (u32 i = 1; i < 1087; i++) n += card_owned(i) != 0; return 100 * n >= 51 * 1086 ? REPEAT : LOCKED; }
    }
    return LATER;
}
static u32 seller(u32 kind, u32 which) {                            // of a pack of the shops -> merchant + 1 who has it now; | 8: another week
    u32 later = 0;
    for (u32 m = 0; m < UNDERGROUND; m++) for (u32 k = 0; k < economy->merchant[m].count; k++) {
        const Ware *w = &economy->merchant[m].ware[k];
        if (kind == SRC_SHOP && w->kind == W_PACK && w->list == city->shop[which].cards) return m + 1;
        if (kind == SRC_SHOP && w->kind == W_PACKS) for (u32 i = 0; i < w->count; i++) if (w->list[i] == which + 1) { if (i == modulo(week() - 1 + w->salt, w->count)) return m + 1; later = 8 | (m + 1); }
        if (kind == SRC_SHOP && w->kind == W_BOSSES && city->shop[which].boss) return m + 1;
    }
    return later;
}
static const Ware *ware_of(u32 which) { return &economy->merchant[which >> 4 & 3].ware[which & 15]; }
static u32 exclusive_left(u32 pack) {                               // is a step still to come that brings this pack?
    for (u32 i = 0; i < progress->tracks; i++) for (u32 k = pg->paid[i]; k < progress->track[i].steps; k++) if (progress->track[i].step[k].pack == pack + 1) return 1;
    for (u32 i = 0; i < progress->feats; i++) if (progress->feat[i].pack == pack + 1 && !has_feat(i)) return 1;
    return 0;
}
static const char *exclusive_by(u32 pack) {
    for (u32 i = 0; i < progress->tracks; i++) for (u32 k = 0; k < progress->track[i].steps; k++) if (progress->track[i].step[k].pack == pack + 1) return progress->track[i].name;
    for (u32 i = 0; i < progress->feats; i++) if (progress->feat[i].pack == pack + 1) return progress->feat[i].name;
    return "";
}
typedef struct { const char *what, *name, *how, *more; u16 number; u8 state; } Where;                       // what name / how [number] more
static void where(u32 n, u32 source, Where *w) {
    u32 kind = source >> 10, i = source & 1023;
    w->what = w->name = w->how = w->more = ""; w->number = 0; w->state = REPEAT;
    switch (kind) {
    case SRC_BOOSTER: { const Booster *b = &catalogue->booster[i]; w->what = "Booster Pack:"; w->name = b->name; w->how = b->how; w->state = booster_open(b); break; }
    case SRC_SHOP: {
        const Shop *s = &city->shop[i]; u32 m = seller(SRC_SHOP, i), at = (m & 7) - 1;
        w->what = "Pack:"; w->name = s->name;
        if (s->boss) { w->how = "Beat this boss:"; w->more = data->boss[s->boss - 1].name; w->state = b_->beaten >> (s->boss - 1) & 1 ? REPEAT : LOCKED; break; }
        if (m) { w->how = "Sold by"; w->more = economy->merchant[at].name; w->state = !there(at) ? LOCKED : m & 8 ? LATER : REPEAT; }
        else { w->how = "Battle City challenges"; w->state = LATER; }
        break; }
    case SRC_BOSS: { const Boss *s = &data->boss[i]; w->what = "Boss:"; w->name = s->name; w->how = "With his pack, new ones first"; w->state = b_->beaten >> i & 1 ? REPEAT : b_->pending == i + 1 ? NOW : LOCKED; break; }
    case SRC_CONVERGENCE: case SRC_MIX: case SRC_SINGLE: {
        const Ware *q = ware_of(i); const Merchant *m = &economy->merchant[i >> 4 & 3]; u32 open = there(i >> 4 & 3) && met(q->needs);
        w->what = q->kind == W_FEATURED ? "Card of the week:" : q->kind == W_SINGLE ? "Single card:" : "Pack:"; w->name = q->name ? q->name : m->name; w->how = "Price in DP:"; w->number = q->price; w->more = q->name ? m->name : "";
        w->state = !open ? LOCKED : (q->kind == W_SINGLE || q->kind == W_FEATURED) && q->list[modulo(week() - 1 + q->salt, q->count)] != n ? LATER : sold(q->once) ? LATER : REPEAT;
        break; }
    case SRC_CHALLENGE: w->what = "Challenge:"; w->name = city->challenge[i].name; w->how = "Prize of the first victory"; w->state = challenge_won(i) ? CLAIMED : NOW; break;
    case SRC_EXCLUSIVE: w->what = "Exclusive:"; w->name = progress->pack[i].name; w->how = "Reward of"; w->more = exclusive_by(i); w->state = exclusive_left(i) ? LATER : CLAIMED; break;
    case SRC_THEMED: { const ThemedDuel *d = &city->duel[i]; w->what = "Themed duel:"; w->name = d->name; w->how = themed_open(i) ? "Every victory, up to 3 copies" : "Campaign wins needed:"; w->number = themed_open(i) ? 0 : d->wins;
        w->state = !themed_open(i) ? LOCKED : themed_won(i) && copies(n) >= 3 ? CLAIMED : REPEAT; break; }
    case SRC_QUEST: { const Quest *q = &city->quest[i]; w->what = "Quest:"; w->name = q->name; w->how = quest_open(i) ? "Reward of its last duel" : "Campaign wins needed:"; w->number = quest_open(i) ? 0 : q->wins;
        w->state = !quest_open(i) ? LOCKED : quest_done(i) ? CLAIMED : NOW; break; }
    case SRC_STARTER: w->what = "Starter deck:"; w->name = catalogue->starter[i]; w->how = "Chosen when a new game begins"; w->state = CLAIMED; break;
    case SRC_HIDDEN: w->what = "Underground:"; w->name = economy->tier[3].name; w->how = "Prize of the first victory"; w->state = b_->hidden ? CLAIMED : tier_open(3) ? NOW : LOCKED; break;
    case SRC_TEST: w->what = "Limitation test:"; w->name = "any card you lack"; w->how = "Passed on its day of the calendar"; w->state = LATER; break;
    case SRC_EVENT: { const Event *e = &events->event[i]; u32 s = event_state(i), prize = event_prize(i, week()) == n; w->what = "Weekly event:"; w->name = e->name;
        w->how = s == E_LOCKED ? "Campaign wins needed:" : "Certain prize, in its turn"; w->number = s == E_LOCKED ? e->wins : 0; w->state = s == E_LOCKED ? LOCKED : prize && (s == E_AVAILABLE || s == E_RUNNING) ? NOW : LATER; break; }
    case SRC_ONCE: { const Event *e = &events->event[events->weekly + i]; u32 s = event_state(events->weekly + i); w->what = "Event:"; w->name = e->name;
        w->how = s == E_LOCKED ? "Campaign wins needed:" : "Certain prize, once"; w->number = s == E_LOCKED ? e->wins : 0; w->state = s == E_LOCKED ? LOCKED : s == E_CLAIMED ? CLAIMED : NOW; break; }
    case SRC_RIVAL: w->what = "Rival:"; w->name = "The Nameless Duelist"; w->how = "Three of 15 cards for each victory"; w->state = REPEAT; break;
    case SRC_VAGABOND: w->what = "Vagabond:"; { u32 there = i == JADEN ? jaden_here() : i < 6 || all_six(); w->name = there ? city->vagabond[i].duel.name : "? ? ?"; w->how = i == JADEN ? there ? "A pack of five for each victory" : "Convergence Summon five times" : there ? "Three cards of the deck you beat" : "Beat all six Vagabonds first"; if (i == JADEN) w->what = "City duelist:"; w->state = there ? REPEAT : LOCKED; } break;
    case SRC_MASTER: w->what = "Card Master:"; w->name = master_called(i) ? city->master[i].duel.name : "? ? ?"; { u32 once = city->master[i].how & MASTER_ONCE; w->how = !master_called(i) ? "Win often with a famous card" : once ? "Prize of the victory, once" : "Every victory, up to 3 copies"; w->state = master_done(i) ? CLAIMED : !master_called(i) ? LOCKED : once ? NOW : master_missing(i) ? REPEAT : CLAIMED; } break;
    case SRC_PASSWORD: w->what = "Password"; w->how = "The eight digits printed on the real card"; w->state = REPEAT; break;
    }
}

// ---- the lists ----

enum { ALL_, MINE, MISSING_, NEWEST_, MARKED_, THEMES_, FUSIONS, FILTERED, SECTIONS };
static const char *const SECTION[] = {"Every card", "My collection", "Missing cards", "Newest cards", "Favourites", "Themes", "Fusion and Convergence", "Search and filters"};
static const char *const HEAD[] = {"EVERY CARD", "MY COLLECTION", "MISSING CARDS", "NEWEST CARDS", "FAVOURITES", "THEMES", "FUSION AND CONVERGENCE", "FOUND"};
static const char *const OWN[] = {"all", "owned", "missing", "fewer than 3", "favourites"};
static const char *const KIND[] = {"all", "Monster", "Normal Monster", "Effect Monster", "Fusion Monster", "Ritual Monster", "Magic", "Trap"};
static const char *const ATTRIBUTES[] = {"all", "LIGHT", "DARK", "WATER", "FIRE", "EARTH", "WIND"};
static const char *const TYPE[] = {"all", "Dragon", "Zombie", "Fiend", "Pyro", "Sea Serpent", "Rock", "Machine", "Fish", "Dinosaur", "Insect", "Beast", "Beast-Warrior", "Plant", "Aqua", "Warrior", "Winged Beast", "Fairy", "Spellcaster", "Thunder",
    "Reptile", "Trap", "Magic"};
static const char *const SORT[] = {"name", "number", "ATK", "DEF", "Level"};
static const u8 LAST_VALUE[] = {4, 7, 6, 20, 12, 8, 0, SORTS - 1, 0, 0};
static u32 same(u32 a, u32 b) { if (a - 'A' < 26) a += 32; if (b - 'A' < 26) b += 32; return a == b; }
static u32 contains(const char *t, const char *word) {
    for (; *t; t++) { u32 i = 0; while (word[i] && same((u8)t[i], (u8)word[i])) i++; if (!word[i]) return 1; }
    return !*word;
}
static u32 ritual(u32 s) { return (s >> 20 & 31) < 21 && (s >> 18 & 3) == 3; }
static u32 fits_filter(u32 n) {
    const u8 *v = sh->value; u32 s = STAT(n), type = s >> 20 & 31, monster = type < 21, frame = s >> 18 & 3, c = copies(n);
    switch (v[F_OWN]) { case 1: if (!c) return 0; break; case 2: if (c) return 0; break; case 3: if (c >= 3) return 0; break; case 4: if (!favourite(n)) return 0; }
    switch (v[F_KIND]) {
    case 1: if (!monster) return 0; break;
    case 2: if (!monster || frame) return 0; break;
    case 3: if (!monster || frame != 1) return 0; break;
    case 4: if (!monster || frame != 2) return 0; break;
    case 5: if (!ritual(s)) return 0; break;
    case 6: if (type != 22) return 0; break;
    case 7: if (type != 21) return 0; break;
    }
    if ((v[F_ATTRIBUTE] || v[F_TYPE] || v[F_LEVEL] || v[F_ATK]) && !monster) return 0;
    if (v[F_ATTRIBUTE] && s >> 29 != v[F_ATTRIBUTE]) return 0;
    if (v[F_TYPE] && type != v[F_TYPE]) return 0;
    if (v[F_LEVEL] && (s >> 25 & 15) != v[F_LEVEL]) return 0;
    if (v[F_ATK] && (s >> 9 & 511) < 50u * v[F_ATK]) return 0;
    return contains(economy->card[n], sh->word);
}
static u32 rank_of(u32 n) {                                         // the higher, the earlier
    if (sh->value[F_SORT] == SORT_NUMBER) return LAST_CARD - n;
    u32 s = STAT(n), monster = (s >> 20 & 31) < 21;
    return !monster ? 0 : sh->value[F_SORT] == SORT_ATK ? 1 + (s >> 9 & 511) : sh->value[F_SORT] == SORT_DEF ? 1 + (s & 511) : 1 + (s >> 25 & 15);
}
static void list_cards(void) {
    u16 *l = sh->list; u32 n = 0, section = sh->section, sort = section == FILTERED ? sh->value[F_SORT] : section == NEWEST_ || section == THEMES_ ? SORT_NUMBER : SORT_NAME;
    if (section == NEWEST_) { const Owned *o = &sh->own; for (u32 i = 0; i < NEWEST && i < o->news; i++) l[n++] = o->newest[modulo(o->news - 1 - i, NEWEST)].card; }
    else if (section == THEMES_) for (const u16 *c = catalogue->theme[sh->theme].cards; *c; c++) l[n++] = *c;
    else for (u32 i = 0; i < catalogue->cards; i++) {
        u32 c = catalogue->order[i];
        if (section == MINE ? card_owned(c) : section == MISSING_ ? !card_owned(c) : section == MARKED_ ? favourite(c) : section == FUSIONS ? (STAT(c) >> 20 & 31) < 21 && (STAT(c) >> 18 & 3) == 2 : section == FILTERED ? fits_filter(c) : 1) l[n++] = c;
    }
    if (sort != SORT_NAME && section == FILTERED) for (u32 gap = 364; gap; gap = gap == 1 ? 0 : __aeabi_uidiv(gap, 3))                // Shell's sort; equal ones stay near the order of their names
        for (u32 i = gap; i < n; i++) { u32 c = l[i], r = rank_of(c), k = i; for (; k >= gap && rank_of(l[k - gap]) < r; k -= gap) l[k] = l[k - gap]; l[k] = c; }
    sh->listed = n;
}
static u32 found(void) { u32 n = 0; for (u32 i = 0; i < catalogue->cards; i++) n += fits_filter(catalogue->order[i]); return n; }

// ---- the pages ----

static void art(u32 on) {                                           // the big picture lies on a layer of its own, behind ours: 72 x 80 pixels in 64 colours at 8, 16
    if (!on) { REG(0) = 0x0100; REG(0x50) = 0xE1; return; }
    const u8 *p = (const u8 *)0x09400000 + 4320 * sh->card; volatile u16 *t = (volatile u16 *)0x06008000, *map = (volatile u16 *)0x0600F000;
    if (sh->art != 1) { for (u32 i = 0; i < 0x400; i++) map[i] = 0; for (u32 y = 0; y < 10; y++) for (u32 x = 0; x < 9; x++) map[32 * (y + 2) + x + 1] = 9 * y + x + 1; }
    for (u32 i = 0; i < 32; i++) t[i] = 0;
    t += 32;
    for (u32 i = 0; i < 4320; i += 3) {                             // three bytes, four pixels
        u32 v = p[i] | p[i + 1] << 8 | p[i + 2] << 16;
        *t++ = (64 + (v & 63)) | (64 + (v >> 6 & 63)) << 8; *t++ = (64 + (v >> 12 & 63)) | (64 + (v >> 18)) << 8;
    }
    for (u32 i = 0; i < 64; i++) ((volatile u16 *)0x05000000)[64 + i] = ((const u16 *)(0x08C01E00 + 128 * sh->card))[i];
    REG(0x0A) = 0x1E89; REG(0x14) = REG(0x16) = 0; REG(0x50) = 0xE3; REG(0) = 0x0300;
    sh->art = 1;
}
static u32 word_width(const char *t) { u32 w = 0; for (; *t && *t != ' '; t++) w += letter(0, 0, 0, (u8)*t); return w; }
static const char *card_page(const char *t, u32 c) {               // beside the picture, and below it -> what did not fit. c 0: only measure
    u32 y = 53, left = 88, x = left;
    while (*t) {
        u32 w = word_width(t);
        if (x + w > 234) { y += 9; if (y >= 98) left = 8; x = left; if (y > 134) break; }
        for (; *t && *t != ' '; t++) x += letter(x, y, c, (u8)*t);
        while (*t == ' ') t++, x += 3;
    }
    return t;
}
static u32 card_text(u32 n) {                                      // few are longer than one page: R shows the rest
    const char *t = (const char *)0x0889C47C + catalogue->text[n];
    for (u32 i = 0; i < sh->top; i++) t = card_page(t, 0);
    if (!*t) sh->top = 0, t = (const char *)0x0889C47C + catalogue->text[n];
    t = card_page(t, WHITE);
    return *t || sh->top;
}
static u32 colour_of(u32 n) { u32 t = STAT(n) >> 20 & 31; return t == 22 ? GREEN : t == 21 ? RED : (STAT(n) >> 18 & 3) == 2 ? BLUE : WHITE; }
static u32 line_of_stats(u32 x, u32 y, u32 n) {
    u32 s = STAT(n), type = s >> 20 & 31;
    if (type > 20) return text(x, y, colour_of(n), type == 22 ? "Magic Card" : "Trap Card");
    if (s >> 29 && s >> 29 < 7) x = text(x, y, GREY, ATTRIBUTES[s >> 29]) + 4;
    x = text(x, y, GREY, type == 20 && n >= SLIFER ? "Divine-Beast" : TYPE[type]) + 4;
    x = text(x, y, GREY, "Lv"); return number(x + 1, y, GREY, s >> 25 & 15);
}
static void draw_cards_of(void) {
    u32 here = sh->line, all = sh->listed, top = here < 8 || all <= 10 ? 0 : here + 2 > all ? all - 10 : here - 8, x;
    title(sh->section == THEMES_ ? catalogue->theme[sh->theme].name : HEAD[sh->section]); { u32 have_ = 0; for (u32 i = 0; i < all; i++) have_ += card_owned(sh->list[i]) != 0; part(180, 2, WHITE, have_, all); }
    frame(4, 15, 232, 115); frame(4, 133, 232, 13);
    if (!all) { text(18, 60, GREY, sh->section == NEWEST_ ? "New cards will be listed here." : sh->section == MARKED_ ? "Mark a card with SELECT." : "No card fits."); help("B Back"); return; }
    for (u32 i = top; i < all && i < top + 10; i++) {
        u32 y = 19 + 11 * (i - top), n = sh->list[i], c = copies(n);
        if (i == here) text(8, y, YELLOW, ">");
        text(18, y, i == here ? YELLOW : c ? colour_of(n) : GREY, economy->card[n]);
        if (favourite(n)) text(208, y, YELLOW, "*");
        if (c) { x = text(217, y, WHITE, "x"); number(x, y, WHITE, c > 99 ? 99 : c); }
    }
    u32 n = sh->list[here];
    x = line_of_stats(10, 136, n);
    if ((STAT(n) >> 20 & 31) < 21) { x = text(134, 136, GREY, "ATK"); number(x + 2, 136, WHITE, (STAT(n) >> 9 & 511) * 10); x = text(186, 136, GREY, "DEF"); number(x + 2, 136, WHITE, (STAT(n) & 511) * 10); }
    help("A Card   SELECT Mark   L R Page   B Back");
}
static void draw_card(void) {
    u32 n = sh->card, s = STAT(n), c = copies(n), x;
    title(economy->card[n]); if (favourite(n)) text(228, 2, YELLOW, "*");
    frame(4, 13, 232, 134); fill(8, 16, 72, 80, NONE);
    line_of_stats(88, 18, n);
    if ((s >> 20 & 31) < 21) { x = text(88, 29, GREY, "ATK"); x = number(x + 2, 29, WHITE, (s >> 9 & 511) * 10); x = text(x + 6, 29, GREY, "DEF"); number(x + 2, 29, WHITE, (s & 511) * 10); }
    x = text(88, 39, GREY, "You own"); number(x + 3, 39, c ? GREEN : RED, c);
    if (c > (TRUNK(n) & 1023)) { x = text(152, 39, GREY, "in decks"); number(x + 3, 39, WHITE, c - (TRUNK(n) & 1023)); }
    help(card_text(n) ? "A Where from   < > Next   R More text   B" : "A Where from   < > Next   SELECT Mark   B");
}
static u32 seen_before(u32 n) { for (u32 i = 0; i < NEWEST && i < sh->own.news; i++) if (sh->own.newest[i].card == n) return sh->own.newest[i].day + 1; return 0; }
static void draw_where(void) {
    u32 all = sh->sources, here = room->cursor, top = here < 4 || all <= 5 ? 0 : here + 2 > all ? all - 5 : here - 3, x;
    title(economy->card[sh->card]); x = text(180, 2, GREY, "own"); number(x + 3, 2, WHITE, copies(sh->card));
    frame(4, 15, 232, 118);
    if (!all) text(12, 24, GREY, "No verified source.");
    for (u32 i = top; i < all && i < top + 5; i++) {
        Where w; u32 y = 19 + 23 * (i - top); where(sh->card, sh->source[i], &w);
        if (i == here) text(8, y, YELLOW, ">");
        x = text(16, y, GREY, w.what); x = text(x + 4, y, i == here ? YELLOW : WHITE, w.name); text_right(231, x > 198 ? y + 10 : y, SHADES[w.state], STATE[w.state]);
        x = text(24, y + 10, GREY, w.how); if (w.number) x = number(x + 4, y + 10, WHITE, w.number); text(x + 4, y + 10, GREY, w.more);
    }
    if (top) text(228, 9, GREY, "^");
    if (top + 5 < all) text(228, 135, GREY, "v");
    u32 day = seen_before(sh->card);
    if (day) { x = text(8, 137, GREY, "First owned in week"); x = number(x + 3, 137, WHITE, __aeabi_uidiv(day - 1, 7) + 1); text(x + 3, 137, GREY, DAY[modulo(day - 1, 7)]); }
    help("B Back to the card");
}
static void draw_sections(void) {
    u32 x;
    title("CARD CATALOGUE"); part(180, 2, WHITE, room->different, catalogue->cards);
    frame(4, 15, 232, 107); frame(4, 125, 232, 21);
    for (u32 i = 0; i < SECTIONS; i++) { u32 y = 20 + 12 * i, c = i == room->cursor ? YELLOW : WHITE; if (c == YELLOW) text(8, y, YELLOW, ">"); text(18, y, c, SECTION[i]); }
    number(196, 20, GREY, catalogue->cards); number(196, 32, GREY, room->different); number(196, 44, GREY, catalogue->cards - room->different);
    number(196, 56, GREY, sh->own.news < NEWEST ? sh->own.news : NEWEST); u32 n = 0; for (u32 i = 1; i <= LAST_CARD; i++) n += favourite(i); number(196, 68, GREY, n); number(196, 80, GREY, catalogue->themes);
    x = text(10, 126, GREY, "Grey cards are missing."); text(10, 136, GREY, "A card's page tells where it can be had.");
    (void)x; help("A Choose     B Back");
}
static void draw_themes(void) {
    u32 here = room->cursor, all = catalogue->themes, top = here < 9 || all <= 11 ? 0 : here + 2 > all ? all - 11 : here - 9;
    title("THEMES"); frame(4, 15, 232, 131);
    for (u32 i = top; i < all && i < top + 11; i++) {
        const Theme *t = &catalogue->theme[i]; u32 y = 20 + 11 * (i - top), h = have(t->cards), l = length(t->cards);
        if (i == here) text(8, y, YELLOW, ">");
        text(18, y, i == here ? YELLOW : h == l ? WHITE : GREY, t->name); part(190, y, h == l ? GREEN : GREY, h, l);
    }
    if (top) text(228, 16, GREY, "^");
    if (top + 11 < all) text(228, 136, GREY, "v");
    help("A Its cards     B Back");
}
static void draw_filters(void) {
    static const char *const NAME_[] = {"Show", "Card", "Attribute", "Type", "Level", "ATK at least", "Name contains", "Sorted by", "Clear all", "Show the cards"};
    title("SEARCH AND FILTERS"); frame(4, 15, 232, 131);
    for (u32 i = 0; i < FILTERS; i++) {
        u32 y = 21 + 12 * i, at = i == room->cursor, v = sh->value[i], x = 120, c = v ? GREEN : GREY;
        if (at) text(8, y, YELLOW, ">");
        text(18, y, at ? YELLOW : WHITE, NAME_[i]);
        if (at && LAST_VALUE[i]) { text(108, y, YELLOW, "<"); text(226, y, YELLOW, ">"); }
        switch (i) {
        case F_OWN: text(x, y, c, OWN[v]); break;
        case F_KIND: text(x, y, c, KIND[v]); break;
        case F_ATTRIBUTE: text(x, y, c, ATTRIBUTES[v]); break;
        case F_TYPE: text(x, y, c, TYPE[v]); break;
        case F_LEVEL: if (v) number(x, y, c, v); else text(x, y, c, "all"); break;
        case F_ATK: if (v) number(x, y, c, 500 * v); else text(x, y, c, "all"); break;
        case F_WORD: text(x, y, *sh->word ? GREEN : GREY, *sh->word ? sh->word : "anything"); break;
        case F_SORT: text(x, y, c, SORT[v]); break;
        case F_SHOW: number(x, y, WHITE, found()); break;
        }
    }
    help("< > Change     A Choose     B Back");
}
static void draw_word(void) {
    title("SEARCH FOR A NAME"); frame(20, 22, 200, 18); frame(20, 46, 200, 84);
    u32 x = text(28, 27, YELLOW, sh->word); text(x + 1, 27, GREY, "_"); x = text(150, 27, GREY, "cards:"); number(x + 4, 27, WHITE, found());
    for (u32 y = 0; y < 5; y++) for (u32 i = 0; i < 13; i++) {
        u32 at = y == sh->y && i == sh->x;
        if (at) fill(29 + 14 * i, 52 + 15 * y, 13, 13, YELLOW);
        letter(32 + 14 * i, 55 + 15 * y, at ? DARK : WHITE, LETTERS[y][i]);
    }
    help("A Add  B Delete  R Space  START Done");
}
static void draw_catalogue(void) {
    if (room->page != P_CARD && sh->art == 1) { art(0); sh->art = 0; }
    switch (room->page) {
    case P_CATALOGUE: draw_sections(); break;
    case P_THEMES: draw_themes(); break;
    case P_FILTERS: draw_filters(); break;
    case P_WORD: draw_word(); break;
    case P_CARDS: draw_cards_of(); break;
    case P_WHERE: draw_where(); break;
    case P_CARD: draw_card();
    }
}

// ---- the keys ----

static void turn_to(u32 page, u32 cursor) { room->page = page; room->cursor = cursor; room->dirty = 1; }
static void list_now(void) { list_cards(); sh->at = 0; sh->line = 0; turn_to(P_CARDS, 0); }
static void show_card(void) { sh->top = 0; sh->card = sh->list[sh->line]; if (room->page != P_CARD) turn_to(P_CARD, 0); room->dirty = 1; art(1); }
static void mark_card(u32 n) { sh->own.marked[n >> 3] ^= 1 << (n & 7); owned_store(); sound(1); room->dirty = 1; }
static void word_keys(u32 k) {
    u32 n = name_length(sh->word); char add = 0;
    room->dirty = 1;
    if (k & LEFT) sh->x = sh->x ? sh->x - 1 : 12; else if (k & RIGHT) sh->x = sh->x < 12 ? sh->x + 1 : 0;
    else if (k & UP) sh->y = sh->y ? sh->y - 1 : 4; else if (k & DOWN) sh->y = sh->y < 4 ? sh->y + 1 : 0;
    else if (k & A) add = LETTERS[sh->y][sh->x]; else if (k & (R_KEY | L)) add = ' ';
    else if (k & B && n) { sh->word[n - 1] = 0; sound(2); return; }
    else if (k & (START | B)) { sound(1); turn_to(P_FILTERS, *sh->word ? F_SHOW : F_WORD); return; }
    if (!add) { sound(0); return; }
    if (n < sizeof sh->word - 1 && (add != ' ' || n)) sh->word[n] = add, sh->word[n + 1] = 0, sound(1); else sound(3);
}
static u32 moved(u32 k, u32 all, u32 page) {                        // the cursor -> 1
    u32 c = room->page == P_CARDS ? sh->line : room->cursor;            // that list is too long for the cursor
    if (!all) return 0;
    if (k & UP) c = c ? c - 1 : all - 1; else if (k & DOWN) c = c + 1 < all ? c + 1 : 0;
    else if (k & (LEFT | L)) c = c > page ? c - page : 0; else if (k & (RIGHT | R_KEY)) c = c + page < all ? c + page : all - 1;
    else return 0;
    if (room->page == P_CARDS) sh->line = c; else room->cursor = c;
    sound(0); room->dirty = 1;
    return 1;
}
static void catalogue_keys(u32 k) {
    u32 c = room->cursor;
    switch (room->page) {
    case P_WORD: word_keys(k); return;
    case P_CATALOGUE:
        if (k & B) { sound(2); room->leave = DO_BACK; return; }
        if (k & (UP | DOWN)) { moved(k, SECTIONS, 1); return; }
        if (!(k & A)) return;
        sound(1); sh->section = c;
        if (c == THEMES_) turn_to(P_THEMES, 0); else if (c == FILTERED) turn_to(P_FILTERS, 0); else list_now();
        return;
    case P_THEMES:
        if (k & B) { sound(2); turn_to(P_CATALOGUE, THEMES_); return; }
        if (moved(k, catalogue->themes, 8) || !(k & A)) return;
        sound(1); sh->theme = c; list_now(); return;
    case P_FILTERS:
        if (k & B) { sound(2); turn_to(P_CATALOGUE, FILTERED); return; }
        if (k & (UP | DOWN)) { moved(k, FILTERS, 1); return; }
        if (k & (LEFT | RIGHT) && LAST_VALUE[c]) { u8 *v = &sh->value[c]; *v = k & LEFT ? (*v ? *v - 1 : LAST_VALUE[c]) : *v < LAST_VALUE[c] ? *v + 1 : 0; sound(0); room->dirty = 1; return; }
        if (!(k & A)) return;
        if (c == F_CLEAR) { memset(sh->value, 0, sizeof sh->value); *sh->word = 0; sound(1); room->dirty = 1; }
        else if (c == F_WORD) { sound(1); turn_to(P_WORD, 0); }
        else { sound(1); list_now(); }
        return;
    case P_CARDS:
        if (k & B) { sound(2); if (sh->section == THEMES_) turn_to(P_THEMES, sh->theme); else if (sh->section == FILTERED) turn_to(P_FILTERS, F_SHOW); else turn_to(P_CATALOGUE, sh->section); return; }
        if (moved(k, sh->listed, 10) || !sh->listed) return;
        if (k & SELECT) mark_card(sh->list[sh->line]);
        else if (k & A) { sound(1); show_card(); }
        return;
    case P_CARD:
        if (k & B) { sound(2); turn_to(P_CARDS, 0); return; }
        if (k & (L | R_KEY)) { sh->top++; sound(0); room->dirty = 1; return; }              // around, card_text() sees to that
        if (k & (LEFT | UP)) { sh->line = sh->line ? sh->line - 1 : sh->listed - 1; sound(0); show_card(); return; }
        if (k & (RIGHT | DOWN)) { sh->line = sh->line + 1 < sh->listed ? sh->line + 1 : 0; sound(0); show_card(); return; }
        if (k & SELECT) mark_card(sh->card);
        else if (k & A) {
            sound(1); sh->sources = 0;
            for (u32 i = catalogue->first[sh->card]; i < catalogue->first[sh->card + 1] && sh->sources < 48; i++) sh->source[sh->sources++] = catalogue->source[i];
            turn_to(P_WHERE, 0);
        }
        return;
    case P_WHERE:
        if (k & B) { sound(2); turn_to(P_CARD, 0); art(1); return; }
        moved(k, sh->sources, 5);
    }
}
static void catalogue_begin(void) {                                 // when the page opens; the filters of the last time stay as they were
    if (sh->stamp != 0x54414357) { memset(sh, 0, sizeof *sh); sh->stamp = 0x54414357; }
    sh->art = 0; owned_load();
}

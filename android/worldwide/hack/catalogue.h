// The card catalogue, where every card comes from, and what the save remembers of the collection. ../sources.py lays down `Catalogue`.

enum { SRC_BOOSTER, SRC_SHOP, SRC_BOSS, SRC_CONVERGENCE, SRC_SINGLE, SRC_CHALLENGE, SRC_EXCLUSIVE, SRC_THEMED, SRC_QUEST, SRC_STARTER, SRC_HIDDEN, SRC_MIX, SRC_TEST, SRC_PASSWORD, SRC_EVENT, SRC_ONCE, SRC_MASTER, SRC_RIVAL, SRC_VAGABOND, SRC_KINDS };
typedef struct { u8 type; u8 rule; u16 what; const char *name, *how; } Booster;                    // one of the game's own packs; type: its number there; rule, what: when it can be had
enum { ALWAYS, OWNS, POINTS_, EVERYBODY, EVERYBODY_10, SATURDAYS, SPECIAL_10, IN_A_ROW, ON_MONDAY, COPIES, HALF, BY_CHANCE };
typedef struct { const char *name; const u16 *cards; } Theme;
struct Catalogue {
    const u16 *source, *first;                                      // source: kind << 10 | which; first[n]: place of card n's sources, up to first[n + 1]
    const Booster *booster; const Theme *theme; const u32 *text;    // text: offsets of the game's own table (added_cards.py)
    const char *const *starter; const u16 *order;                   // order: every card by its name
    u8 boosters, themes, spare[2]; u16 cards, spare_2;               // cards: how many can be owned, that is all but the tokens
};
#define catalogue (city->catalogue)

// Of the collection, in the save: what was ever owned, the marked cards, the newest ones. Nothing is paid by it, so it may be one step behind.
#define COLLECTION_AT(copy) (0x0E005200 + 0x200 * (copy))
#define COLLECTION_MARK 0x4C4F4357                                  // "WCOL"
#define NEWEST 40
typedef struct {
    u32 mark, counter; u16 version, news;                           // news: how many cards were ever put into `newest`
    u8 seen[148], marked[148];                                      // one bit for each card
    struct { u16 card, day; } newest[NEWEST];                       // number n lies at n % NEWEST
    u8 later[40];
    u32 sum;
} Owned;
_Static_assert(sizeof(Owned) == 512, "size");

enum { SORT_NAME, SORT_NUMBER, SORT_ATK, SORT_DEF, SORT_LEVEL, SORTS };
enum { F_OWN, F_KIND, F_ATTRIBUTE, F_TYPE, F_LEVEL, F_ATK, F_WORD, F_SORT, F_CLEAR, F_SHOW, FILTERS };
#define MOST_LISTED 1280
typedef struct {
    Owned own;
    u16 list[MOST_LISTED], source[48];
    u16 listed, card, sources; u8 value[FILTERS];                   // value: of each filter, 0 = all
    char word[13]; u8 section, at, x, y, top, theme, art;           // section: which list; at: the line of it that was looked at
    u16 line; u32 stamp;
} Shown;
#define sh ((Shown *)0x0202B600)                                    // free: audit/WE_COLLECTION_AI_EVENTS.md
_Static_assert(sizeof(Shown) <= 0x1E00, "wwe.c's More is behind it");

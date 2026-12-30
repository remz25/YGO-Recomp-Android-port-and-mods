// The player's lifetime progress: ../progress.toml, laid down by make_wwe.py. It has a block of its own in the save, behind the first one.

enum { C_SPELLS, C_TRAPS, C_SUMMONS, C_TRIBUTES, C_FUSIONS, C_ATTACKS, C_DUELS, C_WINS, C_SPECIALS, C_RITUALS, C_FLIPS, C_GIVEN_UP, C_STRONG, C_TOURNAMENTS, C_DESTROYED, C_CONVERGED, COUNTS = 16 };
enum { XP_DUEL, XP_WIN, XP_STRONG, XP_CHALLENGE, XP_MAJOR, XP_TOURNAMENT, XP_BOSS, XP_QUEST, XPS };
// A track is anything with rising steps that pay once: a ladder, the level, a part of the collection.
enum { T_COUNT, T_LEVEL, T_UNIQUE, T_ATTRIBUTE, T_TYPE, T_SET };
typedef struct { u16 at, dp, pack; } Step;                          // pack: + 1
typedef struct { const char *name; const Step *step; const u16 *cards; u8 steps, kind, what, spare; } Track;
enum { BRONZE, SILVER, GOLD, HIDDEN };
typedef struct { const char *name, *text; u16 dp; u8 tier, pack; } Feat;
enum { BY_LEVEL, BY_COUNT, BY_CHAMPION, BY_TOURNAMENTS, BY_DRAGONS, BY_BOSSES, BY_PHARAOH, BY_UNIQUE, BY_ATTRIBUTES, BY_TYPES, BY_MASTER, BY_RIVAL, BY_VAGABOND };
typedef struct { const char *name, *text; u16 need; u8 by, what; } Title;
typedef struct { const char *name; const u16 *cards; u8 look, spare[3]; } Exclusive;
struct Progression {
    const Track *track; const Feat *feat; const Title *title; const Exclusive *pack;
    const u8 *pool, *common;                                        // one bit for each card number: can be won; common
    u8 tracks, ladders, feats, titles, packs, strength; u16 duel;   // the ladders come first
    u16 xp[XPS]; u16 first, more;
};
#define TRACKS 64
#define TOP_LEVEL 100

#define PROGRESS_AT(copy) (0x0E002400 + 0x200 * (copy))
#define PROGRESS_MARK 0x47504757                                    // "WGPG"
#define QUEUE 64
typedef struct {
    u32 mark, counter; u16 version, promised_day;                   // the higher one of the two copies counts
    u16 promised[COUNTS]; u32 promised_feats;                       // of duels on the game's own days: they count once the game has saved that promised_day has come
    u32 total[COUNTS];
    u32 earned, milestones;                                         // DP: all that this block ever brought (the first block's `taken` says how many of them were handed over), without the 20 for each duel
    u32 met, xp;                                                    // met: one bit for each duelist met in a finished duel
    u32 feats, feats_told, titles, titles_told;                     // one bit for each
    u8 paid[TRACKS], told[TRACKS];                                  // steps of each track: paid, shown to the player
    u16 packs; u8 title, bosses, champion, quests, challenges, quiet;       // packs: ever queued (the first block: `packs_taken`); title: worn, + 1; bosses ... challenges: how many of them have brought XP
    u8 queue[QUEUE];                                                // pack number n lies at n % QUEUE
    u32 task_from[3]; u16 task_week; u8 tasks, spare_3; u16 tasks_ever, spare_4;                   // events.c: the counters when that week began; one bit for each task done
    u8 card_wins[8], card_promised[8];                              // masters.c: duels won with that card; promised: as above
    u32 feats_2, feats_2_told;                                      // the feats behind the first 32
    u8 later[120];                                                  // 0
    u32 sum;
} Progress;
_Static_assert(sizeof(Progress) == 512, "size");
#define pg ((Progress *)0x0202DA00)                                 // free there: added_cards.py's lists end at 0x0202B600, gods.c begins at 0x0202DF00

typedef struct {                                                    // the duel that runs, and those before it in the same match
    u32 mark; u16 now[COUNTS], match[COUNTS]; u8 live, gave_up, tributed, lost;                 // lost: Life Points
    u32 feats;                                                      // done in this match
    u32 battle; u16 low, hitter; u8 many, deck, played, spare; u8 card_wins[8];           // battle: damage by battle; low: fewest Life Points; hitter: the monster that dealt it; many: not the only one; deck: what it fits, bits below; played: which of the Card Masters' cards; card_wins: in this match
} Counting;
#define cd ((volatile Counting *)0x0202DC00)
#define COUNTING 0x4E554F43
enum { PURE = 1, HORDE = 2, COMMONS = 4, ELEMENT = 8, TRIBE = 16 };
typedef struct { u16 unique, attribute[8], type[24]; } Held;        // different cards in the game's save
#define held ((volatile Held *)0x0202DD00)
static u32 has_feat(u32 i) { return (i < 32 ? pg->feats : pg->feats_2) >> (i & 31) & 1; }

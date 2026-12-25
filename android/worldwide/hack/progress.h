// The player's lifetime progress: ../progress.toml, laid down by make_wwe.py. It has a block of its own in the save, behind the first one.

enum { C_SPELLS, C_TRAPS, C_SUMMONS, C_TRIBUTES, C_FUSIONS, C_ATTACKS, C_DUELS, C_WINS, C_SPECIALS, C_RITUALS, C_FLIPS, C_GIVEN_UP, COUNTS = 16 };
typedef struct { const char *name; const u16 (*step)[2]; u8 steps, count, spare[2]; } Ladder;          // step: total, DP
struct Progression { const Ladder *ladder; u8 ladders, spare; u16 duel; };
#define LADDERS 16

#define PROGRESS_AT(copy) (0x0E002400 + 0x200 * (copy))
#define PROGRESS_MARK 0x47504757                                    // "WGPG"
typedef struct {
    u32 mark, counter; u16 version, promised_day;                   // the higher one of the two copies counts
    u16 promised[COUNTS];                                           // of duels on the game's own days: they count once the game has saved that promised_day has come
    u32 total[COUNTS];
    u32 earned, milestones;                                         // DP: all that this block ever brought (the first block's `taken` says how many of them were handed over), from milestones alone
    u32 met;                                                        // one bit for each duelist that was met in a finished duel
    u8 paid[LADDERS], told[LADDERS];                                // steps of each ladder: paid, shown to the player
    u8 later[512 - 156];                                            // 0
    u32 sum;
} Progress;
_Static_assert(sizeof(Progress) == 512, "size");
#define pg ((Progress *)0x0202DA00)                                 // free there: added_cards.py's lists end at 0x0202B600, gods.c begins at 0x0202DF00

typedef struct { u32 mark; u16 now[COUNTS], match[COUNTS]; u8 live, gave_up, tributed, duels; } Counting;                 // the duel that runs, and those before it in the same match
#define cd ((volatile Counting *)0x0202DC00)
#define COUNTING 0x4E554F43

// Events, weekly tasks and boss trials: ../events.toml, laid down by make_wwe.py. What the save remembers of them.

typedef struct { u8 duelist, deck; u16 you, foe, start; const u16 *cards; } Bout;                                              // deck: list of the game, for the music; cards: another deck than that list, or 0
typedef struct {
    const char *name, *text; const Bout *bout; const u16 *prize;    // prize: card numbers, 0 ends
    u16 wins, dp; u8 bouts, weekly, knockout, rule, what, pack, field, once;                                                   // weekly: 1 + rest of the week by 4, 0: once; field: boss + 1; once: its bit
} Event;
typedef struct { const char *text; u16 you, foe, dp; u8 rule, what; } Trial;                                                   // by boss
typedef struct { const char *text; u16 need, dp; u8 count, part, spare[2]; } Task;
struct Events { const Event *event; const Trial *trial; const Task *task; u8 all, weekly, once, tasks; u16 begins, spare; };                // the weekly ones come first
#define events (city->events)

// Behind the first block, in the same place of the save and written just before it: whichever of the two copies counts, this belongs to it.
#define MORE_MARK 0x524F4D57                                        // "WMOR"
typedef struct {
    u32 mark, counter;                                              // counter: that of the block it was written with
    u32 challenges, trials;                                         // challenges: from number 16 on; one bit for each
    u16 week; u8 stage, state;                                      // of the weekly event: duels won; W_...
    u8 once, told, once_stage[8]; u16 cleared;                      // once: won; told: was announced; cleared: weekly events won
    u8 week_told, week_was_told;                                    // the same of the weekly ones as a whole
    u8 masters, masters_told;                                       // masters.c: one bit for each: won, was announced
    u8 finals, spare; u16 more[3]; u32 rival_at; u8 rival, rival_deck, won[7], lost[7], hero_won, hero_lost, hero_told, later[41];                    // won, lost: vagabonds.c, by number; hero_...: Jaden, who came later, there too; rival.c: duels finished when he was last met, stages won; masters.c: finals: the semi-final is won; more: the rest of a reward of more than five cards (reward_from MANY)
    u32 sum;
} More;
_Static_assert(sizeof(More) == 112, "the block has 144 of 256 bytes");
enum { W_OPEN, W_WON, W_LOST };
#define mo ((More *)0x0202D400)                                   // free: catalogue.h ends before it, recipes.c begins at 0x0202D600

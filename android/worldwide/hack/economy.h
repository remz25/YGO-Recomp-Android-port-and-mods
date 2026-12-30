// Duelist Points, merchants, Underground Duels: economy.toml, laid down by make_wwe.py.

enum { DP_WIN, DP_STRONG, DP_MAJOR, DP_GHOUL, DP_RAID, DP_TEST, DP_MATCH, DP_SATURDAY, DP_CUP, DP_CHAMPIONSHIP_MATCH, DP_TITLE, DP_BOSS_FIRST, DP_BOSS_AGAIN, DP_FRIEND, DP_LADDER, DP_LADDER_DONE,
       DP_CHALLENGE_FIRST, DP_CHALLENGE_AGAIN, DP_COLLECTION, DP_OLD_POINT };
enum { W_PACK, W_PACKS, W_SINGLE, W_CONVERGENCE, W_FEATURED, W_BOSSES };
enum { NEEDS_NOTHING, NEEDS_TITLE, NEEDS_UNDERGROUND, NEEDS_BOSS };
typedef struct { u8 kind, once, needs, salt; u16 price, count; const u16 *list; const char *name; } Ware;                 // list: cards; W_PACKS: places in city->shop + 1
typedef struct { const char *name, *says; const Ware *ware; u8 count, letter, colour, needs; } Merchant;
typedef struct { const char *name; u16 stake; u8 count, spare; u8 who[8], deck[8]; } Tier;
#define PLACES 14
#define UNDERGROUND 4                                               // behind the four merchants, in `week` and `merchant`
struct Economy {
    u16 dp[20]; u8 kind[24];                                        // kind: of a duelist: DP_WIN, DP_STRONG, DP_MAJOR
    const char *const *place; const u8 (*week)[5]; const Merchant *merchant; const Tier *tier; const void *field; const u16 *rest, *common; const char (*card)[64];
    u8 weeks, tiers, hidden_after, spare; u16 hidden_prize, spare_2;
    u8 spot[PLACES][2];                                             // right one of the two marks of a place on the map
};
#define economy (city->economy)
// ../quests.toml. say, won, lost, opens, ever: numbers of our dialogues; cards: the opponent's deck, 0 = only somebody to speak to
typedef struct Stage { u8 place, duelist, deck, spare; u16 say, won, lost, spare_2; const char *who, *goal[2]; const u16 *cards; } Stage;
typedef struct Quest { const char *name; const Stage *stage; u16 wins, card, opens, ever; u8 stages, spare[3]; } Quest;
// ../themed.toml. text, prize: lines of the page; cards: the deck; reward: card numbers, 0 ends
typedef struct ThemedDuel { const char *name, *text, *prize; const u16 *cards, *reward; u16 say, won, lost; u8 duelist, deck, wins, spare[3]; } ThemedDuel;
typedef struct Vagabond { ThemedDuel duel; const u16 *face; u16 again, look; const u16 *pool; u32 opens; } Vagabond;                 // ../vagabonds.toml. face: for the map; again, opens: dialogues; pool: the pack after a victory, look: how it looks: Jaden's only
// ../pharaoh.toml. pack: five card numbers; the rest: dialogues
// ../masters.toml. card: its numbers, 0 ends, then those that count as well, 0 ends; need: victories with it; how: MASTER_ bits; before: a competition, the duel that comes first, or 0
enum { MASTER_DECK = 1, MASTER_TAKES = 2, MASTER_ONCE = 4, MASTER_ANY = 8, MASTER_RISES = 16, MASTER_SHADOW = 32 };        // RISES: the card is shown before the duel; it counts when it is in the deck; who loses, loses the card; after the victory it is over
typedef struct Master { ThemedDuel duel; const ThemedDuel *before; const char *name; const u16 *card; u16 opens; u8 need, how; } Master;
typedef struct Pharaoh { const ThemedDuel *trial; const u16 *pack; u16 opens, draw, interrupted, ending; u8 place, look, spare[2]; } Pharaoh;
static void balance(void);
static u32 wares(void);
static u32 economy_choice(void);
static void pay_dp(u32 what);

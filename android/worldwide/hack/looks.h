// The duel mats and card backs of ../looks.toml, laid here by ../looks.py. For wwe.c and pictures.c.
enum { FROM_RANK, FROM_PHARAOH, FROM_MASTER, FROM_QUEST, FROM_THEMED, FROM_TITLE, FROM_LADDER, FROM_RIVAL };
typedef struct { const u8 *picture; const char *name, *how; u16 by, what; } Mat;        // picture: as the game's own backgrounds: 16 colours at 8, 4 x 4 tiles at 0x30
typedef struct { u16 colour[16]; const u32 *tiles; const char *name, *how; u16 by, what; } Back;     // tiles: 5 x 16: upright, two turning, lying, the deck; 0: the game's own
typedef struct { u32 mats, backs; Mat mat[16]; Back back[22]; } Looks;
#define looks ((const Looks *)0x08DA0000)
enum { FIRST_MAT = 64 };                                            // Block.mat: 0 the game's, 1 to 16 a boss's field, from here on ours
#define OWN_BACK ((const u32 *)0x089AF6D4)
#define OWN_DECK (OWN_BACK + 8 * 448)

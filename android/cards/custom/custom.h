// The game's side: addresses are the European ROM's.
#pragma once
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;

void scene(void), scene_back(void), scene_text(void), scene_end(void);
u32 fade_in(u32 speed), fade_out(u32 speed);                    // 16 bits, not 0 when done
void sheet(u32 columns, u32 rows, u32 right, u32 bottom);       // clears the sheet for texts
u32 text(u32 x, u32 y, u32 style, const char *t);
void sheet_show(u32 to, u32 flags);
void sound(u32 which);                                          // 0 move, 1 yes, 2 back, 3 no
u32 switch_mode(u32 mode), to_options(void);
void read_save(u32 from, void *to, u32 bytes);
u32 write_save(const void *from, u32 to, u32 bytes);            // 0 = done
void save_game(void);
u32 deck_bad(u32 deck);                                         // 8 bits, not 0 = not allowed
u32 same_card(u32 card);                                        // 16 bits: another picture of the card, or 0
u32 unpack(u32 map, u32 palette, u32 tile, const void *picture);
void dimmed(const u16 *colours, u32 palette, u32 bright);      // to a palette of the sprites; 16 = as they are
extern const u32 champion_mode;
void cup_open(void);                                            // of ../shadow: the Duelist Cup
void shadow_list(void);                                         // of ../shadow: its list of bosses
const void *shadow_place(const u16 **mat);                      // picture and colours of the mat in a boss duel, else 0

#define CARDS 1138
#define KEYS_HELD (*(volatile u16 *)0x03000044)
#define KEYS_NEW (*(volatile u16 *)0x03000046)
enum { A = 1, B = 2, SELECT = 4, START = 8, RIGHT = 16, LEFT = 32, UP = 64, DOWN = 128, R = 256, L = 512 };
#define MODE_NOW (*(volatile u32 *)0x03000290)
#define STEP ((volatile u8 *)0x030046D8)                        // four steps the game clears with each mode
#define MODE_STEP (*(volatile u8 *)0x030046FB)
#define SAVE ((u8 *)0x02010010)
#define OWNED (SAVE + 6)                                        // copies of each card
#define LIMITS (SAVE + 0x806)
#define DECK(d) ((u16 *)(SAVE + 0x100A + 256 * (d)))
#define DECK_SIZE(d) (((u16 *)(SAVE + 0x140A))[d])
#define DECK_USED SAVE[0x14A3]
#define STATS ((const u32 *)0x08663A00)                         // by card number
#define SAVE_AT 0x0E000000
#define ROOM ((void *)0x0201C000)                               // duel memory; no duel is running

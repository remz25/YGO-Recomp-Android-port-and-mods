// Worldwide Edition (USA, AYWE): the game's routines and memory this module uses. All addresses are this ROM's own.
#pragma once
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef signed char s8; typedef int s32;

// ---- the game's main structure at 0x03000040 ----
#define G(o, t) (*(volatile t *)(0x03000040 + (o)))
#define KEYS_HELD G(4, u16)
#define KEYS_NEW G(6, u16)
#define MODE_NOW G(0x410, u32)                  // the routine the main loop calls once a picture
#define SEQUENCE G(0x4858, u8)                  // place in a routine's own list of steps
#define DUEL_DECK G(0x4870, u8)                 // bits 1-5 deck, 6-7 result: 1 won, 2 lost, 3 draw
#define DUEL_MATCH G(0x4871, u8)                // bits 0-1 number of the duel, 2-3 length of the match
#define PACK_TYPE G(0x4876, u16)                // 0 = the player chooses
#define EVENT G(0x4878, u8)                     // place in the day's list at 0x08230430
#define EVENT_STEP G(0x4879, u8)
#define DUEL_INFO G(0x487C, u32)                // bits 2-4 kind of event, 5-8 the match, 12-16 duelist
#define MESSAGE G(0x4886, u16)
#define ENCOUNTER G(0x4889, u8)                 // bit 0: a special encounter (Ghouls ...)
enum { A = 1, B = 2, SELECT = 4, START = 8, RIGHT = 16, LEFT = 32, UP = 64, DOWN = 128, R_KEY = 0x100, L = 0x200 };

// ---- what the game saves, 0x21E0 bytes ----
#define PROFILE 0x02011C20
#define P(o, t) (*(volatile t *)(PROFILE + (o)))
#define TRUNK(n) P(8 + 4 * (n), u32)            // bits 0-9 in the trunk, 10-15 in the three decks
#define TODAY P(0x2150, u16)
#define POINTS P(0x215C, u16)
#define CUPS P(0x215E, u8)                      // bits 0-2 rounds of the K.C. Cup won, 3-5 of the Challenge Cup
#define DAILY P(0x21C8, u8)
#define DECK_SIZE P(0x20C8, u16)

// ---- the duel ----
#define SIDE(p, o, t) (*(volatile t *)(0x02018FE4 + 0xD64 * (p) + (o)))
#define HAND 2
#define FIELD_ZONE(p) SIDE(p, 0x28 + 10 * 0x94, u16)
#define ORDERS (*(volatile u16 *)(0x020182C0 + 0x808))

// ---- routines ----
#define F(name, at, ret, ...) static ret (*const name)(__VA_ARGS__) = (ret (*)(__VA_ARGS__))(0x08000001 | (at))
F(new_step, 0x88F9C, void, void);               // saves; clears the step counters and the picture's routine
F(new_mode, 0x88EF4, void, u32);                // the same, and another routine for the main loop
F(dialogue, 0x4708, u32, void);                 // MESSAGE, until it is over
F(duel_step, 0xA148, u32, void);
F(pack_step, 0x769E8, u32, void);
F(map_result, 0xC3B0, u32, void);
F(map_choice, 0xBCCC, u32, void);
F(map_moves, 0xA8D8, u32, void);
F(day_starts, 0xA34C, u32, void);
F(make_pack, 0x75944, void, u16 *, u32);
F(game_deck, 0x6909C, void, u32);
F(game_trims, 0x67B44, void, u32);
F(add_to_deck, 0x67864, void, u32, u32);
F(new_profile, 0x8AB24, void, void);
F(random, 0x8A9B4, u32, void);
F(modulo, 0x949B0, u32, u32, u32);
F(days_events, 0x87F88, u32, u32);
F(deck_of, 0x8E20, u32, u32, u32);              // duelist, 0: their usual deck
F(line_of, 0x8CB4, u32, u32, u32);              // duelist, 3 they lost, 4 they won, 5 draw
F(greeting_of, 0x8A78, u32, u32, u32);
F(area_now, 0x69AC, u32, void);
F(day_over_1, 0x7D04, void, void);              // what the game does when it counts a day on
F(day_over_2, 0x697C, void, void);
F(order, 0x264D0, void, u32, u32, u32, u32);    // a command of the duel
F(song, 0x8BE7C, void, u32);
F(sound, 0x8BE44, void, u32);
F(normal_summon, 0x642F8, void, u32, u32, u32, u32, u32);           // player, place in the hand, zone, zones to Tribute, 1 = face-up in Attack Position
F(special_summon, 0x64864, void, u32, const u32 *, u32, u32);
#define MAP_NEW_DAY 0x0800D541                  // modes of the main loop

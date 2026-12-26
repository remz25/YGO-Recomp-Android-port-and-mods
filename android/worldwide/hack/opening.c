// The opening: the thanks to Kazuki Takahashi in place of the three makers' logos, and our title in place of the game's. Included by wwe.c.
//
// The game's start is a mode of the main loop with a list of steps (0x082284DC), its title another (0x082285F0); a step returns 1 when it is over.
// Of the title only the picture, the fading in, the choice and the fading out are ours. Before them the game looks at the save (STATE), after them
// come its own warning before a save is deleted and its own beginning of a campaign: they are not changed.
// Pictures: worldwide/opening.py. Video mode 4: 240x160 in 256 colours, two pages.

#define PAGE_AT(n) (((const u32 *const *)0x09A00000) + 2 * (n))     // palette, picture (LZ77)
#define STATE (*(volatile u8 *)0x02014F7E)                          // bit 0: there is a save; bit 1: Continue is chosen
#define WAITED G(0x485A, u8)
#define COPIES G(0x40E, u16)                                        // what the game copies to video memory in every picture: 1 sprites, 2 backgrounds
enum { THANKS_PAGE, TITLE_PAGE, MENU_PAGE, INK_1 = 240, INK_2 = 244 };
F(clear_video, 0x8642C, void, void);
F(clear_windows, 0x891A8, void, void);
F(backgrounds, 0x85C, void, void);
F(black, 0x893F0, void, void);
F(fade_in, 0x894E0, u32, u32);                                      // from black, by so many of 31; 1: done
F(fade_out, 0x89468, u32, u32);
F(sound_now, 0x8BE44, void, u32);
F(title_song, 0x8BEAC, void, u32);
F(song_ends, 0x8BF24, void, void);
F(to_title, 0x4CC, u32, void);                                      // the last logo; its last step makes the title the main loop's mode

static void unpack(const u32 *from, u32 to) {
    register u32 a __asm__("r0") = (u32)from, b __asm__("r1") = to;
    __asm__ volatile("svc 0x12" : "+r"(a), "+r"(b) : : "r2", "r3", "memory", "cc");
}
static void page_colours(u32 n) { const u16 *c = (const u16 *)PAGE_AT(n)[0]; for (u32 i = 0; i < 256; i++) ((volatile u16 *)0x05000000)[i] = c[i]; }
static void begin_picture(void) {                                   // black, nothing shown, and nothing copied over our picture
    black(); REG(0) = 0; COPIES = 0; clear_video(); clear_windows(); black();
}
// The four shades of a word: from the black of the plate to a colour of 0-31 each, by `light` of 32.
static void ink(u32 at, u32 r, u32 g, u32 b, u32 light) {
    for (u32 i = 0; i < 4; i++) {
        static const u8 PART[] = {8, 16, 24, 32};
        u32 p = PART[i] * light;
        ((volatile u16 *)0x05000000)[at + i] = (1 + (r * p >> 10)) | (g * p >> 10) << 5 | (2 + (b * p >> 10)) << 10;
    }
}
static u32 breath(void) { u32 t = G(0x485E, u16) & 63; return 14 + ((t < 32 ? t : 63 - t) * 18 >> 5); }

// ---- the thanks ----
u32 thanks(void) {
    switch (SEQUENCE) {
    case 0: begin_picture(); page_colours(THANKS_PAGE); ink(INK_1, 0, 0, 0, 0); unpack(PAGE_AT(THANKS_PAGE)[1], 0x06000000); REG(0) = 0x404; WAITED = 0; break;
    case 1: if ((G(0x485E, u16) & 1) || !fade_in(1)) return 0; break;
    case 2: if (++WAITED < 60) return 0; break;                     // a key pressed until now does nothing, and one that is still held is not new later
    case 3:
        ink(INK_1, 30, 30, 30, breath());
        if (!(KEYS_NEW & A)) return 0;
        ink(INK_1, 30, 26, 12, 32); break;
    case 4: if (!fade_out(1)) return 0; REG(0) = 0; break;
    default: return to_title();                                     // counts from 4 on as over
    }
    SEQUENCE++;
    return 0;
}

// ---- the title ----
u32 title_picture(void) {
    begin_picture(); page_colours(TITLE_PAGE); ink(INK_1, 0, 0, 0, 0); ink(INK_2, 0, 0, 0, 0);
    unpack(PAGE_AT(TITLE_PAGE)[1], 0x06000000); unpack(PAGE_AT(MENU_PAGE)[1], 0x0600A000);
    REG(0) = 0x404; title_song(0);
    return 1;
}
u32 title_appears(void) { return fade_in(1); }
static void choice(void) {
    u32 on = STATE >> 1 & 1, light = breath();
    ink(on ? INK_2 : INK_1, 30, 27, 14, 20 + (light >> 2) + (light >> 3));
    ink(on ? INK_1 : INK_2, 18, 14, 26, on || STATE & 1 ? 26 : 12);  // darker still if there is nothing to go on with
}
u32 title_choice(void) {                                            // 0: Press Start; 1: New Game or Continue
    if (!SEQUENCE) {
        ink(INK_1, 30, 30, 30, breath());
        if (!(KEYS_NEW & START)) return 0;
        sound_now(1); page_colours(MENU_PAGE); choice(); REG(0) = 0x414; SEQUENCE = 1;
        return 0;
    }
    if (KEYS_NEW & B) { sound_now(2); page_colours(TITLE_PAGE); REG(0) = 0x404; SEQUENCE = 0; return 0; }
    if (KEYS_NEW & LEFT) { if (STATE & 2) { sound_now(0); STATE &= ~2; } else sound_now(3); }
    if (KEYS_NEW & RIGHT) { if ((STATE & 3) == 1) { sound_now(0); STATE |= 2; } else sound_now(3); }
    choice();
    if (!(KEYS_NEW & A)) return 0;
    sound_now(1); song_ends();
    return 1;
}
u32 title_leaves(void) {
    if (!fade_out(1)) return 0;
    REG(0) = 0; clear_video(); backgrounds(); COPIES = 3;           // everything as the game's own title leaves it
    G(0x414, u32) = 0;
    return 1;
}

@ The start of the module (a table for make_patch.py), and bridges from C to the game's routines.
        .syntax unified
        .cpu arm7tdmi
        .thumb
        .section .start, "ax"
        .word   mode, launch, field_hook, champion_mode, fade_hook, back_hook, starter_hook

@ 0x0807A254, r4 = number of the field: r3 = its picture
        .thumb_func
field_hook:
        movs    r0, r4
        bl      field_picture
        movs    r3, r0
        ldr     r0, =0x0807A25C | 1
        bx      r0

@ 0x0802743C, r0 = the colours of the cards face down, r4 = how bright: they appear in the opponent's hand
        .thumb_func
fade_hook:
        movs    r1, r4
        bl      back_fade
        ldr     r0, =0x08027444 | 1
        bx      r0
@ 0x0807A3DC: after a card's own page the sprites get their colours again
        .thumb_func
back_hook:
        ldr     r0, =0x086B0714
        movs    r1, #16
        bl      back_fade
        ldr     r0, =0x0807A3E4 | 1
        bx      r0
@ 0x0808074C, the end of the routine that draws the three decks of a new campaign
        .thumb_func
starter_hook:
        bl      starter_deck
        pop     {r3, r4, r5}
        mov     r8, r3
        mov     r9, r4
        mov     r10, r5
        ldr     r0, =0x08080754 | 1
        bx      r0
        .balign 4
        .global champion_mode
champion_mode:                          @ filled in by make_patch.py: address of the Championship's mode, | 1
        .word   0x4B1D4B28
        .ltorg

        .text
.macro  game    name, at
        .balign 4
        .global \name
        .thumb_func
\name:  push    {r4}
        ldr     r4, 1f
        mov     r12, r4
        pop     {r4}
        bx      r12
        .balign 4
1:      .word   \at | 1
.endm
        game    scene,       0x0808F374
        game    scene_back,  0x0808F618
        game    scene_text,  0x0808F5B8
        game    scene_end,   0x0808F5AC
        game    fade_in,     0x08083A88
        game    fade_out,    0x08083A10
        game    sheet,       0x080819B4
        game    text,        0x080828C8
        game    sheet_show,  0x08082A08
        game    sound,       0x080858AC
        game    switch_mode, 0x08082ED0
        game    to_options,  0x08088240
        game    read_save,   0x080995B4
        game    write_save,  0x080996EC
        game    save_game,   0x08085534
        game    deck_bad,    0x08085758
        game    same_card,   0x08016FE0
        game    unpack,      0x0807FC00
        game    dimmed,      0x08090714

@ ../shadow/game.s begins with a table of its routines.
.macro  shadow  name, entry
        .balign 4
        .global \name
        .thumb_func
\name:  ldr     r3, =0x08DA0000 + 4 * \entry
        ldr     r3, [r3]
        bx      r3
        .balign 4
        .ltorg
.endm
        shadow  shadow_list, 1
        shadow  shadow_place, 2
        shadow  cup_open, 10

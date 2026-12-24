@ The start of the module (a table for make_patch.py), and bridges from C to the game's routines.
        .syntax unified
        .cpu arm7tdmi
        .thumb
        .section .start, "ax"
        .word   mode, launch, field_hook, champion_mode

@ 0x0807A254, r4 = number of the field: r3 = its picture
        .thumb_func
field_hook:
        movs    r0, r4
        bl      field_picture
        movs    r3, r0
        ldr     r0, =0x0807A25C | 1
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

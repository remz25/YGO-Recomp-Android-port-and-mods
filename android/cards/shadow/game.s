@ Shadow Encounters: where the game and custom.c enter the module, and bridges from C to the game's routines.
@ make_patch.py reads the table at the start and fills in what follows the mark.
        .syntax unified
        .cpu arm7tdmi
        .thumb
        .section .start, "ax"
        .word   mode, open_list, place, campaign_begins, campaign_ends, result_hook, deck_hook, new_game_hook, all_cards_hook, any_card_hook, open_cup, cup_mode
        .word   0x4B1D4B2C
next_result:    .word   0               @ the Championship's routine, entered from the same place
next_deck:      .word   0
next_new_game:  .word   0
        .global custom_mode
custom_mode:    .word   0               @ the menu of custom.c

@ 0x0808A0A0, in front of championship.s: r0 = opponent, r1 = result.
        .thumb_func
result_hook:
        push    {r0, r1, lr}
        bl      result
        cmp     r0, #0
        pop     {r0, r1}
        pop     {r3}
        beq     1f
        bx      r3
1:      mov     lr, r3
        ldr     r3, =next_result
        ldr     r3, [r3]
        bx      r3

@ 0x08074798, in front of championship.s: r0 = opponent whose deck is built.
        .thumb_func
deck_hook:
        push    {r0, lr}
        bl      deck
        cmp     r0, #0
        pop     {r0}
        pop     {r3}
        beq     1f
        bx      r3
1:      mov     lr, r3
        ldr     r3, =next_deck
        ldr     r3, [r3]
        bx      r3

@ 0x080855B4, in front of championship.s: a new campaign.
        .thumb_func
new_game_hook:
        push    {r0, r1, r2, lr}
        bl      new_game
        pop     {r0, r1, r2}
        pop     {r3}
        mov     lr, r3
        ldr     r3, =next_new_game
        ldr     r3, [r3]
        bx      r3

@ 0x0807C444, the packs that hold all Spells, all monsters and so on: r4 = card, r5 = 0 leave it out. r2 = its Konami ID, 0 = none.
        .thumb_func
all_cards_hook:
        lsls    r0, r4, #1
        ldr     r1, =0x08099A64
        ldrh    r2, [r1, r0]
        push    {r2}
        movs    r0, r4
        bl      is_convergence
        pop     {r2}
        cmp     r0, #0
        beq     1f
        movs    r2, #0
1:      ldr     r3, =0x08663A00         @ the game goes on using it
        ldr     r1, =0x0807C44C | 1
        cmp     r2, #0
        bx      r1

@ 0x0807C524, the pack that holds any card: r0 = a card, r6 = how many there are already, r4 = 0 draw again.
        .thumb_func
any_card_hook:
        lsls    r0, r0, #16
        lsrs    r0, r0, #16
        push    {r0}
        bl      is_convergence
        movs    r1, r0
        pop     {r0}
        cmp     r1, #0
        beq     1f
        movs    r4, #0
        b       2f
1:      cmp     r6, #0
        ble     2f
        ldr     r3, =0x0807C52C | 1
        bx      r3
2:      ldr     r3, =0x0807C540 | 1
        bx      r3
        .balign 4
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
        game    read_save,   0x080995B4
        game    write_save,  0x080996EC
        game    save_game,   0x08085534
        game    deck_bad,    0x08085758
        game    random,      0x08085420
        game    modulo,      0x08099940
        game    choose_opponent, 0x0802F138
        game    prepare_duel, 0x0802F18C
        game    duel,        0x08034178
        game    open_pack,   0x0807D4DC
        game    add_to_deck, 0x080743E4

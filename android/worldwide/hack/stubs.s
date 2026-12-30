        .equ    COMIC_ID, 0x762                 @ make_wwe.py checks it
@ Where the game enters wwe.c: make_wwe.py reads this table and makes the jumps.
        .section .start, "ax"
        .word   day_begins, map_step, map_chosen, map_duel_over, make_deck, make_our_pack, new_game, speech, background
@ converge.c
        .word   menu_actions, fusion_action, arrived, idle, list_for, monster_with_bonus, new_turn, may_act, destroy_card, battle, won_battle, resolve, stein, trade_card, frame_view, frame_summon, frame_summon_2, frame_list, frame_shown
        .word   sprite_face_hook, field_face_hook, draw_field_hook, add_sprite_hook, add_scaled_hook, upload_hook, look_of, raigeki, film_step, mixer_hook
        .word   attack_cursor, computer_target, to_graveyard, run_effect, ritual_summon, activable, activable_in_hand, spell_condition, try_spell, lost_battle, starter_deck
        .word   tournament_over, test_over, raid_over
@ gods.c
        .word   summon_action, summonable, type_shown, type_icon, type_in_list, attribute_icon, type_in_trunk, choose_target
@ progress.c
        .word   order_hook, summon_from_hand, fusion_summon
@ themed.c
        .word   fusion_materials, fusion_begins, substitute, not_special
@ reversal.c
        .word   computer_answers, ai_fight
@ opening.c
        .word   thanks, title_picture, title_appears, title_choice, title_leaves
@ magician.c
        .word   out_by_effect, out_as_tribute, out_otherwise, out_by_battle, to_elsewhere, magician_cost, computer_wants, equip_takes, equip_choice, may_equip
@ mai.c
        .word   ladies, hand_way, own_worth, asks_position, position
@ toons.c
        .word   toon_world, has_toon, comes_as_toon, goes_direct, toon_target, other_world, world_leaves, snatch_same, snatch_owner, snatch_ways, snatch_choice, snatch_gone
@ bakura.c
        .word   room_for_letter, board_speaks, all_spoken, tributable, step_choice, step_choice_2, step_choice_3, attack_declared, computer_sets, pile_opens
@ converge.c
        .word   try_equip
@ mai.c
        .word   tornado, tornado_choice
@ elements.c
        .word   battle_scene, battle_cards
@ nameless.c, rival.c
        .word   kycoo, trim_deck, picks_set
@ vagabonds.c
        .word   places_filled, place_name, place_record, place_faces
        .word   triggers

@ The card view, 0x0800F25C: r0 = the card's stat word, r5 = the mask of its Type; -> r3 = the Type whose name is written. Attribute 7 is a God: Divine-Beast.
        .thumb_func
type_shown:
        lsrs    r3, r0, #29
        cmp     r3, #7
        beq     1f
        ands    r0, r5
        lsrs    r3, r0, #20
        bx      lr
1:      movs    r3, #24
        bx      lr
@ The line below the duel field, 0x080326EC: r1 = stat word, r5 = mask; -> r1 = 4 x the Type, by which its small picture is taken.
        .thumb_func
type_icon:
        push    {r3}
        lsrs    r3, r1, #29
        cmp     r3, #7
        pop     {r3}
        beq     1f
        ands    r1, r5
        lsrs    r1, r1, #18
        bx      lr
1:      movs    r1, #84                                         @ 21: one of the empty places, with an empty picture (make_wwe.py)
        bx      lr
@ In the lists of trunk and deck, 0x08078636: r1 = stat word, r0 = mask -> r1 = the Type, 0: no picture
        .thumb_func
type_in_trunk:
        push    {r2}
        lsrs    r2, r1, #29
        cmp     r2, #7
        pop     {r2}
        beq     1f
        ands    r1, r0
        lsrs    r1, r1, #20
        bx      lr
1:      movs    r1, #0
        bx      lr
@ The same in the lists of cards, 0x08075612: r3 = stat word, r6 = mask -> r3
        .thumb_func
type_in_list:
        push    {r0}
        lsrs    r0, r3, #29
        cmp     r0, #7
        pop     {r0}
        beq     1f
        ands    r3, r6
        lsrs    r3, r3, #18
        bx      lr
1:      movs    r3, #84
        bx      lr

@ Dark Magician of Chaos. Four places where a card leaves the field first ask how many of Banisher of the Light player 0 has, 0x08011BFC(0, 0x453). -> more
@ than 0: it goes out of play. Whose card, and which zone, is in other registers at each.
        .thumb_func
out_by_effect:                  @ 0x08020A1A
        movs    r0, r6
        mov     r1, sl
        b       1f
        .thumb_func
out_as_tribute:                 @ 0x0802171E
        movs    r0, r5
        movs    r1, r7
        b       1f
        .thumb_func
out_otherwise:                  @ 0x08021990
        movs    r0, r6
        mov     r1, r8
1:      movs    r2, #0
        b       2f
        .thumb_func
out_by_battle:                  @ 0x08021D66
        movs    r0, r5
        movs    r1, r7
        movs    r2, #1
2:      push    {r4, lr}
        bl      stays_out
        cmp     r0, #0
        bne     3f
        ldr     r1, =0x453
        ldr     r4, =0x08011BFD
        bl      4f
3:      pop     {r4}
        pop     {r3}
        bx      r3
4:      bx      r4
        .pool

@ Link trade, right after a card was chosen from the trunk: r0 = its place (r1 + r2), r3 = its number, 0 = none. A card that we added counts as
@ none: Convergence Monsters come from the Shadow Encounters only, and the original game knows none of them.
        .thumb_func
trade_card:
        adds    r0, r1, r2
        ldrh    r3, [r0]
        ldr     r0, =1087
        cmp     r3, r0
        blo     1f
        movs    r3, #0
1:      bx      lr
        .pool

@ The large card frame, five places. Each reached this one because the card's kind is "Fusion"; Convergence Monsters have a frame of their own, a recoloured
@ copy of the Fusion one that make_wwe.py lays at 0x08D00000. Only r0 and r1 may change, and the register the address goes to.
        .set    OUR_FRAME, 0x08D00000 - 0x0896A7F0
        .thumb_func
frame_view:                     @ card view
        ldr     r1, =0x02013E02
        ldrh    r1, [r1]
        lsls    r0, r1, #21
        lsrs    r0, r0, #21
        ldr     r1, =1087
        subs    r0, r0, r1
        cmp     r0, #42                 @ 1087 to 1128: Convergence Monsters
        ldr     r3, =0x0896A7F0 + OUR_FRAME
        blo     1f
        ldr     r3, =0x0896A7F0
1:      ldr     r0, =0x801013f
        bx      r0
        .thumb_func
frame_summon:                   @ 
        lsls    r0, r5, #21
        lsrs    r0, r0, #21
        ldr     r1, =1087
        subs    r0, r0, r1
        cmp     r0, #42                 @ 1087 to 1128: Convergence Monsters
        ldr     r1, =0x0896A7F0 + OUR_FRAME
        blo     1f
        ldr     r1, =0x0896A7F0
1:      ldr     r0, =0x807097f
        bx      r0
        .thumb_func
frame_summon_2:                 @ 
        lsls    r0, r6, #21
        lsrs    r0, r0, #21
        ldr     r1, =1087
        subs    r0, r0, r1
        cmp     r0, #42                 @ 1087 to 1128: Convergence Monsters
        ldr     r1, =0x0896A7F0 + OUR_FRAME
        blo     1f
        ldr     r1, =0x0896A7F0
1:      ldr     r0, =0x8070adf
        bx      r0
        .thumb_func
frame_list:                     @ 
        lsls    r0, r2, #21
        lsrs    r0, r0, #21
        ldr     r1, =1087
        subs    r0, r0, r1
        cmp     r0, #42                 @ 1087 to 1128: Convergence Monsters
        ldr     r1, =0x0896A7F0 + OUR_FRAME
        blo     1f
        ldr     r1, =0x0896A7F0
1:      ldr     r0, =0x807488b
        bx      r0
        .thumb_func
frame_shown:                    @ 
        lsls    r0, r4, #21
        lsrs    r0, r0, #21
        ldr     r1, =1087
        subs    r0, r0, r1
        cmp     r0, #42                 @ 1087 to 1128: Convergence Monsters
        ldr     r3, =0x0896A7F0 + OUR_FRAME
        blo     1f
        ldr     r3, =0x0896A7F0
1:      ldr     r0, =0x809128b
        bx      r0
        .pool

@ ---- pictures.c. Each of these stands in place of the first 8 bytes of a routine, does what they did and goes on behind them.
        .set    CARD_NOW, 0x0202E100            @ + 2 sprite, + 4 field
@ 0x08074E94 and 0x08074FC0: r0 = card number. Which blank face, as a sprite or on the field?
        .thumb_func
sprite_face_hook:
        lsls    r0, r0, #16
        lsrs    r2, r0, #16
        ldr     r1, =CARD_NOW
        ldr     r0, =0x7FF
        ands    r0, r2
        strh    r0, [r1, #2]
        ldr     r1, =0x08074E9C | 1
        bx      r1
        .thumb_func
field_face_hook:
        lsls    r0, r0, #16
        lsrs    r3, r0, #16
        ldr     r2, =0x7FF
        ands    r2, r3
        ldr     r1, =CARD_NOW
        strh    r2, [r1, #4]
        ldr     r1, =0x08074FC8 | 1
        bx      r1

@ 0x08073B80: r0, r1 = column, row; r2 = first of 4x4 tiles and palette.
        .thumb_func
draw_field_hook:
        push    {r0, r1, r2, lr}
        bl      draw_field_card
        movs    r3, r0
        pop     {r0, r1, r2}
        cmp     r3, #0
        pop     {r3}
        beq     1f
        bx      r3
1:      mov     lr, r3
        push    {r4, lr}
        lsls    r2, r2, #16
        lsls    r0, r0, #16
        lsrs    r0, r0, #16
        ldr     r3, =0x08073B88 | 1
        bx      r3

@ 0x08089C08: r2 = first tile, priority, palette. Two more values on the stack are possible: it is put back as it was.
        .thumb_func
add_sprite_hook:
        push    {r0, r1, r2, lr}
        movs    r0, r2
        bl      sprite_tile
        str     r0, [sp, #8]
        pop     {r0, r1, r2}
        pop     {r3}
        mov     lr, r3
        push    {r4, r5, r6, r7, lr}
        lsls    r1, r1, #16
        lsrs    r1, r1, #16
        lsls    r2, r2, #16
        ldr     r3, =0x08089C10 | 1
        bx      r3

@ 0x0808A12C, 16 bytes: the same for enlarged cards; r3 is used there.
        .thumb_func
add_scaled_hook:
        push    {r0, r1, r2, r3, lr}
        movs    r0, r2
        bl      sprite_tile
        str     r0, [sp, #8]
        ldr     r0, [sp, #16]
        mov     lr, r0
        pop     {r0, r1, r2, r3}
        add     sp, #4
        push    {r4, r5, r6, r7, lr}
        mov     r7, r10
        mov     r6, r9
        mov     r5, r8
        push    {r5, r6, r7}
        sub     sp, #4
        ldr     r4, =0x0808A13C | 1
        mov     r12, r4
        lsls    r1, r1, #16
        lsrs    r4, r1, #16
        bx      r12

@ 0x08016978 calls 0x08070778, which lays the scene of a battle out: r0 = the card on the left, r1 = on the right
        .thumb_func
battle_cards:
        push    {r0, r1, r2, lr}
        bl      blow_cards
        pop     {r0, r1, r2, r3}
        mov     lr, r3
        ldr     r3, =0x08070778 | 1
        bx      r3
        .pool
@ 0x080169A2 calls 0x08070B48, a step of it: r0 = the ATK on the left, r1 = on the right, r2 = flags; -> 0: it goes on
        .thumb_func
battle_scene:
        push    {r0, r1, r2, lr}
        bl      blow
        movs    r3, r0
        pop     {r0, r1, r2}
        cmp     r3, #0
        bne     1f
        bl      2f
        push    {r0}
        bl      blow_drawn
        pop     {r0, r1}
        bx      r1
1:      bl      blow_drawn
        movs    r0, #0
        pop     {r1}
        bx      r1
2:      ldr     r3, =0x08070B48 | 1
        bx      r3
        .pool

@ 0x080896B0: once a frame sprites and layers go to the screen.
        .thumb_func
upload_hook:
        push    {lr}
        bl      every_frame
        bl      1f
        bl      after_upload
        pop     {r0}
        bx      r0
1:      push    {r4, r5, r6, r7, lr}
        mov     r7, r8
        push    {r7}
        movs    r4, #0
        ldr     r0, =0x080896B8 | 1
        bx      r0
        .pool

@ 0x080264D0, 12 bytes, all four arguments used: every command of a duel
        .arm
        .align  2
order_hook:
        push    {r0, r1, r2, r3, lr}
        ldr     r12, =seen_order
        mov     lr, pc
        bx      r12
        pop     {r0, r1, r2, r3, lr}
        push    {r4, r5, r6, r7, lr}
        lsl     r0, r0, #16
        lsr     r4, r0, #16
        lsl     r1, r1, #16
        lsr     r5, r1, #16
        lsl     r2, r2, #16
        ldr     r12, =0x080264DC | 1
        bx      r12
        .pool

@ 0x08063B68, a Special Summon: r2 = whose; -> not zero: the player is not asked for the position. Nor for what comes in Defense Position anyway (`defends`, mai.c)
        .thumb_func
asks_position:
        ldr     r0, =0x0202DE3D
        ldrb    r0, [r0]
        cmp     r0, #0
        bne     1f
        lsls    r0, r2, #31
        cmp     r0, #0
1:      bx      lr
        .pool

@ 0x08015344, what a monster gives itself (r0 = where its ID stands; the player and the zone on the stack): nothing while its effects are switched off
        .thumb_func
own_worth:
        ldrh    r1, [r0]
        ldr     r2, [sp]
        lsls    r2, r2, #31
        lsrs    r2, r2, #31
        ldr     r3, =0xD64
        muls    r2, r3
        ldr     r3, [sp, #4]
        movs    r0, #0x94
        muls    r3, r0
        adds    r2, r2, r3
        ldr     r3, =0x0201900C + 0x91
        ldrb    r2, [r2, r3]
        lsrs    r2, r2, #4                      @ bit 3
        bcc     1f
        movs    r1, #0
1:      ldr     r0, =0x267
        bx      lr
        .pool

@ Toon Kingdom's ID is 0x71A and counts as Toon World's when it leaves the field: 0x08020C84, r0 = where the ID stands; -> r4 = ID, r0 = what the game loads next
        .thumb_func
world_leaves:
        ldrh    r4, [r0]
        ldr     r0, =0x71A
        cmp     r4, r0
        bne     1f
        ldr     r4, =0x3BA
1:      ldr     r0, =0x1CD
        bx      lr
        .pool

@ Comic Hand is a Snatch Steal to the game wherever that looks at the ID (r0 = where it stands): r2 stays, so do the others but those named
        .macro  comic reg, free
        ldrh    \reg, [r0]
        ldr     \free, =COMIC_ID
        cmp     \reg, \free
        bne     1f
        ldr     \reg, =0x42C
1:
        .endm
        .thumb_func
snatch_same:                                    @ 0x0801B370, 0x0801B3D2, 0x0803ECAC: ldrh r0, [r0]; cmp r0, r1
        push    {r3}
        ldrh    r3, [r0]
        ldr     r0, =COMIC_ID
        cmp     r3, r0
        bne     1f
        ldr     r3, =0x42C
1:      movs    r0, r3
        pop     {r3}
        cmp     r0, r1
        bx      lr
        .thumb_func
snatch_owner:                                   @ 0x0802086A: ldrh r2, [r0]; ldr r0, =0x42C
        comic   r2, r3
        movs    r3, #1                          @ what it always is there
        ldr     r0, =0x42C
        bx      lr
        .thumb_func
snatch_gone:                                    @ 0x08020B80: ldrh r1, [r0]; ldr r0, =0x447; r3 is free
        comic   r1, r3
        ldr     r0, =0x447
        bx      lr
        .thumb_func
snatch_ways:                                    @ 0x08049CFA: ldrh r1, [r0]; ldr r0, =0x403
        push    {r3}
        comic   r1, r3
        pop     {r3}
        ldr     r0, =0x403
        bx      lr
        .thumb_func
snatch_choice:                                  @ 0x08049F1C, 0x08049FBE: ldrh r1, [r0]; ldr r0, =0x42C
        push    {r3}
        comic   r1, r3
        pop     {r3}
        ldr     r0, =0x42C
        bx      lr
        .pool

@ 0x0809452C, the end of the game's mixer, 8 bytes
        .arm
        .align  2
mixer_hook:
        ldr     r0, =mix_sound
        mov     lr, pc
        bx      r0
        pop     {r4, r5, r6, r7, r8, r9, r10, r11, r12, lr}
        bx      lr
        .pool
        .thumb

@ The compiler's divisions, by the BIOS; ours are of small positive numbers.
        .global __aeabi_idiv, __aeabi_uidiv, __aeabi_idivmod, __aeabi_uidivmod
        .thumb_func
__aeabi_idiv:
        .thumb_func
__aeabi_uidiv:
        .thumb_func
__aeabi_idivmod:
        .thumb_func
__aeabi_uidivmod:
        svc     #6                              @ r0 = result, r1 = rest; changes r3
        bx      lr

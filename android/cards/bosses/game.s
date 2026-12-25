@ The Type Convergence bosses: where the game enters the module, and bridges from C to the game's routines.
@ make_patch.py reads the table at the start and fills in what follows the mark.
        .syntax unified
        .cpu arm7tdmi
        .thumb
        .section .start, "ax"
        .word   resolve, atk_hook, battle_hook, destroyed_hook, protect_hook, turn_hook, again_hook, stopped_hook, menu_hook
        .word   0x4B1D4B2A
next_atk:       .word   0               @ what else is entered from the same place
next_battle:    .word   0
next_destroyed: .word   0
        .global boss_ids
boss_ids:       .space  2 * 22          @ u16 Konami ID by Type

        .set KONAMI_IDS, 0x08099A64
        .set WARRIOR,    2 * 15         @ in boss_ids
        .set BEAST_WARRIOR, 2 * 12
        .set PLANT,      2 * 13
        .set HAYABUSA,   0x1411

@ 0x0801C72C, in front of servants.s and arrival.s: the game works out a face-up monster. sb bit 0 = ATK is asked for,
@ sl = result, starting with the card number; [sp, 0x24] ATK bonus, [sp, 0x2C] player, [sp, 0x30] zone. r0-r7 are free.
        .thumb_func
atk_hook:
        mov     r0, r9
        lsls    r0, r0, #30             @ ATK or DEF?
        beq     2f
        mov     r0, r10
        bl      field_bonus
        ldr     r1, [sp, #0x24]
        adds    r1, r1, r0
        str     r1, [sp, #0x24]
        ldr     r1, [sp, #0x28]
        adds    r1, r1, r0
        str     r1, [sp, #0x28]
2:      mov     r0, r9
        lsls    r0, r0, #31
        beq     1f
        mov     r0, r10
        ldr     r1, [sp, #0x2C]
        ldr     r2, [sp, #0x30]
        bl      atk_bonus
        ldr     r1, [sp, #0x24]
        adds    r1, r1, r0
        str     r1, [sp, #0x24]
1:      ldr     r3, =next_atk
        ldr     r3, [r3]
        bx      r3

@ 0x0802BFF0, in front of crimson_avenger.s: r5 = player whose monster was destroyed by battle. r0-r3 are free.
        .thumb_func
battle_hook:
        movs    r0, r5
        bl      won_battle
        ldr     r3, =next_battle
        ldr     r3, [r3]
        bx      r3

@ 0x0805ECE8, in front of guardian_of_the_last_light.s: called from 0x0802A7C2, a card effect destroys the monster of
@ player r4 in zone r8.
        .thumb_func
destroyed_hook:
        push    {r0, r1, r2, lr}
        ldr     r2, =0x0802A7C7
        cmp     lr, r2
        bne     1f
        mov     r1, r8
        cmp     r1, #4
        bhi     1f
        movs    r0, r4
        bl      monster_destroyed
1:      pop     {r0, r1, r2}
        pop     {r3}
        mov     lr, r3
        ldr     r3, =next_destroyed
        ldr     r3, [r3]
        bx      r3

@ 0x0802F9A8, the end of the loop that lets Spirit Reaper survive battle: r8 counts it, sb = the battle.
        .thumb_func
protect_hook:
        mov     r0, r8
        cmp     r0, #0
        blt     1f
        ldr     r3, =0x0802F980 | 1
        bx      r3
1:      mov     r0, r9
        bl      protect
        ldr     r0, =KONAMI_IDS
        ldr     r3, =0x0802F9B0 | 1
        bx      r3

@ 0x0801D6CC, a new turn, for each monster: r0 = twice its number, r2 = its zone. Those with something once per turn.
        .thumb_func
turn_hook:
        ldr     r1, =KONAMI_IDS
        ldrh    r0, [r1, r0]
        ldr     r1, =HAYABUSA
        cmp     r0, r1
        beq     1f
        ldr     r3, =boss_ids
        ldrh    r1, [r3, #WARRIOR]
        cmp     r0, r1
        beq     1f
        ldrh    r1, [r3, #BEAST_WARRIOR]
        cmp     r0, r1
        beq     1f
        ldrh    r1, [r3, #PLANT]
        cmp     r0, r1
        beq     1f
        ldr     r3, =0x0801D6DE | 1
        bx      r3
1:      ldr     r3, =0x0801D6D6 | 1
        bx      r3

@ 0x0806523C, after an attack: r0 = place of the attacker's Konami ID. Hayabusa Knight's second attack.
        .thumb_func
again_hook:
        ldrh    r1, [r0]
        ldr     r3, =boss_ids
        ldrh    r0, [r3, #WARRIOR]
        cmp     r1, r0
        beq     1f
        ldr     r0, =HAYABUSA
        cmp     r1, r0
        beq     1f
        ldr     r3, =0x08065244 | 1     @ goes on with HAYABUSA + 8
        bx      r3
1:      ldr     r3, =0x08065260 | 1
        bx      r3

@ 0x080636F0, an attack was stopped, the same.
        .thumb_func
stopped_hook:
        ldrh    r0, [r0]
        ldr     r3, =boss_ids
        ldrh    r1, [r3, #WARRIOR]
        cmp     r0, r1
        beq     1f
        ldr     r1, =HAYABUSA
        cmp     r0, r1
        beq     1f
        ldr     r3, =0x08063724 | 1
        bx      r3
1:      ldr     r3, =0x080636F8 | 1
        bx      r3

@ 0x08062224 (card, player, zone): has this face-up monster an effect the player can start now?
        .thumb_func
menu_hook:
        push    {r0, r1, r2, lr}
        bl      may_act
        movs    r3, r0
        cmp     r3, #1
        bhi     1f
        add     sp, #12
        pop     {r1}
        bx      r1
1:      pop     {r0, r1, r2}
        pop     {r3}
        mov     lr, r3
        push    {r4, r5, r6, r7, lr}    @ the replaced instructions
        mov     r7, r10
        mov     r6, r9
        mov     r5, r8
        ldr     r3, =0x0806222C | 1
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
        game    queue_trigger, 0x0803203C
        game    command,     0x080311A4
        game    special_summon, 0x080717B4
        game    may_summon,  0x0805F034
        game    free_zone,   0x08018A28
        game    may_revive,  0x0805B7AC
        game    no_special,  0x08017298
        game    no_special2, 0x080176C4
        game    move_cursor, 0x0806E814
        game    game_may_point, 0x0806E1D0
        game    open_list,   0x0803A0A8
        game    show_message, 0x08079C48
        game    question,    0x08079EC8
        game    sound,       0x080858AC
        game    show_grave_card, 0x0802CC40
        game    grave_to_hand, 0x0802CF28
        game    gain,        0x0802D158
        game    damage,      0x0802CF68
        game    destroy_target, 0x08043A4C
        game    return_target, 0x08043B94
        game    is_hit,      0x0803BF34
        game    destroy,     0x08041AF8
        game    after_destroy, 0x0805E9E8
        game    atk_now,     0x0801CAD8
        game    type_now,    0x0801CB00
        game    active,      0x08018298
        game    active_field, 0x080193C4
        game    is_toon,     0x08017250
        game    face_up_monsters, 0x08018424

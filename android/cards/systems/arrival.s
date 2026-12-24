@ The Convergence Sovereigns: Attribute Resonance and the Arrival Effects.
@
@ An Arrival Effect is an ordinary chain link. convergence.s queues it when the summon
@ was successful, that is after the opponent could answer it. The game then calls the
@ routine here every frame; it returns the number of its next step, 0 when it is done.
@ Cursor, list, destroying, returning and summoning are the game's own routines.
@ The computer never Convergence Summons; should it ever own one of these cards, it takes
@ the first legal choice.
@
@ make_patch.py enters this file through the table below and replaces the placeholder.
@ Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set MONSTERS,   0x4B1D4B1E     @ placeholder, the same table as in convergence.s
        .set M_RESONANCE, 6             @   u8 Attribute, 0 = none
        .set M_SIZE,     96

        .set KONAMI_IDS, 0x08099A64
        .set CARDS,      0x08663A00     @ u32: kind bits 18-19, type 20-24, Level 25-28, Attribute 29-31
        .set PLAYER,     0x0201BFB4
        .set PLAYER_SIZE, 0x13C4
        .set P_DECK_COUNT, 3
        .set P_GRAVE_COUNT, 4
        .set DECK,       0x924          @ from PLAYER, 8 bytes per card
        .set GRAVE,      0xBA4
        .set ZONES,      0x0201BFD0
        .set ZONE_SIZE,  0x98
        .set STEP,       0x0201AA44     @ u8, 0x80 at the first call
        .set LIST_CARDS, 0x02023030
        .set LIST_KIND,  0x02023430
        .set LIST_COUNT, 0x020234B0
        .set LIST_CURSOR, 0x020234B4
        .set FIELD_CURSOR, 0x03006594   @ player, row, zone

        .set MONSTER_NOW, 0x0801CAB5    @ (player, zone, result, what)
        .set MAY_SUMMON, 0x0805F035     @ (player)
        .set FREE_ZONE,  0x08018A29     @ (player) = zone or -1
        .set NO_SPECIAL, 0x08017299     @ (Konami ID) = 1: not by such effects
        .set NO_SPECIAL2, 0x080176C5    @ (card number), the same
        .set MOVE_CURSOR, 0x0806E815    @ (places) = 1 when A is pressed
        .set MAY_POINT,  0x0806E1D1     @ (player, row, zone, places)
        .set OPEN_LIST,  0x0803A0A9
        .set MESSAGE,    0x08079C49
        .set SOUND,      0x080858AD
        .set COMMAND,    0x080311A5
        .set SPECIAL_SUMMON, 0x080717B5 @ (player, card entry, 1, 0)
        .set SHOW_GRAVE_CARD, 0x0802CC41 @ (player, Konami ID)
        .set GRAVE_TO_HAND, 0x0802CF29  @ (player, card number)
        .set GAIN,       0x0802D159     @ (player, amount)
        .set DESTROY_TARGET, 0x08043A4D @ Mystical Space Typhoon's and Hane-Hane's effects:
        .set RETURN_TARGET, 0x08043B95  @ (own chain entry), target at entry + 0xC

        @ places: one bit per kind of card, << 16 for player 1
        .set SPELLS_TRAPS, 0x000E000E
        .set FACE_UP,      0x00EC00EC

        b       resonance
        nop
        b       destroy
        nop
        b       recover
        nop
        b       from_deck
        nop
        b       return_card
        nop
        b       life
        nop

@ Jumped to from 0x0801C72C, where the game works out a face-up monster's ATK and DEF and
@ has just added what Milus Radiant and the like give.
@ sb = what is asked for (1 ATK, 8 changes of Attribute), sl = result, starting with the
@ card number; [sp, 0x24] ATK bonus, [sp, 0x2C] player, [sp, 0x30] zone. r0-r7 are free.
@ The other monsters are only asked for their Attribute, so this never comes back here.
resonance:
        mov     r0, sb
        lsls    r0, r0, #31
        beq     resonance_end
        mov     r1, sl
        ldrh    r0, [r1]
        bl      find_monster
        beq     resonance_end
        ldrb    r7, [r0, #M_RESONANCE]
        cmp     r7, #0
        beq     resonance_end
        ldr     r5, [sp, #0x2C]
        ldr     r6, [sp, #0x30]
        movs    r4, #0
1:      cmp     r4, r6
        beq     2f
        movs    r0, r5
        movs    r1, r4
        bl      attribute_of
        cmp     r0, r7
        bne     2f
        ldr     r0, [sp, #0x24]
        ldr     r1, =500
        adds    r0, r0, r1
        str     r0, [sp, #0x24]
2:      adds    r4, #1
        cmp     r4, #5
        blo     1b
resonance_end:
        ldr     r7, [sp]                @ the replaced instructions
        ldr     r0, =0x2789
        adds    r1, r7, r0
        movs    r0, #4
        ldr     r3, =0x0801C735
        bx      r3

@ ------------------------------------------------ one card on the field

destroy:
        push    {r4-r7, lr}
        ldr     r5, =SPELLS_TRAPS
        ldr     r7, =DESTROY_TARGET
        adr     r3, text_destroy
        b       point
return_card:
        push    {r4-r7, lr}
        ldr     r5, =FACE_UP
        ldr     r7, =RETURN_TARGET
        adr     r3, text_return
point:
        bl      begin                   @ r4 = entry, r6 = player, r0 = step
        bmi     over
        cmp     r0, #0x80
        bne     2f
        push    {r3}
        bl      first_place
        pop     {r3}
        bmi     over                    @ nothing there
        cmp     r6, #0
        bne     take_place
        bl      message
        b       step_7f
2:      movs    r0, r5
        ldr     r3, =MOVE_CURSOR
        bl      call_r3
        cmp     r0, #0
        beq     step_7f
        ldr     r3, =FIELD_CURSOR
        ldm     r3!, {r0, r1, r2}
        bl      may_point
        bne     take_place
        movs    r0, #3
        ldr     r3, =SOUND
        bl      call_r3
step_7f:
        movs    r0, #0x7F
        b       leave
take_place:                             @ r0 = player | zone << 8
        strh    r0, [r4, #0xC]
        ldrb    r0, [r4, #0xA]
        lsrs    r0, r0, #3
        lsls    r0, r0, #3
        adds    r0, #1                  @ one target
        strb    r0, [r4, #0xA]
        movs    r0, r4
        movs    r1, #0
        bl      call_r7
over:   movs    r0, #0
leave:  pop     {r4-r7}
        pop     {r3}
        bx      r3

        .pool
text_destroy:   .asciz  "Select a Spell or Trap Card to destroy."
        .align  2
text_return:    .asciz  "Select a face-up card to return to the hand."
        .align  2

@ The first card that may be chosen, the other player's first, as above; "mi" = none.
first_place:
        push    {r4, r7, lr}
        movs    r4, #1
        eors    r4, r6
1:      movs    r7, #0
2:      movs    r0, r4
        movs    r1, #0                  @ rows: 0 zones 0-4, 5 zones 5-9, 10 zone 10
        movs    r2, r7
3:      cmp     r2, #5
        blo     4f
        subs    r2, #5
        adds    r1, #5
        b       3b
4:      bl      may_point
        bne     5f
        adds    r7, #1
        cmp     r7, #11
        blo     2b
        movs    r0, #1
        eors    r4, r0
        cmp     r4, r6
        beq     1b
        movs    r0, #1
        negs    r0, r0
5:      cmp     r0, #0
        pop     {r4, r7}
        pop     {r3}
        bx      r3

@ r0 = player, r1 = row, r2 = zone: "ne" and r0 = player | zone << 8 if the game's own
@ cursor may stand there for the places in r5.
may_point:
        push    {r4, lr}
        adds    r4, r1, r2
        lsls    r4, r4, #8
        orrs    r4, r0
        movs    r3, r5
        push    {r5}
        ldr     r5, =MAY_POINT
        bl      call_r5
        pop     {r5}
        lsls    r1, r0, #16             @ first the flags, then the place
        movs    r0, r4
        cmp     r1, #0
        pop     {r4}
        pop     {r3}
        bx      r3

@ ------------------------------------------------ one card of a list

recover:
        push    {r4-r7, lr}
        ldr     r5, =GRAVE
        movs    r7, #P_GRAVE_COUNT
        bl      begin
        bmi     over
        cmp     r0, #0x7E
        beq     2f
        blo     over
        bl      offer
        beq     over
        cmp     r0, #0x80               @ the computer's choice is made
        bne     leave
2:      bl      chosen
        ldrh    r5, [r0]
        lsls    r5, r5, #17
        lsrs    r5, r5, #17
        lsls    r1, r5, #1
        ldr     r2, =KONAMI_IDS
        ldrh    r1, [r2, r1]
        movs    r0, r6
        ldr     r3, =SHOW_GRAVE_CARD
        bl      call_r3
        movs    r0, r6
        movs    r1, r5
        ldr     r3, =GRAVE_TO_HAND
        bl      call_r3
to_over:
        b       over

from_deck:
        push    {r4-r7, lr}
        ldr     r5, =DECK
        movs    r7, #P_DECK_COUNT
        bl      begin
        bmi     to_over
        cmp     r0, #0x7E
        bhi     1f
        beq     2f
        cmp     r0, #0x7D
        beq     3f
        cmp     r0, #0x7C
        bne     to_over
        movs    r0, #0x3F               @ shuffle
        movs    r1, #0
        movs    r2, #0
        bl      command
        b       to_over
1:      cmp     r0, #0x80
        bne     4f
        movs    r0, r6
        ldr     r3, =MAY_SUMMON
        bl      call_r3
        cmp     r0, #0
        beq     to_over
        movs    r0, r6
        ldr     r3, =FREE_ZONE
        bl      call_r3
        adds    r0, #1
        beq     to_over
4:      bl      offer
        beq     to_over
        cmp     r0, #0x80
        bne     to_leave
2:      bl      chosen
        ldrh    r1, [r0]                @ take it out of the Deck
        ldrh    r2, [r0, #2]
        movs    r0, #0x44
        bl      command
        movs    r0, #0x7D
        b       to_leave
3:      bl      chosen
        movs    r1, r0
        movs    r0, r6
        movs    r2, #1
        movs    r3, #0
        ldr     r4, =SPECIAL_SUMMON
        bl      call_r4
        movs    r0, #0x7C
to_leave:
        b       leave

@ The steps 0x80 (is there a card? tell the player to choose) and 0x7F (open the list).
@ r0 = next step, 0x80 = the computer has chosen; "eq" and 0 = no card.
offer:
        push    {lr}
        ldr     r3, =STEP
        ldrb    r3, [r3]
        cmp     r3, #0x80
        bne     1f
        ldr     r1, =LIST_COUNT
        movs    r0, #0
        strh    r0, [r1]
        strh    r0, [r1, #4]            @ LIST_CURSOR
        strb    r0, [r1, #6]
        bl      fill_list
        ldr     r1, =LIST_COUNT
        ldrh    r0, [r1]
        cmp     r0, #0
        beq     3f
        movs    r0, #0x80
        cmp     r6, #0
        bne     3f
        adr     r3, text_recover
        cmp     r7, #P_GRAVE_COUNT
        beq     2f
        adr     r3, text_from_deck
2:      bl      message
        movs    r0, #0x7F
        b       3f
1:      movs    r0, r6
        movs    r1, #1
        negs    r1, r1
        movs    r2, #0
        movs    r3, #0
        push    {r4}
        ldr     r4, =OPEN_LIST
        bl      call_r4
        pop     {r4}
        bl      fill_list
        movs    r0, #0x7E
3:      cmp     r0, #0
        pop     {r3}
        bx      r3

        .pool
text_recover:   .asciz  "Select a monster to add to your hand."
        .align  2
text_from_deck: .asciz  "Select a monster to Special Summon."
        .align  2

@ r0 = the chosen card's 8 bytes
chosen:
        ldr     r1, =LIST_CURSOR
        ldrh    r0, [r1]
        ldrb    r1, [r1, #2]
        lsls    r1, r1, #31
        lsrs    r1, r1, #31
        adds    r0, r0, r1
        lsls    r0, r0, #3
        ldr     r1, =LIST_CARDS
        adds    r0, r0, r1
        bx      lr

@ Adds player r6's cards at PLAYER + r5 (count at + r7) that may be chosen: monsters of
@ the effect's Attribute. Out of the Deck only Level 4 or lower and not what the game's own
@ effects of this kind leave out. A Fusion or Convergence Monster cannot go to the hand.
fill_list:
        push    {r4, r5, r7, lr}
        ldrh    r0, [r4]                @ the effect's own card
        bl      card_data
        lsrs    r4, r0, #29
        ldr     r0, =PLAYER_SIZE
        muls    r0, r6, r0
        ldr     r1, =PLAYER
        adds    r0, r0, r1
        adds    r5, r5, r0
        ldrb    r0, [r0, r7]
        lsls    r7, r7, #16
        orrs    r7, r0                  @ which pile << 16 | cards left
1:      lsls    r0, r7, #16
        beq     3f
        subs    r7, #1
        ldrh    r0, [r5]
        bl      card_data
        lsrs    r1, r0, #29
        cmp     r1, r4
        bne     2f
        lsls    r1, r0, #7
        lsrs    r1, r1, #27
        cmp     r1, #0x14               @ Spell, Trap
        bhi     2f
        lsls    r1, r0, #12
        lsrs    r1, r1, #30
        cmp     r1, #2
        beq     2f
        lsrs    r2, r7, #16
        cmp     r2, #P_GRAVE_COUNT
        beq     4f
        cmp     r1, #3                  @ Ritual Monster
        beq     2f
        lsls    r1, r0, #3
        lsrs    r1, r1, #28
        cmp     r1, #4
        bhi     2f
        ldrh    r0, [r5]
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r1, =KONAMI_IDS
        ldrh    r0, [r1, r0]
        ldr     r3, =NO_SPECIAL
        bl      call_r3
        cmp     r0, #0
        bne     2f
        ldrh    r0, [r5]
        lsls    r0, r0, #17
        lsrs    r0, r0, #17
        ldr     r3, =NO_SPECIAL2
        bl      call_r3
        cmp     r0, #0
        bne     2f
4:      ldr     r2, =LIST_COUNT
        ldrh    r1, [r2]
        adds    r0, r1, #1
        strh    r0, [r2]
        lsrs    r0, r7, #16             @ kind: 2 from the Deck, 4 from the Graveyard
        cmp     r0, #P_DECK_COUNT
        bne     5f
        movs    r0, #2
5:      ldr     r2, =LIST_KIND
        strb    r0, [r2, r1]
        lsls    r1, r1, #3
        ldr     r2, =LIST_CARDS
        adds    r1, r1, r2
        ldr     r0, [r5]
        str     r0, [r1]
        ldr     r0, [r5, #4]
        str     r0, [r1, #4]
2:      adds    r5, #8
        b       1b
3:      pop     {r4, r5, r7}
        pop     {r3}
        bx      r3

@ ------------------------------------------------ Life Points

life:
        push    {r4-r7, lr}
        bl      begin
        bmi     4f
        ldrh    r0, [r4]
        bl      card_data
        lsrs    r7, r0, #29
        movs    r4, #0
        movs    r5, #0
1:      movs    r0, r6
        movs    r1, r4
        bl      attribute_of
        cmp     r0, r7
        bne     2f
        adds    r5, #1
2:      adds    r4, #1
        cmp     r4, #5
        blo     1b
        ldr     r1, =500
        muls    r1, r5, r1
        beq     4f
        movs    r0, r6
        ldr     r3, =GAIN
        bl      call_r3
4:      movs    r0, #0
        pop     {r4-r7}
        pop     {r3}
        bx      r3

@ ------------------------------------------------ small helpers

@ r0 = own chain entry: r4 = entry, r6 = player, r0 = step, or -1 and "mi" if negated.
@ Keeps r3.
begin:
        movs    r4, r0
        ldrb    r6, [r4, #2]
        lsls    r6, r6, #31
        lsrs    r6, r6, #31
        ldr     r0, =STEP
        ldrb    r0, [r0]
        ldrb    r1, [r4, #4]
        lsls    r1, r1, #29
        bpl     1f
        movs    r0, #1
        negs    r0, r0
1:      cmp     r0, #0
        bx      lr

@ r0 = player, r1 = zone; r0 = Attribute it has now, 0 if there is no face-up monster.
attribute_of:
        push    {r4, r5, lr}
        sub     sp, #12
        movs    r4, r0
        movs    r5, r1
        bl      zone_data
        ldrh    r1, [r0]
        lsls    r1, r1, #17
        beq     1f
        ldrb    r1, [r0, #0xA]
        lsls    r1, r1, #30
        bpl     1f
        movs    r0, r4
        movs    r1, r5
        mov     r2, sp
        movs    r3, #8
        ldr     r4, =MONSTER_NOW
        bl      call_r4
        mov     r1, sp
        ldrb    r0, [r1, #2]
        lsrs    r0, r0, #5
        b       2f
1:      movs    r0, #0
2:      add     sp, #12
        pop     {r4, r5}
        pop     {r3}
        bx      r3

@ r0 = player, r1 = zone; r0 = address of the zone. Changes r1, r2.
zone_data:
        movs    r2, #ZONE_SIZE
        muls    r1, r2, r1
        ldr     r2, =PLAYER_SIZE
        muls    r0, r2, r0
        adds    r0, r0, r1
        ldr     r1, =ZONES
        adds    r0, r0, r1
        bx      lr

@ r0 = card number, bit 15 ignored; r0 = its word in the card table. Changes r1.
card_data:
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r1, =CARDS
        ldr     r0, [r1, r0]
        bx      lr

@ As in convergence.s.
find_monster:
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r1, =KONAMI_IDS
        ldrh    r2, [r1, r0]
        ldr     r0, =MONSTERS
1:      ldrh    r1, [r0]
        cmp     r1, #0
        beq     2f
        cmp     r1, r2
        beq     3f
        adds    r0, #M_SIZE
        b       1b
2:      movs    r0, #0
3:      cmp     r0, #0
        bx      lr

message:                                @ r3 = text
        push    {r4, lr}
        ldr     r0, =0x206
        ldr     r1, =0x712
        movs    r2, #0xB
        ldr     r4, =MESSAGE
        bl      call_r4
        pop     {r4}
        pop     {r3}
        bx      r3

command:                                @ r0 = number, r1, r2
        push    {r4, lr}
        lsls    r3, r6, #15
        orrs    r0, r3
        movs    r3, #0
        ldr     r4, =COMMAND
        bl      call_r4
        pop     {r4}
        pop     {r3}
        bx      r3

call_r3: bx     r3
call_r4: bx     r4
call_r5: bx     r5
call_r7: bx     r7

        .align  2
        .pool

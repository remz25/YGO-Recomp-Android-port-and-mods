@ Convergence Summoning. In your Main Phase, press A on your Fusion Deck, choose
@ "Convergence", a Convergence Monster and the face-up monsters to Tribute.
@
@ The menu, list, field cursor, question window, Tribute and Special Summon are the
@ game's own routines. New here: who may be chosen, the check of the Attributes,
@ the order of the steps and the limit of one per player and turn.
@ Everything found out about the game's side is in research/convergence.md.
@
@ make_patch.py enters this file through the table below, replaces the two
@ placeholders and puts the table of Convergence Monsters behind it.
@ Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set MONSTERS,   0x4B1D4B1E     @ placeholder, table of 96-byte entries:
        .set M_ID,       0              @   u16 Konami ID, 0 = end of the table
        .set M_COUNT,    2              @   u8 number of materials
        .set M_ATTRS,    3              @   u8 x 3 their Attributes, in any order; bit 7 = a Type instead
                                        @   u8 Attribute Resonance, see arrival.s
        .set M_PROMPT,   8              @   text
        .set M_SIZE,     96

        .set KONAMI_IDS, 0x08099A64
        .set DUEL,       0x0201BFB0
        .set PLAYER,     0x0201BFB4     @ + player * 0x13C4
        .set PLAYER_SIZE, 0x13C4
        .set P_FUSION_COUNT, 5
        .set P_USED,     0x15           @ free byte: (turn % 255) + 1 of the last one
        .set FUSION_DECK, 0xE24         @ from PLAYER, 8 bytes per card
        .set ZONES,      0x0201BFD0
        .set ZONE_SIZE,  0x98
        .set Z_ARRIVED,  0x97           @ bits 2-7 are free; the game clears them with the zone
        .set ARRIVED,    0x80           @   ours: Arrival Effect still to come
        .set TURN_COUNT, 0x0201E780
        .set TURN_FLAGS, 0x0201E782     @ bit 1 player, bits 2-4 phase
        .set MENU,       0x0201E7A0     @ DUEL + 0x27F0: menu; +4 step; +7 place
        .set LIST,       0x02021C40
        .set LIST_CARDS, 0x02023030
        .set LIST_COUNT, 0x020234B0
        .set LIST_CURSOR, 0x020234B4
        .set LIST_KIND,  0x02023430
        .set FIELD_CURSOR, 0x03006594   @ player, row, zone
        .set KEYS,       0x03000046     @ newly pressed
        .set SUMMON,     0x02021C20     @ the Special Summon being carried out
        .set SUMMON_FLAGS, 0x10         @   u16; the game itself uses bits 0-5
        .set CONVERGENCE_SUMMON, 1 << 8 @   ours: this is a Convergence Summon
        .set WINDOW_ANSWER, 0x0201E80C
        .set WORK,       0x0201AB6C     @ Polymerization's own variables
        .set W_CARD,     0
        .set W_CHOSEN,   2              @ one bit per zone
        .set W_ENTRY,    4              @ the card's 8 bytes in the Fusion Deck
        .set FUSION_ROW, 0xC
        .set FUSION_ACTION, 10
        .set MASK_OF_RESTRICT, 0x13F2

        .set OPEN_LIST,  0x0803A0A9     @ (player, -1 = Fusion Deck, card, 0)
        .set MESSAGE,    0x08079C49     @ (0x206, 0x712, 0xB, text)
        .set QUESTION,   0x08079EC9     @ (text)
        .set MOVE_CURSOR, 0x0806E815    @ (places) = 1 when A is pressed
        .set MARK_ZONE,  0x0807AEE5     @ (player | zone << 8, the same, picture)
        .set MARKER,     312
        .set SOUND,      0x080858AD
        .set MONSTER_NOW, 0x0801CAB5    @ (player, zone, result, 0x1F)
        .set ACTIVE,     0x08018299     @ (player, Konami ID)
        .set MAY_SUMMON, 0x0805F035     @ (player)
        .set TRIBUTE,    0x0802B629     @ (player, zone)
        .set COMMAND,    0x080311A5
        .set SPECIAL_SUMMON, 0x080717B5 @ (player, card entry, 1, 1)
        .set QUEUE_TRIGGER, 0x0803203D

@ Entered from: the game's jump tables (0-2) and jumps (3-8).
        b       fusion_deck_pressed
        nop
        b       fusion_deck_actions
        nop
        b       run
        nop
        b       action_name
        nop
        b       list_any_level
        nop
        b       list_same_level
        nop
        b       cyber_stein_allowed
        nop
        b       monster_arrived
        nop
        b       answers_over
        nop

@ A on a Fusion Deck, r5 = whose. The game opens the list of cards at once.
fusion_deck_pressed:
        cmp     r5, #0
        bne     1f
        bl      is_offered
        beq     1f
        ldr     r3, =0x08062ECD         @ open the menu, as for a card
        bx      r3
1:      ldr     r3, =0x08062F25
        bx      r3

@ Which actions that menu has: bit 0 look at the cards, bit 10 Fusion.
fusion_deck_actions:
        bl      is_offered
        beq     1f
        movs    r5, #1
        lsls    r5, r5, #FUSION_ACTION
        adds    r5, #1
1:      ldr     r3, =0x08062CF5
        bx      r3

@ "ne" if it is your Main Phase and a Convergence Monster is in your Fusion Deck.
is_offered:
        push    {r4, r5, lr}
        ldr     r0, =TURN_FLAGS
        ldrb    r0, [r0]
        movs    r1, #0x1E
        ands    r0, r1
        cmp     r0, #0x08               @ your Main Phase 1
        beq     1f
        cmp     r0, #0x10               @ your Main Phase 2
        bne     3f
1:      ldr     r5, =PLAYER
        ldrb    r4, [r5, #P_FUSION_COUNT]
        ldr     r0, =FUSION_DECK
        adds    r5, r5, r0
2:      subs    r4, #1
        bmi     3f
        ldrh    r0, [r5]
        adds    r5, #8
        bl      find_monster
        beq     2b
        b       4f
3:      movs    r0, #0
4:      cmp     r0, #0
        pop     {r4, r5}
        pop     {r3}
        bx      r3

@ The name of action r0 in the menu.
action_name:
        push    {r4, r5, r6, lr}        @ the replaced instructions
        lsls    r0, r0, #0x10
        lsrs    r0, r0, #0xE
        cmp     r0, #4 * FUSION_ACTION
        bne     1f
        ldr     r1, =FIELD_CURSOR
        ldr     r1, [r1, #4]
        cmp     r1, #FUSION_ROW
        bne     1f
        adr     r5, name
        ldr     r3, =0x0802FE47
        bx      r3
1:      ldr     r2, =0x08C42C3C
        ldr     r3, =0x0802FE39
        bx      r3

        .pool
name:           .asciz  "Convergence"
        .align  2

@ The menu's Fusion action. The game calls this every frame until bit 1 of MENU is
@ cleared; the step is kept in MENU + 4, bits 2-9.
run:
        ldr     r2, =MENU
        ldrb    r0, [r2, #7]
        lsrs    r0, r0, #2
        cmp     r0, #FUSION_ROW
        beq     1f
        ldr     r3, =0x08061E05         @ Fusion Gate
        bl      call_r3
        b       2f
1:      bl      convergence
2:      ldr     r3, =0x08030F11
        bx      r3

convergence:
        push    {r4-r7, lr}
        ldrb    r6, [r2, #7]
        lsls    r6, r6, #30
        lsrs    r6, r6, #31             @ r6 = player
        ldr     r7, =WORK
        ldrh    r0, [r2, #4]
        lsls    r0, r0, #22
        lsrs    r0, r0, #24
        cmp     r0, #7
        bhs     finish
        lsls    r0, r0, #1
        adr     r1, steps
        ldrh    r0, [r1, r0]
        adds    r0, r0, r1
        adds    r0, #1
        bx      r0
        .align  2
steps:  .short  start - steps, open_list - steps, picked - steps, choose - steps
        .short  answered - steps, leave_deck - steps, summon - steps

next:
        ldr     r2, =MENU
        ldrh    r0, [r2, #4]
        adds    r0, #4
        strh    r0, [r2, #4]
done:
        pop     {r4-r7}
        pop     {r3}
        bx      r3
finish:
        ldr     r2, =MENU
        ldrb    r0, [r2]
        movs    r1, #2
        bics    r0, r1
        strb    r0, [r2]
        b       done

@ 0: is it allowed at all?
start:
        bl      player_data
        bl      this_turn
        ldrb    r2, [r1, #P_USED]
        cmp     r2, r0
        beq     used
        movs    r0, r6
        ldr     r3, =MAY_SUMMON
        bl      call_r3
        cmp     r0, #0
        beq     cannot
        ldr     r4, =MASK_OF_RESTRICT   @ no Tributes
        movs    r0, #0
        movs    r1, r4
        bl      active
        bne     cannot
        movs    r0, #1
        movs    r1, r4
        bl      active
        bne     cannot
        adr     r3, text_monster
        bl      message
        b       next
used:
        adr     r3, text_used
        b       1f
cannot:
        adr     r3, text_cannot
1:      bl      message
        movs    r0, #3
        bl      sound
        b       finish

        .pool
text_monster:   .asciz  "Select a Convergence Monster to Special Summon."
        .align  2
text_used:      .asciz  "You have already Convergence Summoned this turn."
        .align  2
text_cannot:    .asciz  "You cannot Convergence Summon now."
        .align  2

@ 1: the list for choosing from the Fusion Deck. Card 0 makes the game leave it empty.
open_list:
        movs    r0, r6
        movs    r1, #1
        negs    r1, r1
        movs    r2, #0
        movs    r3, #0
        ldr     r4, =OPEN_LIST
        bl      call_r4
        bl      fill_list
        b       next

@ 2: a card was chosen
picked:
        ldr     r1, =LIST_CURSOR
        ldrh    r0, [r1]
        ldrb    r1, [r1, #2]
        lsls    r1, r1, #31
        lsrs    r1, r1, #31
        adds    r0, r0, r1
        lsls    r0, r0, #3
        ldr     r1, =LIST_CARDS
        adds    r1, r1, r0
        ldr     r0, [r1]
        str     r0, [r7, #W_ENTRY]
        ldr     r2, [r1, #4]
        str     r2, [r7, #W_ENTRY + 4]
        lsls    r0, r0, #17
        lsrs    r0, r0, #17
        strh    r0, [r7, #W_CARD]
        bl      find_monster
        beq     stop
        movs    r3, r0
        adds    r3, #M_PROMPT
        bl      message
        movs    r0, #0
        strb    r0, [r7, #W_CHOSEN]
        b       next

@ 3: the player moves the cursor over the field; A chooses or takes back, B ends
choose:
        movs    r4, #0                  @ mark the chosen ones, like a card's equips
1:      ldrb    r0, [r7, #W_CHOSEN]
        lsrs    r0, r4
        lsls    r0, r0, #31
        beq     2f
        lsls    r0, r4, #8
        orrs    r0, r6
        movs    r1, r0
        movs    r2, #MARKER / 2
        lsls    r2, r2, #1
        ldr     r3, =MARK_ZONE
        bl      call_r3
2:      adds    r4, #1
        cmp     r4, #5
        blo     1b
        ldr     r0, =KEYS
        ldrh    r0, [r0]
        lsls    r0, r0, #30
        bpl     1f
        movs    r0, #2                  @ B
        bl      sound
stop:   b       finish
1:      movs    r0, #0xF0               @ your monster zones
        ldr     r3, =MOVE_CURSOR
        bl      call_r3
        cmp     r0, #0
        beq     to_done
        ldr     r4, =FIELD_CURSOR
        ldr     r0, [r4]
        cmp     r0, r6
        bne     refuse
        ldr     r0, [r4, #4]
        cmp     r0, #0
        bne     refuse
        ldr     r4, [r4, #8]            @ r4 = zone
        movs    r0, r4
        bl      may_be_tributed
        beq     refuse
        movs    r0, #1
        lsls    r0, r4
        ldrb    r1, [r7, #W_CHOSEN]
        eors    r1, r0
        strb    r1, [r7, #W_CHOSEN]
        movs    r0, #1
        bl      sound
        bl      count_chosen
        movs    r4, r0
        ldrh    r0, [r7, #W_CARD]
        bl      find_monster
        ldrb    r0, [r0, #M_COUNT]
        cmp     r4, r0
        blo     to_done
        bl      materials_match
        beq     no_match
        adr     r0, text_question
        ldr     r3, =QUESTION
        bl      call_r3
        b       next
no_match:
        movs    r0, #0
        strb    r0, [r7, #W_CHOSEN]
        adr     r3, text_no_match
        bl      message
refuse:
        movs    r0, #3
        bl      sound
to_done:
        b       done

@ 4: yes or no. Until here nothing in the duel was changed.
answered:
        ldr     r0, =WINDOW_ANSWER
        ldrh    r0, [r0]
        cmp     r0, #0
        bne     1f
4:      strb    r0, [r7, #W_CHOSEN]
        ldr     r2, =MENU               @ choose again
        ldrh    r0, [r2, #4]
        subs    r0, #4
        strh    r0, [r2, #4]
        b       done
1:      bl      materials_match
        bne     1f
        adr     r3, text_no_match
        bl      message
        movs    r0, #0
        b       4b
1:      movs    r4, #0
2:      ldrb    r0, [r7, #W_CHOSEN]
        lsrs    r0, r4
        lsls    r0, r0, #31
        beq     3f
        movs    r0, r6
        movs    r1, r4
        ldr     r3, =TRIBUTE
        bl      call_r3
3:      adds    r4, #1
        cmp     r4, #5
        blo     2b
        b       next

        .pool
text_question:  .asciz  "Tribute these monsters and Convergence Summon ?"
        .align  2
text_no_match:  .asciz  "These monsters do not match. Select again."
        .align  2

@ 5: the same two commands as Polymerization: show the Fusion Deck, take the card out
leave_deck:
        movs    r0, #0x96
        movs    r1, #0
        movs    r2, #0
        bl      command
        movs    r0, #0xA9
        ldrh    r1, [r7, #W_ENTRY]
        ldrh    r2, [r7, #W_ENTRY + 2]
        bl      command
        b       next

@ 6
summon:
        movs    r0, r6
        movs    r1, r7
        adds    r1, #W_ENTRY
        movs    r2, #1
        ldr     r3, =1 + CONVERGENCE_SUMMON
        ldr     r4, =SPECIAL_SUMMON
        bl      call_r4
        b       next

        .pool

@ ---------------------------------------------------------------- the check

@ "ne" if the chosen monsters, all of them still face-up and yours, have exactly the
@ Attributes or Types the card asks for. The Level does not matter. Changes nothing.
materials_match:
        push    {r4, r5, lr}
        sub     sp, #20                 @ 12: result of MONSTER_NOW, then what is still wanted
        ldrh    r0, [r7, #W_CARD]
        bl      find_monster
        beq     mismatch
        movs    r5, r0
        bl      count_chosen
        ldrb    r1, [r5, #M_COUNT]
        cmp     r0, r1
        bne     mismatch
        ldrh    r0, [r5, #M_COUNT]      @ count and first Attribute
        ldrh    r1, [r5, #M_COUNT + 2]  @ the other two
        lsls    r1, r1, #16
        orrs    r0, r1
        str     r0, [sp, #12]
        movs    r4, #0
next_material:
        ldrb    r0, [r7, #W_CHOSEN]
        lsrs    r0, r4
        lsls    r0, r0, #31
        beq     material_ok
        movs    r0, r4
        bl      may_be_tributed
        beq     mismatch
        movs    r0, r6
        movs    r1, r4
        mov     r2, sp
        movs    r3, #0x1F
        ldr     r5, =MONSTER_NOW
        bl      call_r5
        mov     r1, sp
        ldrb    r5, [r1, #2]
        lsrs    r0, r5, #5              @ its Attribute now
        beq     mismatch
        lsls    r5, r5, #27
        lsrs    r5, r5, #27
        adds    r5, #0x80               @ its Type now
        adds    r1, #13                 @ cross one off
        movs    r2, #3
1:      ldrb    r3, [r1]
        cmp     r3, r0
        beq     2f
        cmp     r3, r5
        beq     2f
        adds    r1, #1
        subs    r2, #1
        bne     1b
        b       mismatch
2:      movs    r3, #0
        strb    r3, [r1]
material_ok:
        adds    r4, #1
        cmp     r4, #5
        blo     next_material
        movs    r0, #1
        b       1f
mismatch:
        movs    r0, #0
1:      add     sp, #20
        cmp     r0, #0
        pop     {r4, r5}
        pop     {r3}
        bx      r3

@ r0 = zone of player r6; r0 = card number and "ne" if a face-up monster is there.
may_be_tributed:
        push    {lr}
        bl      zone_of
        ldrb    r0, [r1, #0xA]
        lsls    r0, r0, #30
        lsrs    r0, r0, #31
        beq     1f
        ldrh    r0, [r1]
        lsls    r0, r0, #17
        lsrs    r0, r0, #17
1:      cmp     r0, #0
        pop     {r1}
        bx      r1

@ r0 = zone of player r6; r1 = its data. Changes r0.
zone_of:
        movs    r1, #ZONE_SIZE
        muls    r0, r1, r0
        ldr     r1, =PLAYER_SIZE
        muls    r1, r6, r1
        adds    r0, r0, r1
        ldr     r1, =ZONES
        adds    r1, r1, r0
        bx      lr

count_chosen:
        ldrb    r1, [r7, #W_CHOSEN]
        movs    r0, #0
1:      lsrs    r1, r1, #1
        bcc     2f
        adds    r0, #1
2:      cmp     r1, #0
        bne     1b
        bx      lr

@ r0 = card number, bit 15 ignored; r0 = its entry and "ne", or 0. Changes r1, r2.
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

        .pool

@ ---------------------------------------------------------------- lists

@ Fills the open list with the Convergence Monsters of player r6's Fusion Deck.
fill_list:
        push    {r4, r5, lr}
        bl      player_data
        ldrb    r5, [r1, #P_FUSION_COUNT]
        ldr     r4, =FUSION_DECK
        adds    r4, r4, r1
1:      subs    r5, #1
        bmi     2f
        ldrh    r0, [r4]
        bl      find_monster
        beq     3f
        bl      add_to_list
3:      adds    r4, #8
        b       1b
2:      pop     {r4, r5}
        pop     {r3}
        bx      r3

@ r4 = card entry. Changes r0-r2.
add_to_list:
        ldr     r2, =LIST_COUNT
        ldrh    r1, [r2]
        adds    r0, r1, #1
        strh    r0, [r2]
        ldr     r2, =LIST_KIND          @ from the Fusion Deck
        movs    r0, #8
        strb    r0, [r2, r1]
        lsls    r1, r1, #3
        ldr     r2, =LIST_CARDS
        adds    r1, r1, r2
        ldr     r0, [r4]
        str     r0, [r1]
        ldr     r0, [r4, #4]
        str     r0, [r1, #4]
        bx      lr

@ The game's lists for Cyber-Stein and Summoner of Illusions, and for Metamorphosis
@ (same Level): "1 Fusion Monster". A Convergence Monster is not one.
@ [sp, 8] = player, [sp, 0xC] = Level.
list_any_level:
        movs    r7, #0
        b       1f
list_same_level:
        ldr     r7, [sp, #0xC]
1:      ldr     r0, [sp, #8]
        movs    r1, #1
        ands    r0, r1
        ldr     r1, =PLAYER_SIZE
        muls    r0, r1, r0
        ldr     r4, =PLAYER
        adds    r4, r4, r0
        ldrb    r5, [r4, #P_FUSION_COUNT]
        ldr     r0, =FUSION_DECK
        adds    r4, r4, r0
2:      subs    r5, #1
        bmi     4f
        ldrh    r0, [r4]
        bl      find_monster
        bne     3f
        cmp     r7, #0
        beq     5f
        ldrh    r0, [r4]
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r1, =0x08663A00
        ldr     r0, [r1, r0]
        lsls    r0, r0, #3
        lsrs    r0, r0, #28
        cmp     r0, r7
        bne     3f
5:      bl      add_to_list
3:      adds    r4, #8
        b       2b
4:      ldr     r3, =0x0805E0C7
        bx      r3

@ May Cyber-Stein's effect be used? The game only counts the Fusion Deck, and the list
@ above would then be empty. r0 = its chain entry.
cyber_stein_allowed:
        push    {r4, r5, r6, lr}        @ the replaced instructions
        adds    r4, r0, #0
        push    {r1, r4}
        ldrb    r6, [r4, #2]
        movs    r0, #1
        ands    r6, r0
        bl      player_data
        ldrb    r5, [r1, #P_FUSION_COUNT]
        ldr     r4, =FUSION_DECK
        adds    r4, r4, r1
1:      subs    r5, #1
        bmi     2f
        ldrh    r0, [r4]
        adds    r4, #8
        bl      find_monster
        bne     1b
2:      pop     {r1, r4}
        cmp     r5, #0
        bge     3f
        movs    r0, #0
        pop     {r4, r5, r6}
        pop     {r3}
        bx      r3
3:      ldr     r0, =KONAMI_IDS
        ldrh    r2, [r4]
        ldr     r3, =0x0803E9A9
        bx      r3

@ Jumped to from 0x08070FB8 for every summon in the game: the monster is on the field,
@ the players have not been given the chance to answer yet. From here on this turn's
@ Convergence Summon is used, whatever they answer. The monster's zone keeps the mark for
@ its Arrival Effect: if an answer removes the monster, the mark goes with it. The effect
@ is not queued yet; then Solemn Judgment and others could not answer the summon any more.
@ sb = card number, r8 = 1 if face-up, r5 = event number.
monster_arrived:
        push    {r4, r5, r6}
        ldr     r4, =SUMMON
        ldrh    r0, [r4, #SUMMON_FLAGS]
        ldr     r1, =CONVERGENCE_SUMMON
        movs    r2, r0
        tst     r0, r1
        beq     1f
        bics    r2, r1
        strh    r2, [r4, #SUMMON_FLAGS]
        ldrb    r5, [r4]
        lsls    r6, r5, #31
        lsrs    r6, r6, #31             @ player
        bl      player_data
        bl      this_turn
        strb    r0, [r1, #P_USED]       @ the one of this turn is used
        lsls    r0, r5, #26
        lsrs    r0, r0, #27             @ zone
        bl      zone_of
        movs    r0, #ARRIVED
        adds    r1, #Z_ARRIVED
        ldrb    r2, [r1]
        orrs    r0, r2
        strb    r0, [r1]
1:      pop     {r4, r5, r6}
        mov     r2, r8                  @ the replaced instructions
        cmp     r2, #0
        beq     2f
        ldr     r0, =SUMMON
        ldr     r3, =0x08070FC1
        bx      r3
2:      ldr     r3, =0x08070FCB
        bx      r3

@ Jumped to from 0x080342E0 in the duel's main loop: nothing is being carried out, no chain
@ is left and nobody has an answer left. Monsters still marked were summoned successfully:
@ queue their Arrival Effects (arrival.s). The summon's own menu step cannot do this: a card
@ used in answer takes over the menu.
answers_over:
        push    {r4-r7}
        ldr     r0, =MENU
        ldrb    r0, [r0]
        lsls    r0, r0, #30
        bmi     3f                      @ the player's action is not finished
        movs    r7, #0                  @ found one?
        movs    r6, #1
1:      movs    r4, #4
2:      movs    r0, r4
        bl      zone_of
        movs    r5, r1
        adds    r5, #Z_ARRIVED
        ldrb    r0, [r5]
        cmp     r0, #ARRIVED
        blo     4f
        lsls    r0, r0, #25             @ take the mark away
        lsrs    r0, r0, #25
        strb    r0, [r5]
        movs    r0, r4
        bl      may_be_tributed
        beq     4f
        movs    r5, r0
        bl      find_monster
        beq     4f
        movs    r0, r5
        lsls    r1, r4, #16
        orrs    r0, r1
        lsls    r1, r6, #31
        orrs    r0, r1
        ldr     r1, =(2 << 21) | (0x22 << 25)
        orrs    r0, r1
        movs    r1, #0
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
        movs    r7, #1
4:      subs    r4, #1
        bpl     2b
        subs    r6, #1
        bpl     1b
        cmp     r7, #0
        beq     3f
        pop     {r4-r7}
        ldr     r3, =0x08034421         @ the loop's end for "busy"
        bx      r3
3:      pop     {r4-r7}
        ldr     r0, =0x020154F0         @ the replaced instructions
        ldrb    r0, [r0]
        cmp     r0, #6
        bgt     5f
        ldr     r3, =0x080342E9
        bx      r3
5:      ldr     r3, =0x080343C5
        bx      r3

@ ---------------------------------------------------------------- small helpers

@ r1 = player r6's data
player_data:
        ldr     r1, =PLAYER_SIZE
        muls    r1, r6, r1
        ldr     r0, =PLAYER
        adds    r1, r1, r0
        bx      lr

@ r0 = 1-255 for this turn. Changes r2.
this_turn:
        ldr     r0, =TURN_COUNT
        ldrh    r0, [r0]
1:      subs    r0, #255
        bpl     1b
        adds    r0, #255 + 1 - 128      @ in two steps, too big for one
        adds    r0, #128
        lsls    r0, r0, #24
        lsrs    r0, r0, #24
        bx      lr

active:
        push    {lr}
        ldr     r3, =ACTIVE
        bl      call_r3
        cmp     r0, #0
        pop     {r3}
        bx      r3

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

sound:
        ldr     r3, =SOUND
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

        .align  2
        .pool

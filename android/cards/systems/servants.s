@ The Skull Servants: Bone Mouse, Clown Zombie and Lord of the Skull Servants.
@
@ They follow cards the game already has: Bone Mouse is queued like Sangan and searches
@ like it, Clown Zombie is queued like Senju of the Thousand Hands and summons like Spear
@ Cretin, always in face-up Defense Position. Both queue ordinary chain links; the game
@ then calls the routines here every frame, and they return the number of the next step.
@
@ Two of the places entered are used by our other code too: we run first and go on there.
@ make_patch.py fills in the placeholders and checks the cards. Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set NEXT_GRAVE, 0x4B1D4B20     @ placeholders: what else is entered from there
        .set NEXT_ATK,   0x4B1D4B21

        .set SKULL_SERVANT, 0x0FBE      @ Konami IDs
        .set CLOWN_ZOMBIE,  0x1008
        .set LORD,          0x1021      @ "Dark Plant"
        .set BONE_MOUSE,    0x11CA

        .set KONAMI_IDS, 0x08099A64
        .set PLAYER,     0x0201BFB4
        .set PLAYER_SIZE, 0x13C4
        .set P_HAND_COUNT, 2
        .set P_GRAVE_COUNT, 4
        .set HAND,       0x6A4          @ from PLAYER, 8 bytes per card
        .set GRAVE,      0xBA4
        .set STEP,       0x0201AA44     @ u8, 0x80 at the first call
        .set EVENT,      0x0201AAF6     @ u16, the latest event
        .set WINDOW_ANSWER, 0x0201E80C

        .set QUEUE_TRIGGER, 0x0803203D  @ (card | zone<<16 | place<<21 | event<<25 | player<<31, data)
        .set FROM_DECK,  0x0802CE0D     @ (player, Konami ID): to the hand; 0 = not there
        .set COMMAND,    0x080311A5
        .set MAY_SUMMON, 0x0805F035     @ (player)
        .set FREE_ZONE,  0x08018A29     @ (player) = zone or -1
        .set SUMMON_AS,  0x080716A5     @ (player, card entry, face-up, Defense, [sp] flags)
        .set QUESTION,   0x08079EC9     @ (text)

        .set BY_EFFECT,  0x0802A7D7     @ who calls 0x0805EEB8, see abyssal_collector.s
        .set BY_TRIBUTE, 0x0802B733
        .set BY_COST,    0x0802B9C9
        .set BY_BATTLE,  0x0802C00B

        b       sent_to_grave
        nop
        b       lord_atk
        nop
        b       normal_summoned
        nop
        b       mouse
        nop
        b       clown
        nop

@ ------------------------------------------------ Bone Mouse

@ In front of 0x0805EEB8: a card goes to the Graveyard. As with Sangan the owner gets the
@ effect, and it counts whether the card was face-up or not.
sent_to_grave:
        push    {r0, r1, r4-r7, lr}
        mov     r2, lr
        mov     r4, r8                  @ r4 = zone
        movs    r1, #0x18               @ r1 = event
        ldr     r3, =BY_EFFECT
        cmp     r2, r3
        bne     1f
        mov     r5, sl
        ldr     r0, =EVENT
        ldrh    r0, [r0]
        cmp     r0, #0x17
        bne     read_card
        movs    r1, #0x17
        b       read_card
1:      ldr     r3, =BY_BATTLE
        cmp     r2, r3
        bne     1f
        cmp     r7, #0
        bne     not_mouse
        movs    r5, r6                  @ already read by the caller
        ldr     r0, =EVENT
        ldrh    r0, [r0]
        movs    r1, #0x3F
        ands    r1, r0
        b       known
1:      mov     r5, r9
        ldr     r3, =BY_COST
        cmp     r2, r3
        beq     read_card
        ldr     r3, =BY_TRIBUTE
        cmp     r2, r3
        bne     not_mouse
        movs    r4, r7
read_card:
        ldrh    r5, [r5]                @ r5 = card number, bit 15 = its owner
known:
        cmp     r4, #4
        bhi     not_mouse
        movs    r0, r5
        bl      id_of
        ldr     r2, =BONE_MOUSE
        cmp     r0, r2
        bne     not_mouse
        movs    r0, #3                  @ the Graveyard
        lsls    r0, r0, #21
        lsls    r1, r1, #25
        orrs    r0, r1
        lsls    r4, r4, #16
        orrs    r0, r4
        lsls    r1, r5, #17
        lsrs    r1, r1, #17
        orrs    r0, r1
        lsrs    r1, r5, #15
        lsls    r1, r1, #31
        orrs    r0, r1
        movs    r1, #0
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
not_mouse:
        pop     {r0, r1, r4-r7}
        pop     {r3}
        mov     lr, r3
        ldr     r3, =NEXT_GRAVE
call_r3:
        bx      r3

mouse:
        push    {r4, lr}
        ldrb    r1, [r0, #4]            @ negated
        lsls    r1, r1, #29
        bmi     1f
        ldrb    r4, [r0, #2]
        lsls    r4, r4, #31
        lsrs    r4, r4, #31             @ player
        movs    r0, r4
        ldr     r1, =SKULL_SERVANT
        ldr     r3, =FROM_DECK
        bl      call_r3
        cmp     r0, #0
        beq     1f
        movs    r0, #0x3F               @ shuffle
        movs    r1, #0
        movs    r2, #0
        bl      command
1:      movs    r0, #0
        pop     {r4}
        pop     {r3}
        bx      r3

@ ------------------------------------------------ Lord of the Skull Servants

@ As `resonance` in arrival.s: the game works out a face-up monster. sb bit 0 = ATK is
@ asked for, sl = result, starting with the card number; [sp, 0x24] ATK bonus,
@ [sp, 0x2C] player. r0-r7 are free.
lord_atk:
        mov     r0, sb
        lsls    r0, r0, #31
        beq     3f
        mov     r1, sl
        ldrh    r0, [r1]
        bl      id_of
        ldr     r2, =LORD
        cmp     r0, r2
        bne     3f
        ldr     r0, [sp, #0x2C]
        bl      player_data
        ldrb    r4, [r0, #P_GRAVE_COUNT]
        ldr     r1, =GRAVE
        adds    r5, r0, r1
        movs    r6, #0
        ldr     r7, =600
1:      subs    r4, #1
        bmi     2f
        ldrh    r0, [r5]
        adds    r5, #8
        bl      id_of
        ldr     r1, =SKULL_SERVANT
        cmp     r0, r1
        beq     4f
        ldr     r1, =BONE_MOUSE
        cmp     r0, r1
        bne     1b
4:      adds    r6, r6, r7
        b       1b
2:      ldr     r0, [sp, #0x24]
        adds    r0, r0, r6
        str     r0, [sp, #0x24]
3:      ldr     r3, =NEXT_ATK
        bx      r3

@ ------------------------------------------------ Clown Zombie

@ At 0x0806F92C: a monster was Normal Summoned and nothing stopped it. r6 = the summon:
@ +0 bit 0 player, bits 1-5 zone; +3 bit 7 and +4 card number.
normal_summoned:
        push    {r4}
        ldrh    r4, [r6, #4]
        lsls    r4, r4, #17
        lsrs    r4, r4, #16
        ldrb    r0, [r6, #3]
        lsrs    r0, r0, #7
        orrs    r4, r0
        movs    r0, r4
        bl      id_of
        ldr     r2, =CLOWN_ZOMBIE
        cmp     r0, r2
        bne     1f
        ldrb    r1, [r6]
        lsls    r2, r1, #26
        lsrs    r2, r2, #27             @ zone
        lsls    r1, r1, #31
        lsls    r0, r2, #16
        orrs    r0, r1
        orrs    r0, r4
        movs    r3, #0x92               @ on the field, event 0x12
        lsls    r3, r3, #21
        orrs    r0, r3
        lsrs    r1, r1, #31
        lsls    r2, r2, #8
        orrs    r1, r2
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
1:      pop     {r4}
        ldr     r2, =KONAMI_IDS         @ the replaced instructions
        ldrb    r3, [r6, #3]
        lsrs    r1, r3, #7
        ldr     r0, =0x7FFF
        ldr     r3, =0x0806F935
        bx      r3

@ 0x80: is there one? 0x7F: the answer for the hand, 0x7E: for the Graveyard.
clown:
        push    {r4-r7, lr}
        ldrb    r1, [r0, #4]            @ negated
        lsls    r1, r1, #29
        bmi     clown_over
        ldrb    r6, [r0, #2]
        lsls    r6, r6, #31
        lsrs    r6, r6, #31             @ r6 = player
        ldr     r0, =STEP
        ldrb    r7, [r0]
        cmp     r7, #0x80
        beq     1f
        ldr     r0, =WINDOW_ANSWER
        ldrh    r0, [r0]
        cmp     r7, #0x7F
        beq     hand_answered
        cmp     r7, #0x7E
        bne     clown_over
        cmp     r0, #0
        beq     clown_over
        b       from_grave
hand_answered:
        cmp     r0, #0
        beq     try_grave
        b       from_hand
1:      movs    r0, r6
        ldr     r3, =MAY_SUMMON
        bl      call_r3
        cmp     r0, #0
        beq     clown_over
        movs    r0, r6
        ldr     r3, =FREE_ZONE
        bl      call_r3
        adds    r0, #1
        beq     clown_over
        ldr     r0, =HAND
        movs    r1, #P_HAND_COUNT
        bl      find_servant
        beq     try_grave
        cmp     r6, #0                  @ the computer does not ask itself
        bne     from_hand
        adr     r0, text_hand
        movs    r7, #0x7F
        b       ask
try_grave:
        ldr     r0, =GRAVE
        movs    r1, #P_GRAVE_COUNT
        bl      find_servant
        beq     clown_over
        cmp     r6, #0
        bne     from_grave
        adr     r0, text_grave
        movs    r7, #0x7E
ask:    ldr     r3, =QUESTION
        bl      call_r3
        movs    r0, r7
        b       clown_end

from_hand:
        ldr     r0, =HAND
        movs    r1, #P_HAND_COUNT
        movs    r5, #0x8E
        movs    r7, #0
        b       2f
from_grave:
        ldr     r0, =GRAVE
        movs    r1, #P_GRAVE_COUNT
        movs    r5, #0xA0
        movs    r7, #0x20
2:      bl      find_servant
        beq     clown_over
        sub     sp, #12
        ldr     r1, [r0]                @ taking it out moves the others: keep a copy
        str     r1, [sp, #4]
        ldr     r1, [r0, #4]
        str     r1, [sp, #8]
        ldrh    r1, [r0]
        ldrh    r2, [r0, #2]
        movs    r0, r5
        movs    r4, r6
        bl      command
        str     r7, [sp]
        movs    r0, r6
        add     r1, sp, #4
        movs    r2, #1
        movs    r3, #1
        ldr     r4, =SUMMON_AS
        bl      call_r4
        add     sp, #12
clown_over:
        movs    r0, #0
clown_end:
        pop     {r4-r7}
        pop     {r3}
        bx      r3

        .pool
text_hand:      .asciz  "Special Summon \"Skull Servant\" from your hand?"
        .align  2
text_grave:     .asciz  "Special Summon \"Skull Servant\" from your Graveyard?"
        .align  2

@ r0 = pile, r1 = place of its count: the first Skull Servant's entry of player r6, or
@ "eq" and 0.
find_servant:
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        movs    r0, r6
        bl      player_data
        adds    r4, r4, r0
        ldrb    r5, [r0, r5]
1:      subs    r5, #1
        bmi     2f
        ldrh    r0, [r4]
        bl      id_of
        ldr     r1, =SKULL_SERVANT
        cmp     r0, r1
        beq     3f
        adds    r4, #8
        b       1b
2:      movs    r4, #0
3:      movs    r0, r4
        pop     {r4, r5}
        pop     {r3}
        cmp     r0, #0
        bx      r3

@ r0 = card number, bit 15 ignored; r0 = its Konami ID. Changes r2 only.
id_of:
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r2, =KONAMI_IDS
        ldrh    r0, [r2, r0]
        bx      lr

player_data:                            @ changes r1
        ldr     r1, =PLAYER_SIZE
        muls    r0, r1, r0
        ldr     r1, =PLAYER
        adds    r0, r0, r1
        bx      lr

command:                                @ r0 = number, r1, r2; r4 = player
        push    {r4, lr}
        lsls    r3, r4, #15
        orrs    r0, r3
        movs    r3, #0
        ldr     r4, =COMMAND
        bl      call_r4
        pop     {r4}
        pop     {r3}
        bx      r3

call_r4: bx     r4

        .align  2
        .pool

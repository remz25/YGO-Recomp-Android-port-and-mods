@ Abyssal Collector: "When another monster is sent from your field to your
@ Graveyard, gain 300 Life Points. This effect can only activate once per turn."
@
@ The first routine runs in front of 0x0805EEB8, which the game calls for every
@ card that goes to the Graveyard. The return address tells the four calls that
@ mean "from the field" from the others. The second, at RESOLVE, is the card's
@ entry in the effect table.
@
@ Each copy remembers its use in its own zone, byte +0x97, bits 2-7, which the
@ game does not use: 0 = not used, 1-62 = the turn it was used, 63 = leaving. The
@ game clears the zone when a card is placed, and saves it with the duel.
@ Build: ./build.sh. make_patch.py replaces CARD_ID with the slot's Konami ID.

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set CARD_ID,    0x4B1D4B1D     @ placeholder
        .set KONAMI_IDS, 0x08099A64     @ u16 per card
        .set CARD_STATS, 0x08663A00     @ used by the replaced instructions
        .set ZONES,      0x0201BFD0     @ + player * 0x13C4 + zone * 0x98
        .set TURN_COUNT, 0x0201E780
        .set WAITING,    0x0201A660     @ waiting triggers, 20 bytes each
        .set WAITING_COUNT, 0x0201AA24
        .set GAIN,       300
        .set QUEUE_TRIGGER, 0x0803203D  @ (card | zone<<16 | place<<21 | event<<25 | player<<31, 0)
        .set GAIN_LP,    0x0802D159     @ (player, amount)
        .set BACK,       0x0805EEC1
        .set BY_EFFECT,  0x0802A7D7     @ return addresses of the four calls
        .set BY_TRIBUTE, 0x0802B733
        .set BY_COST,    0x0802B9C9
        .set BY_BATTLE,  0x0802C00B
        .set ON_FIELD_LEFT,   (2 << 21) | (0x22 << 25)  @ place 2 = field, event 0x22
        .set ON_FIELD_BATTLE, (2 << 21) | (0x17 << 25)  @ event 0x17, battle finished

@ r0 = player whose field it was, r1 = card number. The zone and the zone's
@ contents are in registers that differ by caller.
        push    {r0, r1, r4-r7, lr}
        mov     r2, lr
        mov     r4, r8                  @ r4 = zone
        ldr     r3, =BY_EFFECT
        cmp     r2, r3
        bne     1f
        mov     r5, sl
        b       read_card
1:      ldr     r3, =BY_BATTLE
        cmp     r2, r3
        bne     1f
        movs    r5, r6                  @ already read by the caller
        ldr     r7, =ON_FIELD_BATTLE
        b       known
1:      mov     r5, r9
        ldr     r3, =BY_COST
        cmp     r2, r3
        beq     read_card
        ldr     r3, =BY_TRIBUTE
        cmp     r2, r3
        bne     out
        movs    r4, r7
read_card:
        ldrh    r5, [r5]                @ r5 = card number, bit 15 = its owner
        ldr     r7, =ON_FIELD_LEFT
known:
        cmp     r4, #4                  @ only the monster zones
        bhi     out
        movs    r6, #1
        ands    r6, r0                  @ r6 = player
        push    {r7}                    @ [sp] = place and event

        movs    r0, r5
        bl      is_collector
        bne     others
@ A Collector is leaving. Mark it, so that it cannot react to monsters that leave
@ together with it, and take back its trigger if that is still waiting.
        movs    r0, r4
        bl      zone_address
        ldrh    r1, [r0]
        cmp     r1, r5
        bne     1f
        adds    r0, #0x97
        ldrb    r1, [r0]
        movs    r2, #0xFC
        orrs    r1, r2
        strb    r1, [r0]
1:      bl      cancel_waiting

others:
        lsrs    r0, r5, #15             @ "to your Graveyard": you must own it
        cmp     r0, r6
        bne     finished
        movs    r5, #0                  @ r5 = zone looked at
next_zone:
        cmp     r5, r4                  @ "another monster"
        beq     skip
        movs    r0, r5
        bl      zone_address
        movs    r7, r0
        ldrh    r0, [r7]
        bl      is_collector
        bne     skip
        ldrb    r0, [r7, #0xA]          @ face-up
        lsls    r0, r0, #30
        bpl     skip
        adds    r7, #0x95
        ldrb    r0, [r7]                @ its effect is switched off
        lsls    r0, r0, #28
        bmi     skip
        ldr     r0, =TURN_COUNT
        ldrh    r0, [r0]
1:      subs    r0, #62
        bpl     1b
        adds    r0, #63                 @ this turn, 1-62
        ldrb    r1, [r7, #2]
        lsrs    r2, r1, #2
        cmp     r2, #63                 @ leaving itself
        beq     skip
        cmp     r2, r0                  @ used this turn
        beq     skip
        lsls    r1, r1, #30
        lsrs    r1, r1, #30
        lsls    r0, r0, #2
        orrs    r0, r1
        strb    r0, [r7, #2]
        subs    r7, #0x95
        ldrh    r0, [r7]
        lsls    r0, r0, #17
        lsrs    r0, r0, #17
        lsls    r1, r5, #16
        orrs    r0, r1
        lsls    r1, r6, #31
        orrs    r0, r1
        ldr     r1, [sp]
        orrs    r0, r1
        movs    r1, #0
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
skip:
        adds    r5, #1
        cmp     r5, #4
        bls     next_zone
finished:
        pop     {r7}
out:
        pop     {r0, r1, r4-r7}
        pop     {r3}
        mov     lr, r3
        push    {r4, r5, r6, lr}        @ the four replaced instructions
        adds    r5, r0, #0
        lsls    r1, r1, #0x10
        ldr     r0, =CARD_STATS
        ldr     r3, =BACK
call_r3:
        bx      r3

@ r0 = card number, bit 15 ignored. "eq" if it is this card. Changes r0-r2.
is_collector:
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r1, =KONAMI_IDS
        ldrh    r0, [r1, r0]
        ldr     r1, =CARD_ID
        cmp     r0, r1
        bx      lr

@ r0 = zone, r6 = player; returns the zone's address. Changes r1.
zone_address:
        movs    r1, #0x98
        muls    r0, r1, r0
        ldr     r1, =ZONES
        adds    r0, r0, r1
        cmp     r6, #0
        beq     1f
        ldr     r1, =0x13C4
        adds    r0, r0, r1
1:      bx      lr

@ Removes the waiting triggers of card r5 in zone r4 of player r6.
cancel_waiting:
        push    {r4, r5, lr}
        lsls    r5, r5, #17
        lsrs    r5, r5, #17
        lsls    r4, r4, #4              @ entry +2: player, place << 1, zone << 4
        orrs    r4, r6
        movs    r0, #2 << 1
        orrs    r4, r0
        ldr     r3, =WAITING
        movs    r2, #0
1:      ldr     r0, =WAITING_COUNT
        ldrh    r0, [r0]
        cmp     r2, r0
        bhs     4f
        ldrh    r0, [r3]
        cmp     r0, r5
        bne     3f
        ldrh    r0, [r3, #2]
        lsls    r0, r0, #22
        lsrs    r0, r0, #22
        cmp     r0, r4
        bne     3f
        ldr     r0, =WAITING_COUNT
        ldrh    r1, [r0]
        subs    r1, #1
        strh    r1, [r0]
        subs    r1, r1, r2              @ move the later ones down
        movs    r0, #5
        muls    r1, r0, r1
        push    {r3}
2:      subs    r1, #1
        bmi     5f
        ldr     r0, [r3, #20]
        str     r0, [r3]
        adds    r3, #4
        b       2b
5:      pop     {r3}
        b       1b
3:      adds    r2, #1
        adds    r3, #20
        b       1b
4:      pop     {r4, r5}
        pop     {r0}
        bx      r0

        .pool

@ r0 = own chain entry; returns 0 when finished.
        .org    0x1C0
RESOLVE:
        push    {lr}
        ldrb    r1, [r0, #4]            @ negated
        lsls    r1, r1, #29
        bmi     resolved
        ldrb    r1, [r0, #2]
        movs    r0, #1
        ands    r0, r1                  @ you
        ldr     r1, =GAIN
        ldr     r3, =GAIN_LP
        bl      call_r3
resolved:
        movs    r0, #0
        pop     {r1}
        bx      r1

        .pool

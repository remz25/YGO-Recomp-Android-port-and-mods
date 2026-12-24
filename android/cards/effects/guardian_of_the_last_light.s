@ Guardian of the Last Light: "If another monster you control is destroyed and
@ sent to the Graveyard by an opponent's card effect, gain 1000 Life Points."
@
@ The first routine runs in front of 0x0805ECE8. The game calls it from
@ 0x0802A7C2 for every monster that an effect destroys and sends to the
@ Graveyard. The second, at RESOLVE, is the card's entry in the effect table.
@
@ Whose effect it was: normally that of the last entry of the chain, because the
@ entry that is being carried out is always the last one. The game also destroys
@ cards outside a chain, or as a side effect inside one; SITES lists those calls.
@ A call outside a chain that is not listed counts as "not the opponent's".
@
@ Each copy keeps the chain position of the last effect it reacted to in its own
@ zone, byte +0x97, bits 2-7, which the game does not use (62 = outside a chain,
@ 63 = this copy is leaving). That is how one card that destroys several monsters
@ gives 1000 in total, and two cards in one chain give 1000 each.
@ Build: ./build.sh. make_patch.py replaces CARD_ID with the slot's Konami ID.

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set CARD_ID,    0x4B1D4B1D     @ placeholder
        .set KONAMI_IDS, 0x08099A64     @ u16 per card
        .set ZONES,      0x0201BFD0     @ + player * 0x13C4 + zone * 0x98
        .set CHAIN,      0x0201A8E0     @ 20 bytes each
        .set CHAIN_COUNT, 0x0201AA20
        .set WAITING,    0x0201A660     @ waiting triggers, 20 bytes each
        .set WAITING_COUNT, 0x0201AA24
        .set SUMMONED,   0x02021C20     @ the monster just summoned, bit 0 = player
        .set GAIN,       1000
        .set COUNT_ACTIVE,  0x08018299  @ (player, Konami ID) -> face-up copies
        .set QUEUE_TRIGGER, 0x0803203D  @ (card | zone<<16 | place<<21 | event<<25 | player<<31, 0)
        .set GAIN_LP,    0x0802D159     @ (player, amount)
        .set BACK,       0x0805ECF1
        .set DESTROYED,  0x0802A7C7     @ return address: destroyed by an effect
        .set DIRECTLY,   0x0802A9E7     @ return address one level up: not because a linked card left
        .set ON_FIELD,   (2 << 21) | (0x22 << 25)       @ place 2 = field, event 0x22

@ How to find out whose effect it is, for the list SITES:
        .set NEVER,      0              @ the monster's own effect, own card, or no effect
        .set ALWAYS,     1
        .set CARD_1,     2              @ the opponent controls this card, see CARDS
        .set CARD_2,     3
        .set CARD_3,     4
        .set WHO_SUMMONED, 5            @ the player of the monster just summoned
        .set REGISTER,   0x40           @ + position in the frame: r8 r9 r10 r4 r5 r6 r7
        .set OTHER,      0x20           @ + REGISTER: the other player

@ The caller holds r4 = player who controlled the monster, r8 = its zone,
@ r10 = the zone's address. Its stack frame is 36 bytes, with its own return
@ address at +32. Above it: the frame of 0x0802A9A0 with the registers of the
@ code that ordered the destruction, r8 r9 r10 r4 r5 r6 r7, and the address of
@ that code.
        push    {r0, r1, r4-r7, lr}     @ 28 bytes
        mov     r2, lr
        ldr     r3, =DESTROYED
        cmp     r2, r3
        bne     out
        mov     r5, r8                  @ r5 = zone
        cmp     r5, #4
        bhi     out
        movs    r6, #1
        ands    r6, r4                  @ r6 = player
        mov     r7, sl
        ldrh    r0, [r7]
        bl      is_guardian
        bne     1f
@ A Guardian is being destroyed. Mark it, so that it does not react to monsters
@ destroyed together with it, and take back its trigger if the same card caused it.
        bl      cause
        movs    r4, r0
        movs    r1, #0x97
        ldrb    r2, [r7, r1]
        lsrs    r3, r2, #2
        movs    r0, #0xFC
        orrs    r2, r0
        strb    r2, [r7, r1]
        cmp     r3, r4
        bne     1f
        bl      find_waiting
        beq     1f
        bl      remove_waiting
1:
        ldr     r0, [sp, #28 + 32]
        ldr     r1, =DIRECTLY
        cmp     r0, r1
        bne     out
        bl      opponents_effect
        beq     out
        bl      cause
        movs    r4, r0                  @ r4 = cause
        movs    r5, #0                  @ r5 = zone looked at
next_zone:
        cmp     r5, r8                  @ "another monster"
        beq     skip
        movs    r0, #0x98
        muls    r0, r5, r0
        ldr     r7, =ZONES
        adds    r7, r7, r0
        cmp     r6, #0
        beq     1f
        ldr     r0, =0x13C4
        adds    r7, r7, r0
1:      ldrh    r0, [r7]
        bl      is_guardian
        bne     skip
        ldrb    r0, [r7, #0xA]          @ face-up
        lsls    r0, r0, #30
        bpl     skip
        movs    r1, #0x95
        ldrb    r0, [r7, r1]            @ its effect is switched off
        lsls    r0, r0, #28
        bmi     skip
        movs    r1, #0x97
        ldrb    r0, [r7, r1]
        lsrs    r0, r0, #2
        cmp     r0, #63                 @ leaving itself
        beq     skip
        cmp     r0, r4                  @ already reacted to this card
        bne     1f
        bl      find_waiting
        bne     skip
1:      movs    r1, #0x97
        ldrb    r0, [r7, r1]
        lsls    r0, r0, #30
        lsrs    r0, r0, #30
        lsls    r2, r4, #2
        orrs    r0, r2
        strb    r0, [r7, r1]
        ldrh    r0, [r7]
        lsls    r0, r0, #17
        lsrs    r0, r0, #17
        lsls    r1, r5, #16
        orrs    r0, r1
        lsls    r1, r6, #31
        orrs    r0, r1
        ldr     r1, =ON_FIELD
        orrs    r0, r1
        movs    r1, #0
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
skip:
        adds    r5, #1
        cmp     r5, #4
        bls     next_zone
out:
        pop     {r0, r1, r4-r7}
        pop     {r3}
        mov     lr, r3
        push    {r4, r5, r6, r7, lr}    @ the four replaced instructions
        adds    r5, r0, #0
        adds    r6, r1, #0
        ldr     r7, =0x14BF
        ldr     r3, =BACK
call_r3:
        bx      r3

@ r0 = card number, bit 15 ignored. "eq" if it is this card. Changes r0, r1.
is_guardian:
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r1, =KONAMI_IDS
        ldrh    r0, [r1, r0]
        ldr     r1, =CARD_ID
        cmp     r0, r1
        bx      lr

@ r0 = which effect is being carried out: its chain position, 62 outside a chain.
cause:
        ldr     r0, =CHAIN_COUNT
        ldrh    r0, [r0]
        cmp     r0, #0
        bne     1f
        movs    r0, #62
1:      bx      lr

@ "ne" if the monster of player r6 is being destroyed by the opponent's effect.
@ Called with the registers of the hook on the stack. Changes r0-r4, r7.
opponents_effect:
        push    {lr}
        .set FRAME, 4 + 28 + 36         @ from sp to the frame of 0x0802A9A0
        ldr     r0, [sp, #FRAME + 28]
        lsls    r0, r0, #8
        lsrs    r0, r0, #8
        adr     r1, SITES
1:      ldmia   r1!, {r2}
        cmp     r2, #0
        beq     by_chain
        lsls    r3, r2, #8
        lsrs    r3, r3, #8
        cmp     r3, r0
        bne     1b
        lsrs    r2, r2, #24             @ the rule
        beq     no
        cmp     r2, #ALWAYS
        beq     yes
        cmp     r2, #WHO_SUMMONED
        beq     2f
        cmp     r2, #REGISTER
        bhs     3f
        lsls    r2, r2, #1              @ the opponent controls a face-up copy of a card
        adr     r1, CARDS
        ldrh    r1, [r1, r2]
        movs    r0, #1
        subs    r0, r0, r6
        ldr     r3, =COUNT_ACTIVE
        bl      call_r3
        cmp     r0, #0
        pop     {r1}
        bx      r1
2:      ldr     r0, =SUMMONED
        ldrb    r0, [r0]
        b       player_in_r0
3:      lsls    r3, r2, #27             @ a register of the code that ordered it
        lsrs    r3, r3, #25
        add     r3, sp
        adds    r3, #FRAME
        ldr     r0, [r3]
        lsrs    r2, r2, #5              @ OTHER: the other player
        eors    r0, r2
        b       player_in_r0
by_chain:
        ldr     r0, =CHAIN_COUNT
        ldrh    r0, [r0]
        subs    r0, #1
        bmi     no
        movs    r1, #20
        muls    r0, r1, r0
        ldr     r1, =CHAIN + 2
        ldrb    r0, [r1, r0]
player_in_r0:
        movs    r1, #1
        ands    r0, r1
        cmp     r0, r6
        b       1f
no:     cmp     r0, r0
        b       1f
yes:    cmp     r2, #0
1:      pop     {r1}
        bx      r1

@ Finds the last waiting trigger of the copy in zone r5 (address r7) of player
@ r6. "ne" and r0 = its address, or "eq". Changes r0-r3.
find_waiting:
        push    {r4, lr}
        ldrh    r4, [r7]
        lsls    r4, r4, #17
        lsrs    r4, r4, #17
        lsls    r3, r5, #4              @ entry +2: player, place << 1, zone << 4
        orrs    r3, r6
        movs    r0, #2 << 1
        orrs    r3, r0
        ldr     r0, =WAITING_COUNT
        ldrh    r2, [r0]
        movs    r0, #20
        muls    r0, r2, r0
        ldr     r1, =WAITING
        adds    r0, r0, r1
1:      subs    r0, #20
        subs    r2, #1
        bmi     2f
        ldrh    r1, [r0]
        cmp     r1, r4
        bne     1b
        ldrh    r1, [r0, #2]
        lsls    r1, r1, #22
        lsrs    r1, r1, #22
        cmp     r1, r3
        bne     1b
        movs    r1, #1
        b       3f
2:      movs    r1, #0
3:      cmp     r1, #0
        pop     {r4}
        pop     {r1}
        bx      r1

@ Removes the waiting trigger at r0. Changes r0-r3.
remove_waiting:
        ldr     r2, =WAITING_COUNT
        ldrh    r1, [r2]
        subs    r1, #1
        strh    r1, [r2]
        movs    r2, #20
        muls    r1, r2, r1
        ldr     r2, =WAITING
        adds    r1, r1, r2              @ the new end
1:      cmp     r0, r1
        bhs     2f
        ldr     r2, [r0, #20]
        str     r2, [r0]
        adds    r0, #4
        b       1b
2:      bx      lr

        .pool

@ Destructions that the chain does not explain: return address of the call to
@ 0x0802A9A0, and the rule in the top byte.
        .macro  site    from, rule
        .word   ((\from & 0xFFFFFF) + 5) | ((\rule) << 24)
        .endm
        .balign 4
SITES:
        site    0x0802C20A, NEVER       @ Call of the Haunted left
        site    0x0802C2C2, NEVER
        site    0x0802AF9C, NEVER       @ Premature Burial left
        site    0x0802AF68, NEVER       @ Spirit Reaper destroys itself
        site    0x0805E9B6, NEVER       @ Thunder Nyan Nyan destroys itself
        site    0x0806FA86, NEVER       @ a summoned monster destroys itself
        site    0x0806FFEE, NEVER
        site    0x080707CA, NEVER       @ a summoned monster destroys its own side
        site    0x08070AD2, NEVER
        site    0x0802AE5C, NEVER       @ no room when control returns
        site    0x080674B0, ALWAYS      @ Sword of Dragon's Soul
        site    0x080684A8, ALWAYS      @ Ekibyo Drakmord
        site    0x0806F916, CARD_1      @ King Tiger Wanghu
        site    0x0806FEBA, CARD_1
        site    0x0807071A, CARD_1
        site    0x08070A20, CARD_1
        site    0x0807020C, CARD_2      @ Goblin Fan
        site    0x0806826E, CARD_3      @ Infinite Dismissal
        site    0x0802C48C, REGISTER + 0        @ Dark Dust Spirit, flipped
        site    0x0802C6FA, REGISTER + 1
        site    0x0806FAF4, WHO_SUMMONED        @ Dark Dust Spirit, summoned
        site    0x080704B8, WHO_SUMMONED
        site    0x0806A4FC, REGISTER + 6        @ Blind Destruction
        site    0x0806A5AA, REGISTER + 6        @ Needle Wall
        site    0x08068C96, REGISTER + OTHER + 6 @ Bottomless Shifting Sand
        .word   0
CARDS:  .hword  0, 0, 0x1398, 0x1255, 0x13F8    @ King Tiger Wanghu, Goblin Fan, Infinite Dismissal

@ r0 = own chain entry; returns 0 when finished.
        .balign 4
        .org    0x2C0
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

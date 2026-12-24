@ Ritual Reawakening: five Spells and Traps in the slots of old ones. Their effect-table entries (make_patch.py)
@ use the game's own routines where it has them; this adds what is missing:
@
@ lists: the cards that Ritual Calling, Sacrificial Offering, Forbidden Ritual Recovery and Graveyard Rebirth
@   can choose from. The game makes such a list by Konami ID; an ID it does not know has an empty list, and a
@   card with an empty list cannot be activated.
@ ritual_done: Thousand-Eyes Offering. The game Special Summons a Ritual Monster in exactly one place, the end of
@   its Ritual routine, once per Ritual. The draw hangs there, so nothing else can set it off.
@ rebirth, rebirth_ok: Graveyard Rebirth.
@ trap_turn: in its main phase the computer turns over a set Jar of Greed or Backup Soldier. Now Graveyard Rebirth too.
@
@ The slots' Konami IDs are fixed here; make_patch.py checks them. Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set CALLING,    0x1304         @ was Last Day of Witch
        .set SACRIFICE,  0x1236         @ was Eternal Rest
        .set RECOVERY,   0x1233         @ was Warrior Elimination
        .set OFFERING,   0x14D1         @ was Array of Revealing Light
        .set REBIRTH,    0x1351         @ was Metal Detector

        .set PLAYER,     0x201BFB4      @ + 0x13C4 * player: +3 cards in the Deck, +4 in the Graveyard
        .set SIDE,       0x13C4
        .set DECK,       0x924          @ 8 bytes each: u16 card number | owner << 15, u16 serial number, u32
        .set GRAVE,      0xBA4
        .set FIELD_ZONE, 0x1C + 0x98 * 10
        .set STATS,      0x8663A00
        .set KONAMI,     0x8099A64
        .set LIST,       0x2023030      @ the cards to choose from, like DECK; 0x400 on: 2 = from the Deck, 4 = Graveyard
        .set LIST_COUNT, 0x20234B0
        .set CHOSEN,     0x20234B4      @ s16, + bit 0 of the byte 2 further on
        .set LEFT,       0x201AA45      @ free for the effect being resolved

        .set MAKE_LIST,  0x805B878      @ player, Konami ID, 0 -> how many
        .set CAN_REVIVE, 0x805B7AC      @ player, place in the Graveyard
        .set LIST_READY, 0x805E0C6
        .set CHOOSE,     0x803A0A8      @ player, -1, Konami ID, 0: the player's list window
        .set COMMAND,    0x80311A4
        .set DRAW,       0x802D22C      @ player, how many
        .set TAKE_GRAVE, 0x801993C      @ player, place, where to
        .set INTO_DECK,  0x8017A34      @ player, card
        .set INTO_FUSION, 0x8017AF4
        .set SUMMON,     0x80717B4
        .set TURN_OVER,  0x80748E4      @ Konami ID of a set card: the computer activates it if it can -> not 0

.macro  call    to
        ldr     r3, =\to + 1
        bl      go
.endm
.macro  goto    to                      @ changes r3
        ldr     r3, =\to + 1
        bx      r3
.endm

start:  .word   lists - start, ritual_done - start, rebirth - start, rebirth_ok - start, trap_turn - start

        .thumb_func
lists:                                  @ from 0x805B894. r5 = Konami ID, [sp, #8] = player, r1 = 0
        ldr     r0, =LIST - 0x13F0      @ the four instructions this replaced
        ldr     r2, =0x1870
        adds    r2, r2, r0
        mov     sl, r2
        ldr     r3, =CALLING
        cmp     r5, r3
        beq     1f
        ldr     r3, =SACRIFICE
        cmp     r5, r3
        beq     1f
        ldr     r3, =RECOVERY
        cmp     r5, r3
        beq     1f
        ldr     r3, =REBIRTH
        cmp     r5, r3
        beq     1f
        goto    0x805B89C
1:      strh    r1, [r2]
        ldr     r0, [sp, #8]
        bl      side
        ldrb    r7, [r0, #4]
        ldr     r6, =GRAVE
        ldr     r3, =CALLING
        cmp     r5, r3
        bne     2f
        ldrb    r7, [r0, #3]
        ldr     r6, =DECK
2:      adds    r6, r6, r0              @ r6 = card, r7 = how many, r4 = place
        movs    r4, #0
3:      cmp     r4, r7
        bge     9f
        ldrh    r0, [r6]
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r1, =STATS
        ldr     r2, [r1, r0]
        lsls    r0, r2, #7
        lsrs    r0, r0, #27             @ r0 = type: up to 0x14 a monster, 0x16 a Spell
        lsls    r1, r2, #12
        lsrs    r1, r1, #30             @ r1 = kind: 3 Ritual
        ldr     r3, =REBIRTH
        cmp     r5, r3
        beq     7f
        ldr     r3, =RECOVERY
        cmp     r5, r3
        bne     4f
        cmp     r0, #0x16
        b       5f
4:      cmp     r0, #0x14
        bhi     8f
        ldr     r3, =CALLING
        cmp     r5, r3
        bne     6f
        cmp     r1, #3
5:      bne     8f
        cmp     r1, #3
        bne     8f
        b       7f
6:      lsls    r2, r2, #3
        lsrs    r2, r2, #28
        cmp     r2, #4
        bhi     8f
        ldr     r0, [sp, #8]
        movs    r1, r4
        call    CAN_REVIVE
        lsls    r0, r0, #16
        beq     8f
7:      ldr     r2, =LIST_COUNT
        ldrh    r0, [r2]
        adds    r1, r0, #1
        strh    r1, [r2]
        movs    r1, #2                  @ from the Deck
        ldr     r3, =CALLING
        cmp     r5, r3
        beq     1f
        movs    r1, #4
1:      ldr     r2, =LIST + 0x400
        strb    r1, [r2, r0]
        lsls    r0, r0, #3
        ldr     r2, =LIST
        adds    r2, r2, r0
        ldr     r0, [r6]
        ldr     r1, [r6, #4]
        str     r0, [r2]
        str     r1, [r2, #4]
8:      adds    r6, #8
        adds    r4, #1
        b       3b
9:      goto    LIST_READY

side:                                   @ player r0 -> r0 its data. Changes r3
        ldr     r3, =SIDE
        muls    r0, r3
        ldr     r3, =PLAYER
        adds    r0, r0, r3
        bx      lr

        .balign 4
        .thumb_func
ritual_done:                            @ from 0x805B5AC. r0 = player, r7 = 0x201A660
        movs    r4, r0
        movs    r1, #0xFB
        lsls    r1, r1, #2
        adds    r1, r7, r1
        movs    r2, #1
        ldr     r3, =SUMMON + 1
        mov     ip, r3
        movs    r3, #1
        bl      go_ip
        movs    r0, r4
        bl      side
        ldrb    r2, [r0, #3]            @ nothing to draw: do not lose by it
        cmp     r2, #0
        beq     1f
        ldr     r1, =FIELD_ZONE
        adds    r1, r1, r0
        ldrb    r2, [r1, #10]           @ face-up?
        lsls    r2, r2, #30
        bpl     1f
        ldrh    r1, [r1]
        lsls    r1, r1, #17
        lsrs    r1, r1, #16
        ldr     r2, =KONAMI
        ldrh    r1, [r2, r1]
        ldr     r2, =OFFERING
        cmp     r1, r2
        bne     1f
        movs    r0, r4
        movs    r1, #1
        call    DRAW
1:      movs    r0, #0x62
        goto    0x805B79A

        .thumb_func
rebirth_ok:                             @ can it be activated?
        push    {lr}
        ldrb    r0, [r0, #2]
        lsls    r0, r0, #31
        lsrs    r0, r0, #31
        bl      side
        ldrb    r1, [r0, #4]
        movs    r0, #0
        cmp     r1, #5
        blo     1f
        movs    r0, #1
1:      pop     {r1}
        bx      r1

        .thumb_func
rebirth:                                @ resolve. Steps: 0x80 start, 0x7C a card has been chosen
        push    {r4-r7, lr}
        sub     sp, #12
        movs    r4, r0
        ldrb    r0, [r4, #4]
        lsls    r0, r0, #29
        bpl     2f                      @ negated?
1:      b       done
2:
        ldrb    r5, [r4, #2]
        lsls    r5, r5, #31
        lsrs    r5, r5, #31             @ r5 = player
        ldr     r6, =LEFT
        subs    r0, r6, #1
        ldrb    r0, [r0]
        cmp     r0, #0x80
        bne     1f
        movs    r0, r4                  @ still five there? If not, nothing happens at all
        bl      rebirth_ok
        cmp     r0, #0
        beq     1b
        movs    r0, #5
        strb    r0, [r6]
        b       next
1:      cmp     r0, #0x7C
        bne     done
        ldr     r1, =CHOSEN
        movs    r2, #0
        ldrsh   r0, [r1, r2]
        ldrb    r1, [r1, #2]
        lsls    r1, r1, #31
        lsrs    r1, r1, #31
        adds    r0, r0, r1
        ldr     r1, =LIST_COUNT
        ldrh    r1, [r1]
        cmp     r0, r1
        blo     back
        movs    r0, #0
back:   @ r0 = place in the list, which is the Graveyard in its order. Into the Deck with it
        movs    r1, r0
        movs    r0, r5
        mov     r2, sp
        call    TAKE_GRAVE
        mov     r1, sp
        ldrh    r0, [r1]
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r2, =STATS
        ldr     r2, [r2, r0]
        movs    r0, r5
        lsls    r3, r2, #7
        lsrs    r3, r3, #27
        cmp     r3, #0x14
        bhi     2f
        lsls    r3, r2, #12
        lsrs    r3, r3, #30
        cmp     r3, #2
        bne     2f
        call    INTO_FUSION             @ as when the game returns a Fusion Monster
        b       3f
2:      call    INTO_DECK
3:      ldrb    r0, [r6]
        subs    r0, #1
        strb    r0, [r6]
        beq     draw
next:   movs    r0, r5
        ldr     r1, =REBIRTH
        movs    r2, #0
        call    MAKE_LIST
        cmp     r0, #0
        beq     done
        cmp     r5, #0
        bne     computer
        movs    r0, #0
        movs    r1, #1
        rsbs    r1, r1, #0
        ldr     r2, =CHOOSE + 1
        mov     ip, r2
        ldr     r2, =REBIRTH
        movs    r3, #0
        bl      go_ip
        movs    r0, #0x7C
        b       out
computer:                               @ Ritual Cards first, then monsters, then anything
        movs    r7, r0                  @ how many
        movs    r4, #0                  @ place looked at
        movs    r2, #0                  @ best so far
        movs    r3, #0                  @ its worth
4:      ldr     r0, =LIST
        lsls    r1, r4, #3
        ldrh    r0, [r0, r1]
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r1, =STATS
        ldr     r0, [r1, r0]
        lsls    r1, r0, #12
        lsrs    r1, r1, #30
        cmp     r1, #3
        beq     5f
        lsls    r1, r0, #7
        lsrs    r1, r1, #27
        movs    r0, r1
        movs    r1, #1
        cmp     r0, #0x14
        bhi     5f
        movs    r1, #2
5:      cmp     r1, r3
        ble     6f
        movs    r3, r1
        movs    r2, r4
6:      adds    r4, #1
        cmp     r4, r7
        blo     4b
        movs    r0, r2
        b       back
draw:   ldr     r0, =0x3F               @ shuffle
        lsls    r1, r5, #15
        orrs    r0, r1
        movs    r1, #1
        movs    r2, #0
        ldr     r3, =COMMAND + 1
        mov     ip, r3
        movs    r3, #0
        bl      go_ip
        movs    r0, r5
        movs    r1, #2
        call    DRAW
done:   movs    r0, #0
out:    add     sp, #12
        pop     {r4-r7}
        pop     {r1}
        bx      r1

        .thumb_func
trap_turn:                              @ from 0x8074DE4. r0 = 0x20154F0; r5 is free
        ldr     r5, [r0, #4]            @ what this opponent looks out for
        ldr     r0, =REBIRTH
        call    TURN_OVER
        lsls    r0, r0, #16
        beq     1f
        goto    0x8074DF4
1:      movs    r0, #0x80
        lsls    r0, r0, #2
        ands    r0, r5
        goto    0x8074DEC

go:     bx      r3
go_ip:  bx      ip
        .pool

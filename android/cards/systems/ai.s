@ The computer's main phase, improved. Everything here uses the game's own checks: whether a card can be
@ played at all is still decided by PLAY, and which monster to attack with by the game's battle forecast.
@
@ before_summon: the game first looks for a monster that wins a battle and only plays Spells if there is
@   none, so its draw cards wait in the hand for as long as it is winning. Now cards that cost nothing come first.
@   If it wins with the monsters it has and no hand card helps, the game ended the phase. Now it still looks through
@   its Spells while it has fewer than three monsters.
@   Heavy Storm, which it never played, clears the field when the other side has more Spells and Traps there.
@ dark_hole: the game played it whenever the other side had a monster, and even for Sangan's or Witch's sake
@   alone. Now it must be worth it.
@ ritual_search: when the computer summoned Senju or Sonic Bird, the game asked the *player* to choose from the
@   computer's Deck. Its other search cards let the computer choose; now these two do as well.
@ set_monster: with no good monster the game set the first one of its hand. Now the one with the highest DEF.
@
@ make_patch.py fills in the placeholder. Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set MODE,       0x4B1D4B28     @ placeholder: the Championship's mode, | 1
        .set MODE_NOW,   0x03000290
        .set DUEL,       0x030046F0     @ bits 1-5 opponent
        .set CAREFUL,    6              @ from this opponent on: mind face-down answers (the game: 11)

        .set PLAYER,     0x201BFB4      @ +0 Life Points, +2 cards in hand, +3 in the Deck; monsters +0x1C + 0x98 * zone
        .set COMPUTER,   0x201D378
        .set HAND,       0x201DA1C      @ the computer's, 8 bytes each, bits 0-14 card number
        .set ZONE,       0x98
        .set PHASE,      0x2015510      @ +0xA step of the main phase, +0xB place in the hand
        .set NOTES,      0x20154F4      @ bit 0: careful
        .set STATS,      0x8663A00
        .set KONAMI,     0x8099A64

        .set PLAY,       0x8074984      @ Konami ID -> not 0 if the computer plays it now
        .set NO_ANSWER,  0x8074E9C      @ Konami ID of a Trap -> 0 = the other side has it, hold back
        .set MONSTERS,   0x80185EC      @ side -> how many
        .set ATK,        0x801CAD8      @ side, zone
        .set LEVEL,      0x801CD3C      @ card number -> Level as it counts now
        .set BEST,       0x80736F4      @ -> place in the hand, -1 none, -2 not needed

.macro  call    to
        ldr     r3, =\to + 1
        bl      go
.endm
.macro  goto    to                      @ changes r3
        ldr     r3, =\to + 1
        bx      r3
.endm

        .set CHOOSE,     0x8072430      @ card number of a search card -> what the computer takes of FOUND, -1 nothing
        .set FOUND,      0x2023030      @ the fitting cards, 8 bytes each
        .set FROM_DECK,  0x802CE0C      @ player, Konami ID: to the hand

start:  .word   before_summon - start, dark_hole - start, set_monster - start, ritual_search - start

        .thumb_func
before_summon:                          @ from 0x8076860. r0-r8 are free here
        ldr     r0, =DUEL
        ldrb    r0, [r0]
        lsls    r0, r0, #26
        lsrs    r0, r0, #27
        cmp     r0, #CAREFUL
        bhs     1f
        ldr     r0, =MODE_NOW
        ldr     r0, [r0]
        ldr     r1, =MODE
        cmp     r0, r1
        bne     2f
1:      ldr     r1, =NOTES
        ldr     r0, [r1]
        movs    r2, #1
        orrs    r0, r2
        str     r0, [r1]
2:      ldr     r0, =COMPUTER
        ldrb    r1, [r0, #2]
        ldrb    r0, [r0, #3]
        cmp     r0, #8                  @ never run out of cards by drawing
        blo     5f
        cmp     r1, #6
        bhi     5f
        adr     r4, draws
3:      ldrh    r0, [r4]
        cmp     r0, #0
        beq     5f
        call    PLAY
        lsls    r0, r0, #16
        bne     played
        adds    r4, #2
        b       3b
5:      ldr     r0, =PLAYER + 0x1C + 5 * ZONE   @ a Spell or Trap on the other side?
        movs    r1, #5
6:      ldrh    r2, [r0]
        lsls    r2, r2, #17
        bne     7f
        adds    r0, #ZONE
        subs    r1, #1
        bne     6b
        b       8f
7:      ldr     r0, =0x1246             @ Harpie's Feather Duster
        call    PLAY
        lsls    r0, r0, #16
        bne     played
        ldr     r0, =PLAYER + 0x1C + 5 * ZONE   @ Heavy Storm: if it costs them more cards than us
        movs    r1, #5
        movs    r3, #0                  @ theirs - ours
1:      ldrh    r2, [r0]
        lsls    r2, r2, #17
        beq     2f
        adds    r3, #1
2:      ldr     r2, =COMPUTER - PLAYER
        ldrh    r2, [r0, r2]
        lsls    r2, r2, #17
        beq     3f
        subs    r3, #1
3:      adds    r0, #ZONE
        subs    r1, #1
        bne     1b
        cmp     r3, #0
        ble     8f
        ldr     r0, =0x131B
        call    PLAY
        lsls    r0, r0, #16
        bne     played
8:      movs    r0, #0
        call    MONSTERS
        cmp     r0, #2
        blo     9f
        ldr     r0, =0x12F7             @ Anti Raigeki
        call    NO_ANSWER
        lsls    r0, r0, #16
        beq     9f
        ldr     r0, =0x10F7             @ Raigeki
        call    PLAY
        lsls    r0, r0, #16
        bne     played
9:      call    BEST
        movs    r4, r0
        adds    r0, #2
        bne     1f
        movs    r0, #1
        call    MONSTERS
        cmp     r0, #3
        bhs     1f
        movs    r0, #10                 @ the first of the steps for Spells
        b       2f
1:      mov     r8, r4
        movs    r0, r4
        movs    r7, #1
        goto    0x8076868
played: movs    r0, #13                 @ the step that plays the card chosen; then the phase starts again
2:      ldr     r1, =PHASE
        strb    r0, [r1, #0xA]
        goto    0x8076978

        .balign 4
draws:  .hword  0x12EC, 0x131F, 0x1308                  @ Pot of Greed, Upstart Goblin, Fusion Sage
        .hword  0x14D1, 0x1304, 0x1233                  @ Thousand-Eyes Offering, Ritual Calling, Forbidden Ritual Recovery
        .hword  0x12CC, 0x1236, 0, 0                    @ Graceful Charity, Sacrificial Offering

        .thumb_func
dark_hole:                              @ for 0x8074EE4 -> 1 play it, 0 do not
        push    {r4-r7, lr}
        movs    r0, #0
        call    MONSTERS
        movs    r6, r0
        beq     8f
        movs    r0, #1
        call    MONSTERS
        subs    r6, r6, r0              @ how many more they have
        movs    r0, #0
        bl      strength
        movs    r4, r0                  @ theirs: best, all
        movs    r5, r1
        movs    r0, #1
        bl      strength
        ldr     r1, =COMPUTER
        ldrh    r1, [r1]
        cmp     r5, r1                  @ they could win with it
        bhs     7f
        cmp     r6, #2
        bge     7f
        cmp     r6, #0                  @ as many or more, and one ours cannot beat
        blt     8f
        cmp     r4, r0
        bls     8f
7:      ldr     r0, =0x12F5             @ White Hole
        call    NO_ANSWER
        lsls    r0, r0, #16
        lsrs    r0, r0, #16
        b       9f
8:      movs    r0, #0
9:      pop     {r4-r7}
        pop     {r1}
        bx      r1

strength:                               @ side r0 -> r0 best ATK, r1 all together
        push    {r4-r7, lr}
        movs    r7, r0
        movs    r4, #4
        movs    r5, #0
        movs    r6, #0
1:      ldr     r0, =COMPUTER - PLAYER
        muls    r0, r7
        ldr     r1, =PLAYER + 0x1C
        adds    r0, r0, r1
        movs    r1, #ZONE
        muls    r1, r4
        ldrh    r0, [r0, r1]
        lsls    r0, r0, #17
        beq     2f
        movs    r0, r7
        movs    r1, r4
        call    ATK
        adds    r6, r6, r0
        cmp     r0, r5
        bls     2f
        movs    r5, r0
2:      subs    r4, #1
        bpl     1b
        movs    r0, r5
        movs    r1, r6
        pop     {r4-r7}
        pop     {r3}
        bx      r3

        .thumb_func
set_monster:                            @ from 0x8075BE0. r0-r9 are free here
        movs    r4, #0                  @ place
        movs    r5, #1
        rsbs    r5, r5, #0              @ best place, none yet
        movs    r7, r5                  @ its DEF
1:      ldr     r0, =COMPUTER
        ldrb    r0, [r0, #2]
        cmp     r4, r0
        bhs     9f
        ldr     r0, =HAND
        lsls    r1, r4, #3
        ldrh    r6, [r0, r1]
        lsls    r6, r6, #17
        lsrs    r6, r6, #17
        movs    r0, r6
        call    LEVEL
        cmp     r0, #4
        bgt     8f
        ldr     r0, =STATS
        lsls    r1, r6, #2
        ldr     r0, [r0, r1]
        lsls    r1, r0, #7
        lsrs    r1, r1, #27
        cmp     r1, #0x14               @ a Spell or Trap
        bhi     8f
        lsls    r0, r0, #23
        lsrs    r0, r0, #23
        cmp     r0, r7
        ble     8f
        mov     r8, r0
        ldr     r0, =KONAMI             @ the game's own three conditions
        lsls    r1, r6, #1
        ldrh    r1, [r0, r1]
        movs    r0, #2
        call    0x8071C48
        cmp     r0, #0
        bne     8f
        movs    r0, r6
        call    0x80176C4
        cmp     r0, #0
        bne     8f
        movs    r0, r6
        call    0x8071DFC
        cmp     r0, #0
        beq     8f
        movs    r5, r4
        mov     r7, r8
8:      adds    r4, #1
        b       1b
9:      movs    r0, r5
        goto    0x8075C4A

        .thumb_func
ritual_search:                          @ from 0x80494C8, the first step of both cards. r4 = chain entry, r0-r3 and r5 are free
        ldr     r5, =KONAMI
        ldrb    r0, [r4, #2]
        lsls    r0, r0, #31
        lsrs    r0, r0, #31             @ player
        beq     2f
        ldrh    r0, [r4]
        call    CHOOSE
        cmp     r0, #0
        blt     1f
        ldr     r1, =FOUND
        lsls    r0, r0, #3
        ldrh    r1, [r1, r0]
        lsls    r1, r1, #17
        lsrs    r1, r1, #16
        ldrh    r1, [r5, r1]
        movs    r0, #1
        call    FROM_DECK
        movs    r0, #0x7C               @ where the player's choice ends too
        goto    0x8049692
1:      movs    r0, #0
        goto    0x8049692
2:      goto    0x80494D0

go:     bx      r3
        .pool

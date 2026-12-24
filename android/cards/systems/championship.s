@ The Convergence Championship.
@
@ Its data is a block of its own in the unused part of the save memory (the game uses the first
@ 0x14B0 bytes of 32 KB). There are two copies, written in turn: if one is damaged or half
@ written, the other one still holds the state before. Nothing is kept in work memory, each routine reads
@ the block onto the stack. The campaign's own save is never written from here.
@
@ The tournament is a mode of the game's main loop of its own (`mode`), beside the campaign, the link
@ duel and so on. That it runs is not a flag: it is the mode the main loop is in. So nothing of
@ it can be left over when the campaign is played, and every hook does the game's own work then.
@
@ make_patch.py fills in the placeholders. Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set SLOT_0,     0x0E002000     @ and SLOT_0 + 0x100
        .set SLOT_STEP,  0x100
        .set BLOCK,      64
        .set MAGIC,      0x48435643     @ "CVCH"
        .set VERSION,    2
@ The block:
        .set B_MAGIC,    0
        .set B_VERSION,  4              @ u8
        .set B_ACTIVE,   5              @ u8, 1 = a tournament is running
        .set B_PENDING,  6              @ u8, opponent of the duel being played, 0 = none
        .set B_STAGE,    7              @ u8, 0-2 round of the group stage, 3 semi-finals, 4 final, 5 over
        .set B_COUNTER,  8              @ u32, the higher one of the two copies counts
        .set B_ABANDONED, 12            @ u8, duels lost by leaving them
        .set B_VOID,     13             @ u8, duels not counted after a technical failure
        .set B_TIE,      14             @ u8, 0-7: decides between equals, drawn with the tournament
        .set B_KNOCKOUT, 15             @ u8, results of the semi-finals and the final, 2 bits each
        .set B_NAMES,    16             @ 7 x u8, the opponents; first three = the player's group
        .set B_REWARD,   23             @ u8, 0 none, 1 owed, 2 being given, 3 given
        .set B_RECORDS,  24             @ 7 x {total, wins, losses, draws}, as the game keeps them
        .set B_GROUP,    52             @ u32, results of the 12 group matches, 2 bits each
        .set B_REWARD_SUM, 56           @ u16, checksum the campaign's save has once the cards are in it
        .set B_SUM,      60             @ u32, checksum of all before
        .set PLACES,     7

        .set DRAW,       0x4B1D4B23     @ placeholder: PLACES x {first opponent, how many}

        .set MODE,       0x4B1D4B24     @ placeholder: address of mode, | 1
        .set LAUNCH,     0x4B1D4B26     @ placeholder: address of launch, | 1

        .set STRENGTHS,  0x4B1D4B25     @ placeholder: draws in 100, then the strength of 1-28

        .set DECKS,      0x4B1D4B27     @ placeholder: for opponents 0-28 {u32 list of Konami IDs or 0, u32 how many}

        .set RANDOM,     0x08085420     @ -> r0, 15 bits
        .set MODULO,     0x08099940     @ r0 % r1, unsigned
        .set READ_SAVE,  0x080995B4     @ from, to, bytes
        .set WRITE_SAVE, 0x080996EC     @ from, to, bytes; up to three tries -> 0 = done

        .set STATE,      0x03000040     @ +4 keys held, +6 keys new, +0x250 mode of the main loop
        .set MODE_NOW,   0x03000290
        .set STEP,       0x46BB         @ in STATE: step of the mode; +0x4698-0x469B steps inside a step
        .set DUEL,       0x030046F0     @ bit 0 who starts, bits 1-5 opponent, bits 6-7 result
        .set SAVE,       0x02010010
        .set OPTIONS,    0x02023570     @ +0 routine chosen, +4 cursor, +5 step, +7, +8 bit 0 limitation row in use
        .set ICON,       0x020235C0     @ the 4th icon of the options; there the opponent screen has its own data
        .set SAVE_SUM,   0x080854F8     @ works out the save's checksum, at +0x14AE
        .set SAVE_GAME,  0x08085534
        .set SWITCH,     0x08082ED0     @ to the mode r0
        .set FADE_OUT,   0x08083A10     @ speed -> not 0 when done
        .set SOUND,      0x080858AC     @ 0 move, 1 yes, 3 error
        .set DECK_BAD,   0x08085758     @ deck number -> not 0 (8 bits) = not allowed
        .set TO_OPTIONS, 0x08088240

.macro  entry   to                      @ a table for make_patch.py: where each routine is
        .word   \to - start
.endm
.macro  call    to
        ldr     r3, =\to | 1
        bl      call_r3
.endm
.macro  goto    to, by=r3
        ldr     \by, =\to | 1
        bx      \by
.endm

start:  entry   ensure                  @ 0
        entry   draw_new                @ 1
        entry   mode                    @ 2
        entry   launch                  @ 3
        entry   options_text            @ 4
        entry   options_input           @ 5
        entry   options_sprites         @ 6
        entry   available               @ 7
        entry   list_end                @ 8
        entry   confirm                 @ 9
        entry   info_list               @ 10
        entry   info_duel               @ 11
        entry   result                  @ 12
        entry   new_game                @ 13
        entry   enter                   @ 14
        entry   give_pack               @ 15
        entry   own_cards               @ 16
        entry   standings               @ 17, this and the rest only for the tests
        entry   apply                   @ 18
        entry   next_opponent           @ 19
        entry   winner                  @ 20
        entry   knockout_pair           @ 21

@ ---- in the game's own routines: each does the game's work unless the tournament runs ----

@ 0x0808A350, r0 = opponent: can they be met? In the tournament: only the next one.
available:
        push    {r4-r6, lr}
        lsls    r0, r0, #16
        lsrs    r4, r0, #16
        bl      running
        bne     1f
        ldr     r1, =SAVE
        goto    0x0808A358
1:      sub     sp, #BLOCK
        movs    r0, r4
        mov     r1, sp
        bl      is_next
        add     sp, #BLOCK
        pop     {r4-r6}
        pop     {r1}
        bx      r1

@ 0x08088F94, end of the list of opponents: the game adds "?", the tournament does not.
list_end:
        movs    r5, r2
        adds    r5, #0x24
        adds    r6, r2, #4
        bl      running
        bne     1f
        ldrb    r3, [r5]
        goto    0x08088F9C, r0
1:      ldrb    r3, [r5]
        goto    0x08088FA8, r0

@ 0x0808AB20: the game may put a special opponent in place of the chosen one. Not in the tournament.
confirm:
        movs    r1, r0
        bl      running
        bne     1f
        lsrs    r0, r1, #27
        subs    r0, #1
        cmp     r0, #0x1C
        bhi     1f
        ldr     r3, =STATE
        goto    0x0808AB2A, r1
1:      ldr     r3, =STATE
        goto    0x0808ACE0, r1

@ 0x0808A788 and 0x0808AA30, the record shown with an opponent: that of the campaign or the tournament.
info_list:
        bl      running
        bne     1f
        lsls    r1, r6, #2
        ldr     r2, =0x1413
        adds    r0, r5, r2
        adds    r0, r1, r0
        goto    0x0808A790
1:      movs    r0, r6
        movs    r1, r7
        bl      show_record
        goto    0x0808A7B2
info_duel:
        ldr     r5, =SAVE
        bl      running
        bne     1f
        lsls    r1, r7, #2
        ldr     r2, =0x1413
        adds    r0, r5, r2
        goto    0x0808AA38
1:      movs    r0, r7
        movs    r1, r6
        bl      show_record
        goto    0x0808AA5C

@ 0x0808A0A0, r0 = opponent, r1 = 1 won, 2 lost, 3 draw: into the campaign's record or the tournament's.
result:
        push    {r4-r7, lr}
        movs    r4, r0
        movs    r5, r1
        bl      running
        bne     1f
        lsls    r0, r4, #16
        lsrs    r4, r0, #16
        lsls    r1, r5, #16
        goto    0x0808A0A8
1:      sub     sp, #BLOCK
        mov     r0, sp
        bl      load
        cmp     r0, #0
        beq     2f
        mov     r0, sp
        ldrb    r1, [r0, #B_PENDING]
        cmp     r1, r4                  @ only for the duel that was begun
        bne     2f
        movs    r1, r5
        bl      apply
        mov     r0, sp
        bl      store
2:      add     sp, #BLOCK
        pop     {r4-r7}
        pop     {r0}
        bx      r0

@ 0x080855B4: a new game also ends the tournament.
new_game:
        push    {r4, r5, lr}
        sub     sp, #BLOCK
        movs    r0, #0
        movs    r1, #0
        mov     r2, sp
1:      str     r0, [r2, r1]
        adds    r1, #4
        cmp     r1, #BLOCK
        bne     1b
        ldr     r4, =SLOT_0
2:      mov     r0, sp
        movs    r1, r4
        movs    r2, #BLOCK
        call    WRITE_SAVE
        adds    r4, #SLOT_STEP - 1      @ twice
        adds    r4, #1
        ldr     r0, =SLOT_0 + 2 * SLOT_STEP
        cmp     r4, r0
        bne     2b
        add     sp, #BLOCK
        ldr     r5, =SAVE
        ldrb    r0, [r5, #4]
        lsls    r4, r0, #25
        goto    0x080855BC

@ 0x0807CFF4: the five cards of the opened pack go into the collection, up to 50 of each, and are saved.
@ A tournament's reward is marked as given with them. Two writes cannot be one, so the first one notes which
@ checksum the campaign's save will have: after an interruption that tells whether the cards got there.
give_pack:
        ldr     r0, =0x02024622
        ldr     r4, =0x02010016
        movs    r2, #5
1:      ldrh    r1, [r0]
        adds    r1, r1, r4
        ldrb    r3, [r1]
        cmp     r3, #0x31
        bhi     2f
        adds    r3, #1
        strb    r3, [r1]
2:      adds    r0, #2
        subs    r2, #1
        bne     1b
        bl      running
        beq     4f
        sub     sp, #BLOCK
        mov     r0, sp
        bl      load
        cmp     r0, #0
        beq     3f
        mov     r4, sp
        ldrb    r0, [r4, #B_REWARD]
        cmp     r0, #1
        bne     3f
        call    SAVE_SUM
        bl      save_sum
        movs    r1, r4
        adds    r1, #B_REWARD_SUM
        strh    r0, [r1]
        movs    r0, #2
        strb    r0, [r4, #B_REWARD]
        movs    r0, r4
        bl      store
        call    SAVE_GAME
        movs    r0, #3
        strb    r0, [r4, #B_REWARD]
        movs    r0, r4
        bl      store
        add     sp, #BLOCK
        b       5f
3:      add     sp, #BLOCK
4:      call    SAVE_GAME
5:      movs    r0, #1
        pop     {r4}
        pop     {r1}
        bx      r1

save_sum:                               @ -> r0 = checksum of the campaign's save
        ldr     r0, =SAVE + 0x14AE
        ldrh    r0, [r0]
        bx      lr

@ 0x08074798, r0 = opponent: puts the cards of their own into the deck; the game then fills it up to 40 from
@ its shared lists. In the tournament the lists of championship.toml come first.
own_cards:
        push    {r4-r7, lr}
        movs    r4, r0
        bl      running
        beq     2f
        ldr     r5, =DECKS
        lsls    r0, r4, #3
        adds    r5, r5, r0
        ldr     r6, [r5]
        ldr     r5, [r5, #4]
        cmp     r6, #0
        beq     2f
1:      ldrh    r1, [r6]
        movs    r0, #1
        call    0x080743E4
        adds    r6, #2
        subs    r5, #1
        bne     1b
        lsls    r0, r4, #1              @ what the game notes about the deck: bit 0 = the later half, for the filling
        adds    r0, r0, r4
        lsls    r0, r0, #2
        ldr     r1, =0x08C483EC + 8
        ldr     r0, [r1, r0]
        cmp     r4, #10
        bls     3f
        movs    r1, #1
        orrs    r0, r1
3:      ldr     r1, =0x020154F0
        str     r0, [r1, #4]
        pop     {r4-r7}
        pop     {r0}
        bx      r0
2:      movs    r0, r4
        mov     r7, r9
        mov     r6, r8
        push    {r6, r7}
        goto    0x080747A0

running:                                @ not 0 (and flag ne) if the tournament runs. Changes r0, r3.
        ldr     r0, =MODE_NOW
        ldr     r0, [r0]
        ldr     r3, =MODE
        subs    r0, r0, r3
        rsbs    r3, r0, #0
        adcs    r0, r3                  @ 1 if equal
        cmp     r0, #0
        bx      lr

call_r3:
        bx      r3

@ r0 = room for a block, r1 = opponent: reads the block -> r0 = place of their record in it, or 0.
find:
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        bl      load
        movs    r1, r5
        cmp     r0, #0
        beq     1f
        movs    r0, r4
        bl      find_in
1:      pop     {r4, r5}
        pop     {r2}
        bx      r2

find_in:                                @ the same, for a block that is loaded
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        adds    r0, #B_RECORDS
        adds    r4, #B_NAMES
        movs    r2, #PLACES
1:      ldrb    r1, [r4]
        cmp     r1, r5
        beq     3f
        adds    r4, #1
        adds    r0, #4
        subs    r2, #1
        bne     1b
        movs    r0, #0
3:      pop     {r4, r5}
        pop     {r1}
        bx      r1

@ r0 = record (0: nothing to do), r1 = result: one duel more, up to 255.
count:
        cmp     r0, #0
        beq     2f
        cmp     r1, #0
        beq     2f
        movs    r3, #0
1:      ldrb    r2, [r0, r3]
        cmp     r2, #255
        beq     3f
        adds    r2, #1
        strb    r2, [r0, r3]
3:      cmp     r3, #0
        bne     2f
        movs    r3, r1
        b       1b
2:      bx      lr

@ r0 = opponent, r1 = where the game wants wins, losses, draws, total.
show_record:
        push    {r4, lr}
        sub     sp, #BLOCK
        movs    r4, r1
        movs    r1, r0
        mov     r0, sp
        bl      find
        movs    r1, #0
        cmp     r0, #0
        beq     1f
        ldr     r1, [r0]                @ total in the lowest byte
        movs    r0, #8
        rors    r1, r0
1:      strb    r1, [r4]
        lsrs    r1, r1, #8
        strb    r1, [r4, #1]
        lsrs    r1, r1, #8
        strb    r1, [r4, #2]
        lsrs    r1, r1, #8
        strb    r1, [r4, #3]
        add     sp, #BLOCK
        pop     {r4}
        pop     {r0}
        bx      r0
        .balign 4
        .ltorg

@ ---- the tournament's own mode ----

@ Called by the main loop once a frame. Steps as in the campaign's (0x0802F318), without packs and ending.
mode:
        push    {r4-r6, lr}
        ldr     r4, =STATE
        ldr     r5, =STEP
        adds    r5, r5, r4
        ldrb    r6, [r5]
        cmp     r6, #0
        beq     m_enter
        cmp     r6, #1
        beq     m_choose
        cmp     r6, #2
        beq     m_prepare
        cmp     r6, #3
        beq     m_duel
        cmp     r6, #4
        beq     m_again
        cmp     r6, #6
        beq     m_table
        cmp     r6, #7
        beq     m_reward

        movs    r0, #8                  @ 5: back to the options
        call    FADE_OUT
        lsls    r0, r0, #16
        beq     m_stay
        call    TO_OPTIONS
        b       m_stay
m_again:
        movs    r0, #8                  @ to the list of opponents, started as the first time
        call    FADE_OUT
        lsls    r0, r0, #16
        beq     m_stay
        ldr     r0, =MODE
        call    SWITCH
        b       m_stay
m_enter:
        bl      enter
        cmp     r0, #0
        beq     m_leave
m_to_table:
        movs    r6, #6
        b       m_step
m_reward:
        call    0x0807D4DC              @ 7: the campaign's: choose one of the unlocked packs, open it
        lsls    r0, r0, #16
        beq     m_stay
        movs    r6, #4
        b       m_step
m_table:
        bl      table                   @ 6: the tables. A: on, B: back to the options
        cmp     r0, #0
        beq     m_stay
        cmp     r0, #2
        beq     m_leave
        bl      go_on
        movs    r6, r0
        b       m_step
m_choose:
        call    0x0802F138              @ the campaign's: choose, and draw who starts
        lsls    r0, r0, #16
        beq     m_stay
        ldr     r0, =DUEL
        ldrb    r0, [r0]
        movs    r1, #0x3E
        tst     r0, r1
        beq     m_to_table              @ B, or a place without opponent
        movs    r6, #2
        b       m_step
m_prepare:
        ldr     r0, =DUEL
        ldrb    r0, [r0]
        lsls    r0, r0, #26
        lsrs    r0, r0, #27
        bl      begin
        cmp     r0, #0
        beq     m_leave                 @ not in the tournament, or it could not be saved
        call    0x0802F18C              @ the campaign's: builds the opponent's deck
        movs    r6, #3
        b       m_step
m_duel:
        call    0x08034178
        lsls    r0, r0, #16
        beq     m_stay
        movs    r6, #4
        b       m_step
m_leave:
        movs    r6, #5
m_step:
        strb    r6, [r5]
        ldr     r0, =0x4698
        adds    r0, r0, r4
        movs    r1, #0
        strb    r1, [r0]
        strb    r1, [r0, #1]
        strb    r1, [r0, #2]
        strb    r1, [r0, #3]
m_stay:
        movs    r0, #0
        pop     {r4-r6}
        pop     {r1}
        bx      r1

@ A on the tables -> r0 = next step: the opponent's screen, the reward, or the tables of a new tournament.
go_on:
        push    {lr}
        sub     sp, #BLOCK
        mov     r0, sp
        bl      load
        mov     r0, sp
        bl      next_opponent
        movs    r1, r0
        movs    r0, #1
        cmp     r1, #0
        bne     2f
        mov     r1, sp
        ldrb    r1, [r1, #B_REWARD]
        movs    r0, #7
        cmp     r1, #1
        beq     2f                      @ no new draw before the pack is chosen
        mov     r0, sp
        bl      draw_new
        movs    r0, #6
2:      add     sp, #BLOCK
        pop     {r1}
        bx      r1

@ Makes sure there is a tournament. A duel that was begun and has no result was left: it is lost.
@ -> r0 = 0 if the save memory does not work.
enter:
        push    {r4, lr}
        sub     sp, #BLOCK
        mov     r0, sp
        bl      ensure
        mov     r4, sp
        ldrb    r1, [r4, #B_PENDING]
        cmp     r1, #0
        beq     1f
        mov     r0, sp
        movs    r1, #2
        bl      apply
        ldrb    r0, [r4, #B_ABANDONED]
        cmp     r0, #255
        beq     2f
        adds    r0, #1
2:      strb    r0, [r4, #B_ABANDONED]
        mov     r0, sp
        bl      store
1:      ldrb    r0, [r4, #B_REWARD]
        cmp     r0, #2
        bne     4f
        call    SAVE_SUM
        bl      save_sum
        movs    r1, r4
        adds    r1, #B_REWARD_SUM
        ldrh    r1, [r1]
        subs    r0, r0, r1
        beq     3f
        movs    r0, #1                  @ the cards did not get into the save: still owed
        b       5f
3:      movs    r0, #3
5:      strb    r0, [r4, #B_REWARD]
        movs    r0, r4
        bl      store
4:      mov     r0, sp
        bl      load
        add     sp, #BLOCK
        pop     {r4}
        pop     {r1}
        bx      r1

@ r0 = opponent: notes in the save that the duel has begun -> 0 if it is not their turn or it cannot be saved.
begin:
        push    {r4, lr}
        sub     sp, #BLOCK
        movs    r4, r0
        mov     r1, sp
        bl      is_next
        cmp     r0, #0
        beq     1f
        mov     r0, sp
        strb    r4, [r0, #B_PENDING]
        bl      store
        rsbs    r1, r0, #0
        adcs    r0, r1                  @ 1 if it was 0 = written
1:      add     sp, #BLOCK
        pop     {r4}
        pop     {r1}
        bx      r1

@ r0 = opponent, r1 = room for a block, which is read -> 1 if they are the next to meet, else 0.
is_next:
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        movs    r0, r5
        bl      load
        cmp     r0, #0
        beq     1f
        movs    r0, r5
        bl      next_opponent
        cmp     r4, #0
        beq     1f
        cmp     r0, r4
        beq     2f
1:      movs    r0, #0
        b       3f
2:      movs    r0, #1
3:      pop     {r4, r5}
        pop     {r1}
        bx      r1

@ Chosen in the options, after they have faded out.
launch:
        push    {lr}
        ldr     r0, =MODE
        call    SWITCH
        movs    r0, #0
        pop     {r1}
        bx      r1
        .balign 4
        .ltorg

@ ---- the rules: results, fixtures, standings. No screens here, so that they can be tested alone ----
@
@ Places: 0 = the player, 1-7 = the opponents in B_NAMES. Group A: 0-3, group B: 4-7.
@ Match n of the group stage = round * 4 + m; m = 0, 1 in group A (0 is the player's), 2, 3 in group B.
@ Its result has bits 2n and 2n+1 of B_GROUP: 0 not played, 1 first won, 2 second won, 3 draw.

@ r0 = block, r1 = result of the player's duel (1 won, 2 lost, 3 draw), against the opponent noted in it.
@ Everything that follows from it is decided here, for one write to the save.
apply:
        push    {r4-r6, lr}
        movs    r4, r0
        movs    r5, r1
        ldrb    r1, [r4, #B_PENDING]
        bl      find_in
        movs    r1, r5
        bl      count
        movs    r0, #0
        strb    r0, [r4, #B_PENDING]
        ldrb    r0, [r4, #B_STAGE]
        cmp     r0, #3
        bhs     1f
        movs    r0, r4
        movs    r1, r5
        bl      round_done
        b       2f
1:      cmp     r5, #3
        beq     3f                      @ a draw in the knockout: nothing is decided, the same match again
        movs    r0, r4
        bl      my_match
        cmp     r0, #0
        blt     3f
        eors    r5, r2                  @ from the player's side to first, second
        movs    r1, r0
        movs    r2, r5
        movs    r0, r4
        bl      set_match
2:      movs    r0, r4
        bl      advance
3:      pop     {r4-r6}
        pop     {r0}
        bx      r0

@ r0 = block, r1 = result of the player: the round's other three matches, next round.
round_done:
        push    {r4-r7, lr}
        movs    r4, r0
        movs    r5, r1                  @ result of match m
        ldrb    r7, [r4, #B_STAGE]
        movs    r6, #0                  @ m
1:      lsls    r1, r7, #2
        adds    r1, r1, r6
        lsls    r1, r1, #1
        lsls    r5, r1
        ldr     r0, [r4, #B_GROUP]
        orrs    r0, r5
        str     r0, [r4, #B_GROUP]
        adds    r6, #1
        cmp     r6, #4
        beq     2f
        movs    r0, r7
        movs    r1, r6
        bl      pair
        movs    r2, r1
        movs    r1, r0
        movs    r0, r4
        movs    r3, #1
        bl      simulate
        movs    r5, r0
        b       1b
2:      adds    r7, #1
        strb    r7, [r4, #B_STAGE]
        pop     {r4-r7}
        pop     {r0}
        bx      r0

@ r0 = round, r1 = m: the places that meet -> r0, r1. Changes r2, r3.
pair:
        lsls    r0, r0, #2
        lsrs    r3, r1, #1              @ group
        lsls    r3, r3, #2              @ its first place
        lsls    r1, r1, #31
        lsrs    r1, r1, #30
        adds    r0, r0, r1
        adr     r1, fixtures
        adds    r1, r1, r0
        ldrb    r0, [r1]
        ldrb    r1, [r1, #1]
        adds    r0, r0, r3
        adds    r1, r1, r3
        bx      lr

        .balign 4
fixtures:                               @ by round: the two pairs of a group
        .byte   0, 1, 2, 3
        .byte   0, 2, 1, 3
        .byte   0, 3, 1, 2

@ r0 = block, r1, r2 = two opponents' places, r3 = 1 if a draw may be -> 1 first won, 2 second won, 3 draw.
@ The chance to win is a duelist's strength / the sum of both.
simulate:
        push    {r4-r7, lr}
        movs    r7, r3
        ldr     r3, =STRENGTHS
        adds    r0, #B_NAMES - 1
        ldrb    r4, [r0, r1]
        ldrb    r4, [r3, r4]
        ldrb    r5, [r0, r2]
        ldrb    r5, [r3, r5]
        adds    r5, r5, r4
        cmp     r7, #0
        beq     1f
        ldrb    r6, [r3]                @ in place of an opponent 0: draws, in 100
        movs    r1, #100
        bl      random
        cmp     r0, r6
        bhs     1f
        movs    r0, #3
        b       2f
1:      movs    r1, r5
        bl      random
        cmp     r0, r4
        movs    r0, #1
        blo     2f
        movs    r0, #2
2:      pop     {r4-r7}
        pop     {r1}
        bx      r1

random:                                 @ r1 = n -> 0 to n-1
        push    {r4, lr}
        movs    r4, r1
        call    RANDOM
        movs    r1, r4
        call    MODULO
        pop     {r4}
        pop     {r1}
        bx      r1

@ r0 = block, r1 = group (0, 1), r2 = room for 4 rows of 8 bytes: the table, best first.
@ A row: +0 wins, +1 draws, +2 losses, +3 place; +4 u32 what it is sorted by:
@ points << 16 | points against those with equal points << 8 | wins << 4 | rank drawn for this tournament.
@ The last one is different for all, so there is always an order.
        .set R_WON,   0
        .set R_DRAWN, 1
        .set R_LOST,  2
        .set R_PLACE, 3
        .set R_KEY,   4
        .set ROW,     8
standings:
        push    {r4-r7, lr}
        sub     sp, #12
        movs    r4, r0
        movs    r5, r1
        movs    r6, r2
        movs    r3, #0
1:      movs    r0, #0                  @ empty rows, in order of place
        str     r0, [r2]
        str     r0, [r2, #R_KEY]
        lsls    r0, r5, #2
        adds    r0, r0, r3
        strb    r0, [r2, #R_PLACE]
        adds    r2, #ROW
        adds    r3, #1
        cmp     r3, #4
        bne     1b
        movs    r7, #0                  @ first the points of all matches, then of those between equals
2:      movs    r0, r4
        movs    r1, r5
        movs    r2, r6
        movs    r3, r7
        bl      add_matches
        movs    r2, r6
        movs    r3, #4
3:      ldr     r0, [r2, #R_KEY]        @ after the first pass: points to their place
        cmp     r7, #0
        bne     4f
        lsls    r0, r0, #8
        b       5f
4:      ldrb    r1, [r2, #R_PLACE]
        ldrb    r0, [r4, #B_TIE]
        eors    r1, r0
        lsls    r1, r1, #29
        lsrs    r1, r1, #29
        ldrb    r0, [r2, #R_WON]
        lsls    r0, r0, #4
        orrs    r1, r0
        ldr     r0, [r2, #R_KEY]
        lsls    r0, r0, #8
        orrs    r0, r1
5:      str     r0, [r2, #R_KEY]
        adds    r2, #ROW
        subs    r3, #1
        bne     3b
        adds    r7, #1
        cmp     r7, #2
        bne     2b
        movs    r7, #3                  @ sort: three times through is enough for four
6:      movs    r2, r6
        movs    r3, #3
7:      ldr     r0, [r2, #R_KEY]
        ldr     r1, [r2, #ROW + R_KEY]
        cmp     r0, r1
        bhs     8f
        str     r1, [r2, #R_KEY]
        str     r0, [r2, #ROW + R_KEY]
        ldr     r0, [r2]
        ldr     r1, [r2, #ROW]
        str     r1, [r2]
        str     r0, [r2, #ROW]
8:      adds    r2, #ROW
        subs    r3, #1
        bne     7b
        subs    r7, #1
        bne     6b
        add     sp, #12
        pop     {r4-r7}
        pop     {r0}
        bx      r0

@ r0 = block, r1 = group, r2 = rows by place, r3 = 0: count all matches and their points in R_KEY;
@ 1: points only, of matches between two with the same points (R_KEY >> 8, before this pass).
add_matches:
        push    {r4-r7, lr}
        sub     sp, #20
        str     r1, [sp]                @ group
        str     r2, [sp, #4]            @ rows
        str     r3, [sp, #8]            @ pass
        ldr     r4, [r0, #B_GROUP]
        movs    r5, #0                  @ match number
1:      lsrs    r1, r5, #1
        lsls    r1, r1, #31
        lsrs    r1, r1, #31             @ its group
        ldr     r0, [sp]
        cmp     r0, r1
        bne     9f
        lsls    r6, r5, #1
        movs    r0, r4
        lsrs    r0, r6
        movs    r6, #3
        ands    r6, r0                  @ its result
        beq     9f
        lsrs    r0, r5, #2
        movs    r1, #1
        ands    r1, r5
        bl      pair                    @ as in group A: 0-3
        lsls    r0, r0, #3
        lsls    r1, r1, #3
        ldr     r2, [sp, #4]
        adds    r0, r0, r2              @ row of the first
        adds    r1, r1, r2              @ and the second
        ldr     r3, [sp, #8]
        cmp     r3, #0
        beq     2f
        ldr     r2, [r0, #R_KEY]
        ldr     r3, [r1, #R_KEY]
        lsrs    r2, r2, #8
        lsrs    r3, r3, #8
        cmp     r2, r3
        bne     9f
2:      cmp     r6, #3
        beq     5f
        cmp     r6, #1
        beq     3f
        movs    r2, r0                  @ the second won: swap
        movs    r0, r1
        movs    r1, r2
3:      ldr     r2, [r0, #R_KEY]
        adds    r2, #3
        str     r2, [r0, #R_KEY]
        ldr     r3, [sp, #8]
        cmp     r3, #0
        bne     9f
        ldrb    r2, [r0, #R_WON]
        adds    r2, #1
        strb    r2, [r0, #R_WON]
        ldrb    r2, [r1, #R_LOST]
        adds    r2, #1
        strb    r2, [r1, #R_LOST]
        b       9f
5:      ldr     r2, [r0, #R_KEY]
        adds    r2, #1
        str     r2, [r0, #R_KEY]
        ldr     r2, [r1, #R_KEY]
        adds    r2, #1
        str     r2, [r1, #R_KEY]
        ldr     r3, [sp, #8]
        cmp     r3, #0
        bne     9f
        ldrb    r2, [r0, #R_DRAWN]
        adds    r2, #1
        strb    r2, [r0, #R_DRAWN]
        ldrb    r2, [r1, #R_DRAWN]
        adds    r2, #1
        strb    r2, [r1, #R_DRAWN]
9:      adds    r5, #1
        cmp     r5, #12
        bne     1b
        add     sp, #20
        pop     {r4-r7}
        pop     {r0}
        bx      r0

@ r0 = block -> number of the opponent the player meets next, 0 = none.
next_opponent:
        push    {r4, lr}
        ldrb    r1, [r0, #B_STAGE]
        movs    r4, r0
        cmp     r1, #3
        bhs     1f
        adds    r1, #1
        b       2f
1:      bl      my_match
        cmp     r0, #0
        blt     3f
2:      movs    r0, r4
        bl      who
        b       4f
3:      movs    r0, #0
4:      pop     {r4}
        pop     {r1}
        bx      r1

@ The knockout. Match 0: first of group A - second of B, 1: first of B - second of A, 2: the winners.
@ Results in B_KNOCKOUT: 0 not played, 1 first won, 2 second won.

@ r0 = block, r1 = match -> r0, r1 = the places that meet
knockout_pair:
        push    {r4-r7, lr}
        sub     sp, #4 * ROW + 4
        movs    r4, r0
        movs    r5, r1
        cmp     r5, #2
        beq     1f
        movs    r1, #0
        mov     r2, sp
        bl      standings
        mov     r3, sp
        ldrb    r6, [r3, #R_PLACE]
        ldrb    r7, [r3, #ROW + R_PLACE]
        movs    r0, r4
        movs    r1, #1
        mov     r2, sp
        bl      standings
        mov     r3, sp
        ldrb    r0, [r3, #R_PLACE]
        ldrb    r1, [r3, #ROW + R_PLACE]
        cmp     r5, #0
        beq     3f
        movs    r1, r7
        b       2f
3:      movs    r0, r6
        b       2f
1:      movs    r1, #0
        bl      winner
        movs    r6, r0
        movs    r0, r4
        movs    r1, #1
        bl      winner
        movs    r1, r0
        movs    r0, r6
2:      add     sp, #4 * ROW + 4
        pop     {r4-r7}
        pop     {r2}
        bx      r2

@ r0 = block, r1 = match -> its result. Changes r1.
result_of:
        ldrb    r0, [r0, #B_KNOCKOUT]
        lsls    r1, r1, #1
        lsrs    r0, r1
        lsls    r0, r0, #30
        lsrs    r0, r0, #30
        bx      lr

@ r0 = block, r1 = match that was played -> place of the winner
winner:
        push    {r4, r5, lr}
        movs    r4, r0
        movs    r5, r1
        bl      result_of
        movs    r2, r0
        movs    r0, r4
        movs    r1, r5
        movs    r4, r2
        bl      knockout_pair
        cmp     r4, #2
        bne     1f
        movs    r0, r1
1:      pop     {r4, r5}
        pop     {r2}
        bx      r2

set_match:                              @ r0 = block, r1 = match, r2 = result
        lsls    r1, r1, #1
        lsls    r2, r1
        ldrb    r1, [r0, #B_KNOCKOUT]
        orrs    r1, r2
        strb    r1, [r0, #B_KNOCKOUT]
        bx      lr

@ r0 = block -> r0 = the player's match that is to be played now, r1 = place of the other,
@ r2 = 3 if the player is the second in it, else 0. r0 = -1: there is none.
my_match:
        push    {r4-r6, lr}
        movs    r4, r0
        movs    r5, #2
        movs    r6, #3                  @ up to this match
        ldrb    r0, [r4, #B_STAGE]
        cmp     r0, #4
        beq     1f
        bhi     3f
        movs    r5, #0
        movs    r6, #2
1:      movs    r0, r4
        movs    r1, r5
        bl      result_of
        cmp     r0, #0
        bne     2f
        movs    r0, r4
        movs    r1, r5
        bl      knockout_pair
        movs    r2, #0
        cmp     r0, #0
        beq     4f
        movs    r2, #3
        cmp     r1, #0
        bne     2f
        movs    r1, r0
        b       4f
2:      adds    r5, #1
        cmp     r5, r6
        bne     1b
3:      movs    r5, #0
        mvns    r5, r5
4:      movs    r0, r5
        pop     {r4-r6}
        pop     {r3}
        bx      r3

@ r0 = block: if the player has no match to play in this stage, the others play theirs, and so on.
advance:
        push    {r4, r5, lr}
        movs    r4, r0
1:      ldrb    r0, [r4, #B_STAGE]
        subs    r0, #3
        cmp     r0, #1
        bhi     4f                      @ groups, or over
        lsls    r5, r0, #1              @ first match of the stage: 0 or 2
        movs    r0, r4
        bl      my_match
        cmp     r0, #0
        bge     4f
2:      movs    r0, r4
        movs    r1, r5
        bl      result_of
        cmp     r0, #0
        bne     3f
        movs    r0, r4
        movs    r1, r5
        bl      knockout_pair
        movs    r2, r1
        movs    r1, r0
        movs    r0, r4
        movs    r3, #0                  @ no draws
        bl      simulate
        movs    r2, r0
        movs    r0, r4
        movs    r1, r5
        bl      set_match
3:      adds    r5, #1
        cmp     r5, #1
        beq     2b
        ldrb    r0, [r4, #B_STAGE]
        adds    r0, #1
        strb    r0, [r4, #B_STAGE]
        cmp     r0, #5
        bne     1b
        movs    r0, r4
        movs    r1, #2
        bl      winner
        cmp     r0, #0
        bne     4f
        movs    r0, #1                  @ the player is champion
        strb    r0, [r4, #B_REWARD]
4:      pop     {r4, r5}
        pop     {r0}
        bx      r0
        .balign 4
        .ltorg

@ ---- the tournament's screen: the tables of both groups. In front of the game's own background ----
@ It uses the scene of the game's "Caution" question (0x0808F6D0): moving background, a sheet of 224 x 160
@ for texts, fades. Only the texts are ours.

        .set SCENE,      0x0808F374     @ sets it up
        .set SCENE_BACK, 0x0808F618     @ moves the background
        .set SCENE_TEXT, 0x0808F5B8     @ shows the sheet
        .set SCENE_END,  0x0808F5AC
        .set FADE_IN,    0x08083A88     @ speed -> not 0 when done
        .set SHEET,      0x080819B4     @ clears it; columns, rows, right and lower edge
        .set TEXT,       0x080828C8     @ x, y, size << 8 | colours, text
        .set SHEET_SHOW, 0x08082A08
        .set NAMES,      0x08C50208     @ 24 bytes for each opponent: name in 6 languages
        .set PLAIN,      0x0AF7
        .set BRIGHT,     0x0AA2

@ Called once a frame -> 0 stay, 1 = A was pressed, 2 = B; the picture has faded out then.
table:
        push    {r4, r5, lr}
        ldr     r4, =STATE
        ldr     r0, =0x4698
        adds    r5, r4, r0
        ldrb    r0, [r5]
        cmp     r0, #0
        bne     1f
        call    SCENE
        movs    r0, #0
        bl      table_texts
        b       8f
1:      call    SCENE_BACK
        call    SCENE_TEXT
        ldrb    r0, [r5]
        cmp     r0, #2
        beq     2f
        bhi     4f
        movs    r0, #4
        call    FADE_IN
        lsls    r0, r0, #16
        beq     9f
        b       8f
2:      ldrh    r0, [r4, #6]
        lsls    r1, r0, #31
        bne     3f                      @ A
        lsls    r1, r0, #30
        bmi     6f
        movs    r1, #0x30
        tst     r0, r1
        beq     9f
        ldrb    r0, [r5, #2]            @ left, right: the other page, if there is one
        movs    r1, #1
        eors    r0, r1
        strb    r0, [r5, #2]
        bl      table_texts
        cmp     r0, #0
        beq     9f
        movs    r0, #0
        call    SOUND
        b       9f
6:      movs    r0, #2                  @ B
        strb    r0, [r5, #1]
        call    SOUND
        b       8f
3:      movs    r0, #1
        strb    r0, [r5, #1]
        call    SOUND
        b       8f
4:      movs    r0, #4
        call    FADE_OUT
        lsls    r0, r0, #16
        beq     9f
        call    SCENE_END
        ldrb    r0, [r5, #1]
        b       10f
8:      ldrb    r0, [r5]
        adds    r0, #1
        strb    r0, [r5]
9:      movs    r0, #0
10:     pop     {r4, r5}
        pop     {r1}
        bx      r1

@ Followed by: u8 x, u8 y, u16 size and colours, the text, 0.
.macro  say     x, y, style, text
        bl      say_here
        .byte   \x, \y, (\style) & 255, (\style) >> 8
        .asciz  "\text"
        .balign 2
.endm
say_here:
        push    {r4, r5}
        sub     sp, #4
        mov     r5, lr
        subs    r5, #1
        ldrb    r0, [r5]
        ldrb    r1, [r5, #1]
        ldrh    r2, [r5, #2]
        adds    r5, #4
        movs    r3, r5
        ldr     r4, =TEXT | 1
        bl      call_r4
1:      ldrb    r0, [r5]
        adds    r5, #1
        cmp     r0, #0
        bne     1b
        adds    r5, #1
        lsrs    r5, r5, #1
        lsls    r5, r5, #1
        adds    r3, r5, #1
        add     sp, #4
        pop     {r4, r5}
        bx      r3

text:                                   @ r0-r3 as TEXT
        push    {r4, lr}
        ldr     r4, =TEXT | 1
        bl      call_r4
        pop     {r4}
        pop     {r0}
        bx      r0

@ r0 = x, r1 = y, r2 = colours, r3 = 0-9
digit:
        push    {lr}
        sub     sp, #4
        adds    r3, #0x30               @ "0"
        str     r3, [sp]
        mov     r3, sp
        bl      text
        add     sp, #4
        pop     {r0}
        bx      r0

@ r0 = number of an opponent, 0 = the player -> r0 = name in the game's language. Changes r1, r2.
name_of:
        cmp     r0, #0
        beq     1f
        cmp     r0, #26                 @ the game writes the same name for 21 and 26
        beq     2f
        lsls    r1, r0, #1
        adds    r1, r1, r0
        lsls    r1, r1, #3
        ldr     r0, =NAMES
        adds    r0, r0, r1
        ldr     r1, =SAVE
        ldrb    r1, [r1, #4]
        lsls    r1, r1, #25
        lsrs    r1, r1, #23
        ldr     r0, [r0, r1]
        bx      lr
        .balign 4
1:      adr     r0, you
        bx      lr
        .balign 4
2:      adr     r0, yami_marik
        bx      lr
        .balign 4
you:    .asciz  "You"
        .balign 4
yami_marik:
        .asciz  "Yami Marik"
        .balign 4

@ r0 = block, r1 = place -> r0 = number of who has it
who:
        cmp     r1, #0
        beq     1f
        adds    r0, #B_NAMES - 1
        ldrb    r0, [r0, r1]
        bx      lr
1:      movs    r0, #0
        bx      lr

@ r0 = block, r1 = group, r2 = y of its first row
table_group:
        push    {r4-r7, lr}
        sub     sp, #4 * ROW + 4
        str     r0, [sp, #4 * ROW]
        movs    r6, r2
        mov     r2, sp
        bl      standings
        movs    r5, #0
1:      lsls    r4, r5, #3
        add     r4, sp
        ldr     r7, =PLAIN
        ldrb    r1, [r4, #R_PLACE]
        cmp     r1, #0
        bne     2f
        ldr     r7, =BRIGHT
2:      movs    r0, #14
        movs    r1, r6
        movs    r2, r7
        adds    r3, r5, #1
        bl      digit
        ldr     r0, [sp, #4 * ROW]
        ldrb    r1, [r4, #R_PLACE]
        bl      who
        bl      name_of
        movs    r3, r0
        movs    r0, #28
        movs    r1, r6
        movs    r2, r7
        bl      text
        movs    r0, #148
        ldrb    r3, [r4, #R_WON]
        bl      3f
        movs    r0, #164
        ldrb    r3, [r4, #R_DRAWN]
        bl      3f
        movs    r0, #180
        ldrb    r3, [r4, #R_LOST]
        bl      3f
        movs    r0, #202
        ldrb    r3, [r4, #R_KEY + 2]    @ points
        bl      3f
        adds    r6, #11
        adds    r5, #1
        cmp     r5, #4
        bne     1b
        add     sp, #4 * ROW + 4
        pop     {r4-r7}
        pop     {r0}
        bx      r0
3:      movs    r1, r6
        movs    r2, r7
        b       digit

@ r0 = block, r1 = match, r2 = y: its two names, and who won
table_match:
        push    {r4-r7, lr}
        sub     sp, #12
        movs    r4, r0
        movs    r6, r2
        str     r1, [sp]
        bl      result_of
        movs    r5, r0
        movs    r0, r4
        ldr     r1, [sp]
        bl      knockout_pair
        str     r1, [sp, #4]
        movs    r1, r0
        movs    r0, #1
1:      str     r0, [sp, #8]            @ 1 the first, 2 the second
        ldr     r7, =PLAIN
        cmp     r1, #0
        bne     2f
        ldr     r7, =BRIGHT
2:      movs    r0, r4
        bl      who
        bl      name_of
        movs    r3, r0
        movs    r0, #28
        movs    r1, r6
        movs    r2, r7
        bl      text
        ldr     r0, [sp, #8]
        cmp     r0, r5
        bne     3f
        movs    r0, #180
        movs    r1, r6
        movs    r2, r7
        adr     r3, won
        bl      text
3:      adds    r6, #11
        ldr     r1, [sp, #4]
        ldr     r0, [sp, #8]
        adds    r0, #1
        cmp     r0, #2
        beq     1b
        add     sp, #12
        pop     {r4-r7}
        pop     {r0}
        bx      r0
        .balign 4
won:    .asciz  "Won"
        .balign 4
        .ltorg

@ The texts of the screen as the tournament stands. r0 = 1: the groups although the knockout has begun.
@ -> 1 if there are two pages.
table_texts:
        push    {r4, r5, lr}
        sub     sp, #BLOCK
        movs    r5, r0
        mov     r0, sp
        bl      load
        movs    r0, #32
        movs    r1, #20
        movs    r2, #224
        movs    r3, #160
        ldr     r4, =SHEET | 1
        bl      call_r4
        mov     r4, sp
        say     38, 6, BRIGHT, "Convergence Championship"
        ldrb    r0, [r4, #B_STAGE]
        cmp     r0, #3
        blo     3f
        cmp     r5, #0
        bne     3f
        b       knockout_texts
3:      say     14, 22, PLAIN, "Group A"
        say     148, 22, PLAIN, "W"
        say     164, 22, PLAIN, "D"
        say     180, 22, PLAIN, "L"
        say     196, 22, PLAIN, "Pts"
        movs    r0, r4
        movs    r1, #0
        movs    r2, #33
        bl      table_group
        say     14, 81, PLAIN, "Group B"
        movs    r0, r4
        movs    r1, #1
        movs    r2, #92
        bl      table_group
        ldrb    r3, [r4, #B_STAGE]
        cmp     r3, #3
        bhs     1f
        adds    r3, #1
        movs    r0, #44
        movs    r1, #140
        ldr     r2, =BRIGHT
        bl      digit
        say     14, 140, BRIGHT, "Round"
        movs    r0, r4
        bl      next_opponent
        bl      name_of
        movs    r3, r0
        movs    r0, #56
        movs    r1, #140
        ldr     r2, =BRIGHT
        bl      text
        say     170, 140, PLAIN, "A Duel"
        b       2f
1:      say     14, 140, PLAIN, "Left/Right Knockout"
2:      ldr     r0, =0x06010800
        movs    r1, #0
        call    SHEET_SHOW
        ldrb    r1, [r4, #B_STAGE]
        movs    r0, #0
        cmp     r1, #3
        blo     1f
        movs    r0, #1
1:      add     sp, #BLOCK
        pop     {r4, r5}
        pop     {r1}
        bx      r1
        .balign 4
        .ltorg

knockout_texts:                         @ r4 = block
        say     14, 22, PLAIN, "Semi-finals"
        movs    r0, r4
        movs    r1, #0
        movs    r2, #33
        bl      table_match
        movs    r0, r4
        movs    r1, #1
        movs    r2, #58
        bl      table_match
        ldrb    r0, [r4, #B_STAGE]
        cmp     r0, #3
        beq     1f
        say     14, 84, PLAIN, "Final"
        movs    r0, r4
        movs    r1, #2
        movs    r2, #95
        bl      table_match
1:      movs    r0, r4
        bl      next_opponent
        cmp     r0, #0
        beq     3f
        bl      name_of
        movs    r3, r0
        movs    r0, #44
        movs    r1, #140
        ldr     r2, =BRIGHT
        bl      text
        say     14, 140, BRIGHT, "Next"
        say     14, 122, PLAIN, "Left/Right Groups"
        say     170, 140, PLAIN, "A Duel"
        b       4f
3:      say     14, 122, PLAIN, "Champion"
        movs    r0, r4
        movs    r1, #2
        bl      winner
        movs    r1, r0
        movs    r0, r4
        bl      who
        bl      name_of
        movs    r3, r0
        movs    r0, #64
        movs    r1, #122
        ldr     r2, =BRIGHT
        bl      text
        ldrb    r0, [r4, #B_REWARD]
        cmp     r0, #1
        beq     5f
        say     146, 140, PLAIN, "A New draw"
        b       6f
5:      say     146, 140, PLAIN, "A Choose a pack"
6:
        say     14, 140, PLAIN, "Left/Right Groups"
4:      b       2b
        .balign 4
        .ltorg

@ ---- the row in the options ----

@ -> r0 = its place on the screen: 3, or 2 while the game hides the limitation row.
row:
        ldr     r0, =SAVE + 0x14A2
        ldrb    r0, [r0]
        cmp     r0, #0
        beq     1f
        movs    r0, #1
1:      adds    r0, #2
        bx      lr

@ 0x080876C4: the texts are ready to be copied to the screen.
options_text:
        push    {r4, r5}
        sub     sp, #8
        ldr     r0, =SAVE
        ldrb    r0, [r0, #4]
        lsls    r0, r0, #25
        beq     1f
        movs    r5, #10                 @ size of the letters
        adr     r1, name
        b       2f
1:      movs    r5, #12
        adr     r1, name_short          @ Japanese: wider letters
2:      str     r5, [sp]
        str     r1, [sp, #4]
        movs    r0, #0x72
        movs    r1, #0x80
        movs    r2, #1
        movs    r3, #4
        ldr     r4, =0x0808726C | 1
        bl      call_r4                 @ centred -> number of letters
        lsls    r0, r0, #24
        lsrs    r0, r0, #24
        muls    r5, r0
        lsrs    r5, r5, #2
        movs    r4, #0x60
        subs    r4, r4, r5
        ldr     r0, =0x06010400         @ the game's own step
        movs    r1, #0
        call    0x08082A08
        ldr     r5, =ICON
        movs    r0, #0
        str     r0, [r5]
        str     r0, [r5, #4]
        str     r0, [r5, #8]
        str     r0, [r5, #12]
        str     r0, [r5, #16]
        str     r4, [r5, #20]           @ x of the icon
        ldr     r0, =0x0882D284         @ the campaign's icon of the main menu
        movs    r1, #6
        call    0x08084F00              @ its colours: palette 6
        movs    r0, r5
        ldr     r1, =0x0882D284
        ldr     r2, =0x016E0006         @ tile, palette
        movs    r3, #0
        ldr     r4, =0x08084F24 | 1
        bl      call_r4
        movs    r0, #1
        ldrb    r1, [r5, #17]
        orrs    r0, r1
        strb    r0, [r5, #17]
        movs    r0, #3
        movs    r1, #0
        bl      icon
        ldr     r0, =0x06013200         @ the picture behind "Options" while the row is chosen: cards
        ldr     r1, =0x08837C84
        movs    r2, #8
        movs    r3, #4
        ldr     r4, =0x08084844 | 1
        bl      call_r4
        add     sp, #8
        pop     {r4, r5}
        goto    0x080876CC

call_r4:
        bx      r4

@ r0 = row (0-3), r1 = 0 still, 1 moving
icon:
        push    {lr}
        ldr     r2, =ICON
        cmp     r0, #3
        beq     1f
        ldr     r2, =OPTIONS + 12
        movs    r3, #20
        muls    r0, r3
        adds    r2, r2, r0
1:      movs    r0, r2
        movs    r2, #1
        call    0x08084FC8
        pop     {r0}
        bx      r0

@ 0x08087A84, end of the drawing of the options.
options_sprites:
        bl      row
        adds    r4, r0, #1
        lsls    r4, r4, #5
        adds    r4, #7                  @ y
        movs    r0, #0x38
        movs    r1, r4
        ldr     r2, =0x1E0
        movs    r3, #0x80
        ldr     r5, =0x080878CC | 1
        bl      call_r5
        ldr     r6, =ICON
        movs    r0, r6
        call    0x0808503C
        lsls    r1, r4, #16
        ldrb    r0, [r6, #20]
        orrs    r1, r0
        movs    r0, r6
        movs    r2, #0
        movs    r3, #0
        ldr     r5, =0x080850DC | 1
        bl      call_r5
        pop     {r3-r5}
        mov     r8, r3
        mov     r9, r4
        mov     r10, r5
        pop     {r4-r7}
        pop     {r0}
        bx      r0
call_r5:
        bx      r5
        .balign 4
name:   .asciz  "Convergence Championship"
        .balign 4
name_short:
        .asciz  "Championship"
        .balign 4
        .ltorg

@ In place of 0x08087DC0, the step that reads the keys: handles moving and the 4th row, the rest is the game's.
options_input:
        push    {r4-r7, lr}
        ldr     r4, =OPTIONS
        ldr     r5, =STATE
        ldrb    r0, [r4, #8]
        lsls    r0, r0, #31
        bne     game                    @ the limitation is being changed
        ldrh    r6, [r5, #6]
        movs    r0, #0xC0
        tst     r6, r0
        beq     3f
        ldrb    r7, [r4, #4]
        movs    r1, r7
        bl      row
        movs    r2, r0                  @ 2: the limitation row is hidden
1:      movs    r0, #0x40
        tst     r6, r0
        beq     2f
        subs    r1, #2
2:      adds    r1, #1
        movs    r0, #3
        ands    r1, r0
        cmp     r1, #2
        bne     2f
        cmp     r2, #2
        beq     1b
2:      strb    r1, [r4, #4]
        movs    r0, r7
        movs    r1, #0
        bl      icon
        ldrb    r0, [r4, #4]
        movs    r1, #1
        bl      icon
        ldrb    r0, [r4, #4]
        cmp     r0, #3
        bne     2f
        bl      row
2:      adds    r0, #1
        lsls    r0, r0, #5
        call    0x080872F8              @ the bright row
        movs    r0, #0
        call    SOUND
        movs    r0, #0xC0
        bics    r6, r0
        strh    r6, [r5, #6]
3:      ldrb    r0, [r4, #4]
        cmp     r0, #3
        bne     game
        lsls    r0, r6, #31
        beq     game
        ldr     r0, =SAVE + 0x14A3
        ldrb    r0, [r0]
        call    DECK_BAD
        lsls    r0, r0, #24
        beq     4f
        movs    r0, #0                  @ the game's message, then its deck screen
        strb    r0, [r4, #7]
        movs    r5, #3
        b       5f
4:      ldr     r0, =LAUNCH
        str     r0, [r4]
        movs    r5, #4
5:      strb    r5, [r4, #5]
        movs    r0, #1
        cmp     r5, #3
        bne     6f
        movs    r0, #3
6:      call    SOUND
        call    0x08087CF8
        call    0x08087918
        movs    r0, #1
        pop     {r4-r7}
        pop     {r1}
        bx      r1
game:   pop     {r4-r7}
        pop     {r3}
        mov     lr, r3
        goto    0x08087DC0
        .balign 4
        .ltorg

@ ---- the save block and the draw ----

@ r0 = block: its checksum -> r0. Changes r1-r3.
checksum:
        movs    r1, #0
        ldr     r2, =0x1505
1:      lsls    r3, r2, #5
        adds    r2, r2, r3
        ldrb    r3, [r0, r1]
        adds    r2, r2, r3
        adds    r1, #1
        cmp     r1, #B_SUM
        bne     1b
        movs    r0, r2
        bx      lr

@ r0 = block: -> 1 if it is whole and holds a sound list of opponents, else 0.
valid:
        push    {r4-r6, lr}
        movs    r4, r0
        ldr     r0, [r4, #B_MAGIC]
        ldr     r1, =MAGIC
        cmp     r0, r1
        bne     no
        ldrb    r0, [r4, #B_VERSION]
        cmp     r0, #VERSION
        bne     no
        movs    r0, r4
        bl      checksum
        ldr     r1, [r4, #B_SUM]
        cmp     r0, r1
        bne     no
        movs    r5, #0                  @ the opponents seen, one bit each
        movs    r6, #B_NAMES
1:      ldrb    r0, [r4, r6]
        subs    r1, r0, #1
        cmp     r1, #27
        bhi     no
        movs    r1, #1
        lsls    r1, r0
        tst     r5, r1
        bne     no
        orrs    r5, r1
        adds    r6, #1
        cmp     r6, #B_NAMES + PLACES
        bne     1b
        movs    r0, #1
        b       2f
no:     movs    r0, #0
2:      pop     {r4-r6}
        pop     {r1}
        bx      r1

@ r0 = block to fill: the newest whole copy -> r0 = 1, or 0 if there is none.
load:
        push    {r4-r6, lr}
        sub     sp, #BLOCK
        movs    r4, r0
        ldr     r0, =SLOT_0
        movs    r1, r4
        bl      read_block
        movs    r0, r4
        bl      valid
        movs    r5, r0
        ldr     r0, =SLOT_0 + SLOT_STEP
        mov     r1, sp
        bl      read_block
        mov     r0, sp
        bl      valid
        cmp     r0, #0
        beq     2f                      @ no second copy: the first one or nothing
        cmp     r5, #0
        beq     1f
        ldr     r0, [sp, #B_COUNTER]
        ldr     r1, [r4, #B_COUNTER]
        cmp     r0, r1
        blo     2f
1:      movs    r5, #1
        mov     r0, sp
        movs    r1, r4
        ldmia   r0!, {r2, r3, r6}       @ BLOCK bytes: 5 x 12 + 4
        stmia   r1!, {r2, r3, r6}
        ldmia   r0!, {r2, r3, r6}
        stmia   r1!, {r2, r3, r6}
        ldmia   r0!, {r2, r3, r6}
        stmia   r1!, {r2, r3, r6}
        ldmia   r0!, {r2, r3, r6}
        stmia   r1!, {r2, r3, r6}
        ldmia   r0!, {r2, r3, r6}
        stmia   r1!, {r2, r3, r6}
        ldr     r2, [r0]
        str     r2, [r1]
2:      movs    r0, r5
        add     sp, #BLOCK
        pop     {r4-r6}
        pop     {r1}
        bx      r1

read_block:                             @ r0 = copy in the save, r1 = to
        push    {lr}
        movs    r2, #BLOCK
        ldr     r3, =READ_SAVE | 1
        bl      call_r3
        pop     {r0}
        bx      r0

@ r0 = block: writes it over the older copy.
store:
        push    {r4, lr}
        movs    r4, r0
        ldr     r0, [r4, #B_COUNTER]
        adds    r0, #1
        str     r0, [r4, #B_COUNTER]
        movs    r0, r4
        bl      checksum
        str     r0, [r4, #B_SUM]
        ldr     r1, [r4, #B_COUNTER]
        lsls    r1, r1, #31
        lsrs    r1, r1, #31 - 8         @ odd counter: SLOT_STEP
        ldr     r0, =SLOT_0
        adds    r1, r1, r0
        movs    r0, r4
        movs    r2, #BLOCK
        ldr     r3, =WRITE_SAVE | 1
        bl      call_r3
        pop     {r4}
        pop     {r1}
        bx      r1

@ r0 = block to fill: the running tournament; if there is none, a new one is drawn and saved.
ensure:
        push    {r4, lr}
        movs    r4, r0
        bl      load
        cmp     r0, #0
        beq     1f
        ldrb    r0, [r4, #B_ACTIVE]
        cmp     r0, #1
        beq     2f
1:      movs    r0, r4
        bl      draw_new
2:      pop     {r4}
        pop     {r0}
        bx      r0

@ r0 = block to fill: a new tournament, one opponent from the band of each place. Saved at once.
draw_new:
        push    {r4-r7, lr}
        movs    r4, r0
        bl      load                    @ for its counter: the new block must win over both copies
        cmp     r0, #0
        beq     1f
        ldr     r0, [r4, #B_COUNTER]
1:      movs    r1, #0
        movs    r2, #0
2:      str     r1, [r4, r2]
        adds    r2, #4
        cmp     r2, #BLOCK
        bne     2b
        str     r0, [r4, #B_COUNTER]
        ldr     r0, =MAGIC
        str     r0, [r4, #B_MAGIC]
        movs    r0, #VERSION
        strb    r0, [r4, #B_VERSION]
        movs    r0, #1
        strb    r0, [r4, #B_ACTIVE]
        movs    r5, #0                  @ place
        movs    r6, #0                  @ the opponents taken, one bit each
3:      ldr     r3, =RANDOM | 1
        bl      call_r3
        ldr     r7, =DRAW
        lsls    r1, r5, #1
        adds    r7, r7, r1
        ldrb    r1, [r7, #1]
        ldr     r3, =MODULO | 1
        bl      call_r3
        ldrb    r1, [r7]
        adds    r0, r0, r1
        movs    r1, #1
        lsls    r1, r0
        tst     r6, r1
        bne     3b                      @ already in: again
        orrs    r6, r1
        movs    r1, r4
        adds    r1, #B_NAMES
        strb    r0, [r1, r5]
        adds    r5, #1
        cmp     r5, #PLACES
        bne     3b
        ldr     r3, =RANDOM | 1
        bl      call_r3
        movs    r1, #7
        ands    r0, r1
        strb    r0, [r4, #B_TIE]
        movs    r0, r4
        bl      store
        pop     {r4-r7}
        pop     {r0}
        bx      r0

        .balign 4
        .ltorg

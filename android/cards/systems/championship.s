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
        .set VERSION,    1
@ The block:
        .set B_MAGIC,    0
        .set B_VERSION,  4              @ u8
        .set B_ACTIVE,   5              @ u8, 1 = a tournament is running
        .set B_PENDING,  6              @ u8, opponent of the duel being played, 0 = none
        .set B_COUNTER,  8              @ u32, the higher one of the two copies counts
        .set B_ABANDONED, 12            @ u8, duels lost by leaving them
        .set B_VOID,     13             @ u8, duels not counted after a technical failure
        .set B_NAMES,    16             @ 7 x u8, the opponents; first three = the player's group
        .set B_RECORDS,  24             @ 7 x {total, wins, losses, draws}, as the game keeps them
        .set B_SUM,      60             @ u32, checksum of all before
        .set PLACES,     7

        .set DRAW,       0x4B1D4B23     @ placeholder: PLACES x {first opponent, how many}

        .set MODE,       0x4B1D4B24     @ placeholder: entry 2, | 1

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
        .set SWITCH,     0x08082ED0     @ to the mode r0
        .set FADE_OUT,   0x08083A10     @ speed -> not 0 when done
        .set SOUND,      0x080858AC     @ 0 move, 1 yes, 3 error
        .set DECK_BAD,   0x08085758     @ deck number -> not 0 (8 bits) = not allowed
        .set TO_OPTIONS, 0x08088240

.macro  entry   to
        b       \to
        .balign 4, 0
.endm
.macro  call    to
        ldr     r3, =\to | 1
        bl      call_r3
.endm
.macro  goto    to, by=r3
        ldr     \by, =\to | 1
        bx      \by
.endm

        entry   ensure                  @ 0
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

@ ---- in the game's own routines: each does the game's work unless the tournament runs ----

@ 0x0808A350, r0 = opponent: can they be met? In the tournament: are they in it?
available:
        push    {r4-r6, lr}
        lsls    r0, r0, #16
        lsrs    r4, r0, #16
        bl      running
        bne     1f
        ldr     r1, =SAVE
        goto    0x0808A358
1:      sub     sp, #BLOCK
        mov     r0, sp
        movs    r1, r4
        bl      find
        cmp     r0, #0
        beq     2f
        movs    r0, #1
2:      add     sp, #BLOCK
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
        movs    r1, r4
        bl      find
        movs    r1, r5
        bl      count
        mov     r0, sp
        movs    r1, #0
        strb    r1, [r0, #B_PENDING]
        bl      store
        add     sp, #BLOCK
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
        cmp     r0, #0
        beq     3f
        movs    r0, r4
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
        movs    r6, #1
        b       m_step
m_choose:
        call    0x0802F138              @ the campaign's: choose, and draw who starts
        lsls    r0, r0, #16
        beq     m_stay
        ldr     r0, =DUEL
        ldrb    r0, [r0]
        movs    r1, #0x3E
        tst     r0, r1
        beq     m_leave                 @ B, or a place without opponent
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
        bl      find
        movs    r1, #2
        bl      count
        movs    r0, #0
        strb    r0, [r4, #B_PENDING]
        ldrb    r0, [r4, #B_ABANDONED]
        cmp     r0, #255
        beq     2f
        adds    r0, #1
2:      strb    r0, [r4, #B_ABANDONED]
        mov     r0, sp
        bl      store
1:      mov     r0, sp
        bl      load
        add     sp, #BLOCK
        pop     {r4}
        pop     {r1}
        bx      r1

@ r0 = opponent: notes in the save that the duel has begun -> 0 if they are not in it or it cannot be saved.
begin:
        push    {r4, lr}
        sub     sp, #BLOCK
        movs    r4, r0
        movs    r1, r0
        mov     r0, sp
        bl      find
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
4:      ldr     r0, =MODE
        adds    r0, #4                  @ entry 3, launch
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
        movs    r0, r4
        bl      store
        pop     {r4-r7}
        pop     {r0}
        bx      r0

        .balign 4
        .ltorg

@ The Convergence Championship.
@
@ Its data is a block of its own in the unused part of the save memory (the game uses the first
@ 0x14B0 bytes of 32 KB). There are two copies, written in turn: if one is damaged or half
@ written, the other one still holds the state before. Nothing is kept in work memory, each routine reads
@ the block onto the stack. The campaign's own save is never written from here.
@
@ make_patch.py fills in the placeholder. Build: ../effects/build.sh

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

        .set RANDOM,     0x08085420     @ -> r0, 15 bits
        .set MODULO,     0x08099940     @ r0 % r1, unsigned
        .set READ_SAVE,  0x080995B4     @ from, to, bytes
        .set WRITE_SAVE, 0x080996EC     @ from, to, bytes; up to three tries -> 0 = done

        b       ensure                  @ 0
        nop
        b       draw_new                @ 1
        nop

call_r3:
        bx      r3
        .balign 4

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

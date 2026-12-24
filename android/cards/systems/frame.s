@ The Convergence Monsters' own frame colour. The game picks a card's frame by its kind, in
@ seven places; there a Convergence Monster gets a frame of its own instead of the Fusion one:
@
@  small, big  the moving cards, large and small. They share one palette of 16 colours, all
@              in use. Ours have the shape of the Ritual frame, and its two colours are
@              changed to ours, and back again when the next Ritual Monster is drawn.
@  field       cards lying on the field: the Fusion shape with palette 4. The field uses only
@              the second half of that one, so ours go into the first.
@  picture     the detailed frame: a recoloured copy of the Fusion one, made by make_patch.py.
@
@ make_patch.py fills in the placeholders. Build: ../effects/build.sh

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set MONSTERS,   0x4B1D4B1E     @ placeholder, the same table as in convergence.s
        .set M_SIZE,     96
        .set FRAME,      0x4B1D4B22     @ placeholder:
        .set F_MOVING,   0              @   2 colours, main and light
        .set F_FIELD,    4              @   5 colours
        .set F_PICTURE,  16             @   address of the detailed frame

        .set KONAMI_IDS, 0x08099A64
        .set CARDS,      0x08663A00
        .set MOVING_COLOURS, 0x05000230 @ sprite palette 1, colours 8 and 9
        .set RITUAL_COLOURS, 0x72805660
        .set FIELD_COLOURS,  0x05000082 @ background palette 4, from colour 1
        .set RITUAL_BIG, 0x0867A3CC
        .set PICTURES,   0x08C53848     @ detailed frames by kind

        b       small
        nop
        b       field
        nop
        b       picture
        nop
        b       view
        nop
        b       big
        nop
        b       big_r6
        nop
        b       big_r7
        nop

@ The first four of these stand at the start of a routine: r0 = card number. They change
@ nothing but r0, r1 and r3, like the routines themselves, and go on there if it is not ours.
small:
        push    {r2, lr}
        bl      colours
        bne     1f
        ldr     r3, =0x0807BC19
        b       go_on
1:      movs    r0, #0x90
        b       done

big:
        push    {r2, lr}
        bl      colours
        bne     1f
        ldr     r3, =0x0802DA3D
        b       go_on
1:      ldr     r0, =RITUAL_BIG
        b       done

field:
        push    {r2, lr}
        bl      is_ours
        bne     1f
        ldr     r3, =0x0807BC6D
        b       go_on
1:      ldr     r0, =FRAME
        ldr     r1, =FIELD_COLOURS
        movs    r3, #F_FIELD
2:      ldrh    r2, [r0, r3]
        strh    r2, [r1]
        adds    r1, #2
        adds    r3, #2
        cmp     r3, #F_FIELD + 10
        blo     2b
        ldr     r0, =0x20A6             @ the caller adds palette 2
        b       done

picture:
        push    {r2, lr}
        bl      is_ours
        bne     1f
        ldr     r3, =0x08080205
go_on:                                  @ after the replaced instructions
        lsls    r0, r0, #16
        lsrs    r0, r0, #14
        ldr     r1, =CARDS
        adds    r0, r0, r1
        pop     {r2}
        push    {r3}
        ldr     r3, [sp, #4]
        mov     lr, r3
        pop     {r3}
        add     sp, #4
        bx      r3
1:      ldr     r0, =FRAME
        ldr     r0, [r0, #F_PICTURE]
done:
        pop     {r2}
        pop     {r3}
        bx      r3

@ At 0x08095568: r6 = card number, r8 = kind. r0 = where the frame's address is.
view:
        movs    r0, r6
        bl      is_ours
        bne     1f
        mov     r2, r8
        lsls    r0, r2, #2
        ldr     r1, =PICTURES
        adds    r0, r0, r1
        b       2f
1:      ldr     r0, =FRAME
        adds    r0, #F_PICTURE
2:      ldr     r3, =0x08095571
        bx      r3

@ At 0x08076F14 (r6 = card number, r5 = tiles) and 0x08077114 (r7, r4).
big_r6:
        movs    r0, r6
        bl      colours
        bne     1f
        lsls    r0, r6, #2
        ldr     r3, =0x08076F1D
        b       2f
1:      ldr     r5, =RITUAL_BIG
        ldr     r3, =0x08076F77
        bx      r3
big_r7:
        movs    r0, r7
        bl      colours
        bne     1f
        lsls    r0, r7, #2
        ldr     r3, =0x0807711D
2:      ldr     r1, =CARDS
        adds    r0, r0, r1
        ldr     r1, [r0]
        movs    r0, #0xF8
        bx      r3
1:      ldr     r4, =RITUAL_BIG
        ldr     r3, =0x08077177
        bx      r3

@ As is_ours, and sets the two colours for one of ours or for a Ritual Monster.
colours:
        push    {r0, lr}
        bl      is_ours
        bne     1f
        ldr     r0, [sp]
        lsls    r0, r0, #17
        lsrs    r0, r0, #15
        ldr     r1, =CARDS
        ldr     r1, [r1, r0]
        lsls    r2, r1, #7
        lsrs    r2, r2, #27
        cmp     r2, #0x14               @ Spell, Trap
        bhi     3f
        lsls    r1, r1, #12
        lsrs    r1, r1, #30
        cmp     r1, #3
        bne     3f
        ldr     r1, =RITUAL_COLOURS
        movs    r2, #0
        b       2f
1:      ldr     r1, =FRAME
        ldr     r1, [r1, #F_MOVING]
        movs    r2, #1
2:      ldr     r0, =MOVING_COLOURS
        str     r1, [r0]
        b       4f
3:      movs    r2, #0
4:      pop     {r0}
        pop     {r3}
        cmp     r2, #0
        bx      r3

@ r0 = card number, kept; "ne" if it is a Convergence Monster. Changes r1-r3.
is_ours:
        push    {r0}
        lsls    r0, r0, #17
        lsrs    r0, r0, #16
        ldr     r1, =KONAMI_IDS
        ldrh    r2, [r1, r0]
        ldr     r3, =MONSTERS
1:      ldrh    r1, [r3]
        cmp     r1, #0
        beq     2f
        cmp     r1, r2
        beq     3f
        adds    r3, #M_SIZE
        b       1b
3:      movs    r1, #1
2:      pop     {r0}
        cmp     r1, #0
        bx      lr

        .align  2
        .pool

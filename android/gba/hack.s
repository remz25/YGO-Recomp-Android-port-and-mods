@ Where the game enters hack.c, in the ROM for emulators (make_gba.py). The table: entries by hook; then what the
@ two face routines did before (make_gba.py fills that in). Addresses are the European ROM's.
        .syntax unified
        .cpu arm7tdmi
        .thumb
        .section .start, "ax"
        .word   sprite_face_hook, field_face_hook, draw_field_hook, add_sprite_hook, add_scaled_hook, upload_hook, mix_entry, raigeki_hook
next_sprite_face:       .word   0
next_field_face:        .word   0
        .word   film_step                       @ the routines' own jumps are made by make_gba.py

@ The mixer, and with it this address, is in every save state: it has to stay the same from version to version.
        .org    0x100
        .arm
mix_entry:
        ldr     pc, mix_entry_to
mix_entry_to:   .word   mix_hook
        .thumb

@ 0x0807BC10 and 0x0807BC64: r0 = card. They go on in frame.s.
        .thumb_func
sprite_face_hook:
        ldr     r3, =0x02032000 + 4
        strh    r0, [r3]
        ldr     r3, next_sprite_face_
        ldr     r3, [r3]
        bx      r3
        .thumb_func
field_face_hook:
        ldr     r3, =0x02032000 + 6
        strh    r0, [r3]
        ldr     r3, next_field_face_
        ldr     r3, [r3]
        bx      r3
        .align  2
next_sprite_face_:      .word   next_sprite_face
next_field_face_:       .word   next_field_face

@ 0x0807AB50: r0, r1 = column, row; r2 = first of 4x4 tiles and palette.
        .thumb_func
draw_field_hook:
        push    {r0, r1, r2, lr}
        bl      draw_field_card
        movs    r3, r0
        pop     {r0, r1, r2}
        cmp     r3, #0
        pop     {r3}
        beq     1f
        bx      r3
1:      mov     lr, r3
        push    {r4, lr}
        lsls    r2, r2, #16
        lsls    r0, r0, #16
        lsrs    r0, r0, #16
        ldr     r3, =0x0807AB58 | 1
        bx      r3

@ 0x08083F0C: r2 = first tile, priority, palette. Two more values on the stack are possible: it is put back as it was.
        .thumb_func
add_sprite_hook:
        push    {r0, r1, r2, lr}
        movs    r0, r2
        bl      sprite_tile
        str     r0, [sp, #8]
        pop     {r0, r1, r2}
        pop     {r3}
        mov     lr, r3
        push    {r4, r5, r6, r7, lr}
        lsls    r1, r1, #16
        lsrs    r1, r1, #16
        lsls    r2, r2, #16
        ldr     r3, =0x08083F14 | 1
        bx      r3

@ 0x08084610, the same for enlarged cards; r3 is used there.
        .thumb_func
add_scaled_hook:
        push    {r0, r1, r2, r3, lr}
        movs    r0, r2
        bl      sprite_tile
        str     r0, [sp, #8]
        ldr     r0, [sp, #16]
        mov     lr, r0
        pop     {r0, r1, r2, r3}
        add     sp, #4
        push    {r4, r5, r6, r7, lr}
        mov     r7, r10
        mov     r6, r9
        mov     r5, r8
        push    {r5, r6, r7}
        sub     sp, #4
        ldr     r4, =0x08084620 | 1
        mov     r12, r4
        lsls    r1, r1, #16
        lsrs    r4, r1, #16
        bx      r12

@ 0x08083068: the main loop uploads sprites and layers, once a frame.
        .thumb_func
upload_hook:
        push    {lr}
        bl      every_frame
        ldr     r3, =after_upload_entry
        mov     lr, r3
        push    {r4, r5, r6, r7, lr}            @ the game's routine comes back to us
        ldr     r4, =0x03000040
        ldr     r0, =0x0000024E
        adds    r2, r4, r0
        ldr     r3, =0x08083070 | 1
        bx      r3
        .thumb_func
after_upload_entry:
        bl      after_upload
        pop     {r3}
        bx      r3

@ 0x08042CB0, Raigeki's effect: r0 = effect. While our animation runs it says "call me again" (0x80) and does nothing.
        .thumb_func
raigeki_hook:
        push    {r0, r1, r2, lr}
        bl      raigeki
        movs    r3, r0
        pop     {r0, r1, r2}
        cmp     r3, #0
        pop     {r3}
        beq     1f
        movs    r0, #0x80
        bx      r3
1:      mov     lr, r3
        push    {r4, r5, r6, lr}
        movs    r4, r0
        movs    r0, #4
        ldrb    r1, [r4, #4]
        ldr     r3, =0x08042CB8 | 1
        bx      r3
        .pool

@ The compiler's divisions, by the BIOS; ours are of small positive numbers.
        .global __aeabi_idiv, __aeabi_uidiv, __aeabi_idivmod, __aeabi_uidivmod
        .thumb_func
__aeabi_idiv:
        .thumb_func
__aeabi_uidiv:
        .thumb_func
__aeabi_idivmod:
        .thumb_func
__aeabi_uidivmod:
        svc     #6                              @ r0 = result, r1 = rest; changes r3
        bx      lr

@ 0x080991B8, the end of the game's sound mixer, which runs in work memory (from 0x03004F18) for every 16 samples: left in
@ 0x03005834, right 32 bytes on, 8 bits each. Adds the theme: four samples at a time, or one by one while it fades.
@ hack.c: struct Music.
        .set MUSIC, 0x02032008
        .set M_AT, 0
        .set M_START, 4
        .set M_END, 8
        .set M_VOLUME, 12
        .set M_FADE, 16
        .set M_SOUND, 20
        .set M_SOUND_END, 24
        .arm
        .align  2
        .macro  mix with
        ldr     r9, [r3]
        and     r10, r9, r8
        and     r11, \with, r8
        add     r10, r10, r11
        eor     r9, r9, \with
        bic     r9, r9, r8
        eor     r10, r10, r9
        str     r10, [r3], #4
        .endm
mix_hook:
        add     sp, sp, #0xD0
        ldr     r0, =MUSIC
        ldr     r1, [r0, #M_AT]
        cmp     r1, #0
        beq     3f
        ldr     r3, =0x03005834
        ldr     r2, [r0, #M_VOLUME]
        ldr     r12, [r0, #M_FADE]
        cmp     r12, #0
        bne     4f
        ldmia   r1!, {r4-r7}
        ldr     r8, =0x7F7F7F7F
        mix     r4
        mix     r5
        mix     r6
        mix     r7
        add     r3, r3, #16
        mix     r4
        mix     r5
        mix     r6
        mix     r7
2:      ldr     r2, [r0, #M_END]
        cmp     r1, r2
        ldrhs   r1, [r0, #M_START]
        str     r1, [r0, #M_AT]
3:      ldr     r1, [r0, #M_SOUND]
        cmp     r1, #0
        bne     6f
7:      ldr     r0, =0x040000A0
        ldr     pc, =0x03005098
4:      subs    r2, r2, r12

        movle   r1, #0                  @ silent: stop
        strle   r1, [r0, #M_AT]
        ble     3b
        str     r2, [r0, #M_VOLUME]
        mov     r2, r2, lsr #6          @ 0-256
        mov     r4, #16
5:      ldrsb   r5, [r1], #1
        mul     r6, r5, r2
        ldrb    r7, [r3, #32]
        add     r7, r7, r6, asr #8
        strb    r7, [r3, #32]
        ldrb    r7, [r3]
        add     r7, r7, r6, asr #8
        strb    r7, [r3], #1
        subs    r4, r4, #1
        bne     5b
        b       2b
6:      ldr     r3, =0x03005834                 @ an animation's sound: loud, so the sum is kept within 8 bits
        mov     r4, #16
8:      ldrsb   r5, [r1], #1
        ldrsb   r7, [r3, #32]
        add     r7, r7, r5
        cmp     r7, #127
        movgt   r7, #127
        cmn     r7, #128
        mvnlt   r7, #127
        strb    r7, [r3, #32]
        ldrsb   r7, [r3]
        add     r7, r7, r5
        cmp     r7, #127
        movgt   r7, #127
        cmn     r7, #128
        mvnlt   r7, #127
        strb    r7, [r3], #1
        subs    r4, r4, #1
        bne     8b
        ldr     r2, [r0, #M_SOUND_END]
        cmp     r1, r2
        movhs   r1, #0
        str     r1, [r0, #M_SOUND]
        b       7b
        .pool

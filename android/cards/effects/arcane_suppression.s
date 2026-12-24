@ Arcane Suppression: "While this monster remains face-up on the field, your
@ opponent cannot activate Spell Cards."
@
@ Runs in front of the game's "may this card be activated?" routine, 0x0803E06C:
@ r0 = chain entry, r1 = entry it responds to or 0, r2 = flag. Returns 0 for no.
@ Nothing is stored: the field is asked each time, so the effect ends by itself
@ when the monster leaves, is turned face-down or changes sides.
@ Build: ./build.sh. make_patch.py replaces CARD_ID with the slot's Konami ID.

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set CARD_ID,    0x4B1D4B1D     @ placeholder
        .set CARD_STATS, 0x08663A00     @ u32 per card, type in bits 20-24
        .set CHAIN,      0x0201A8E0     @ 16 entries of 20 bytes
        .set ZONE_FLAGS, 0x0201BFDA     @ first zone + 0xA; bit 1 = face-up
        .set COUNT_FACE_UP, 0x08018299  @ (player, Konami ID), not disabled ones
        .set GATE_REST,  0x0803E075     @ the routine after its first 4 instructions
        @ Return addresses of the two callers that ask about cards on the field
        .set FROM_FIELD_MENU, 0x0803E311
        .set FROM_FIELD_AI,   0x08074C95

        push    {r0-r2, r4, r5, lr}
        movs    r4, r0
        ldrh    r1, [r4]                @ a Spell Card?
        lsls    r1, r1, #2
        ldr     r0, =CARD_STATS
        ldr     r0, [r0, r1]
        lsls    r0, r0, #7
        lsrs    r0, r0, #27
        cmp     r0, #0x16
        bne     allow

        ldr     r0, =CHAIN              @ already activated: leave it alone
        subs    r0, r4, r0
        ldr     r1, =16 * 20
        cmp     r0, r1
        blo     allow

        ldrb    r5, [r4, #2]            @ r5 = who wants to activate it
        movs    r0, #1
        ands    r5, r0
        eors    r0, r5
        ldr     r1, =CARD_ID
        ldr     r3, =COUNT_FACE_UP
        bl      call_r3
        cmp     r0, #0
        ble     allow

        ldr     r0, [sp, #20]           @ a Spell that is already face-up goes on working
        ldr     r1, =FROM_FIELD_MENU
        cmp     r0, r1
        beq     on_field
        ldr     r1, =FROM_FIELD_AI
        cmp     r0, r1
        bne     refuse
on_field:
        ldrh    r0, [r4, #2]            @ zone, bits 4-9
        lsls    r0, r0, #22
        lsrs    r0, r0, #26
        movs    r1, #0x98
        muls    r0, r1, r0
        ldr     r1, =0x13C4
        muls    r1, r5, r1
        adds    r0, r0, r1
        ldr     r1, =ZONE_FLAGS
        ldrb    r0, [r0, r1]
        movs    r1, #2
        tst     r0, r1
        bne     allow

refuse:
        pop     {r0-r2, r4, r5}
        pop     {r1}
        movs    r0, #0
        bx      r1

allow:
        pop     {r0-r2, r4, r5}
        pop     {r3}
        mov     lr, r3
        push    {r4-r7, lr}             @ the 4 instructions the jump replaced
        mov     r7, r9
        mov     r6, r8
        push    {r6, r7}
        ldr     r3, =GATE_REST
call_r3:
        bx      r3

        .pool

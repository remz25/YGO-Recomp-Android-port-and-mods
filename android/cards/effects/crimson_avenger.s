@ Crimson Avenger: "When this monster destroys an opponent's monster by battle
@ and sends it to the Graveyard, inflict 500 damage to your opponent."
@
@ Two routines. The first runs near the end of 0x0802BBB4, which the game calls
@ for each monster that battle sends to the Graveyard, and queues the trigger.
@ The second, at RESOLVE, is the card's entry in the effect table.
@ Nothing is stored outside the game's own list of waiting triggers.
@ Build: ./build.sh. make_patch.py replaces CARD_ID with the slot's Konami ID.

        .syntax unified
        .cpu arm7tdmi
        .thumb
        .text

        .set CARD_ID,    0x4B1D4B1D     @ placeholder
        .set KONAMI_IDS, 0x08099A64     @ u16 per card
        .set BATTLE,     0x0201AC00     @ +1 zones: attacker bits 2-4, defender bits 5-7
                                        @ +8 + 12 * player: bit 3 destroyed, bits 7-11 type
        .set FIGHTERS,   0x0201AC20     @ copies of both zones, 0x98 bytes, by player
        .set TURN,       0x0201E782     @ bit 1 = turn player
        .set HA_DES,     0x14B5         @ Dark Ruler Ha Des
        .set FIEND,      3
        .set DAMAGE,     500
        .set QUEUE_TRIGGER, 0x0803203D  @ (card | zone<<16 | place<<21 | event<<25 | player<<31, 0)
        .set MONSTER_TO_GRAVE, 0x0805E7ED       @ the call the jump replaced
        .set COUNT_FACE_UP, 0x08018425  @ (player, Konami ID), monsters only
        .set EFFECT_DAMAGE, 0x0802CF69  @ (player, amount)
        .set BACK,       0x0802BFF9

@ r5 = player whose monster was destroyed. r0-r3 are free, r4-r7 are kept.
        push    {r4-r7}
        movs    r4, #1
        subs    r4, r4, r5              @ r4 = player of the other fighter
        ldr     r6, =FIGHTERS
        movs    r0, #0x98
        muls    r0, r4, r0
        adds    r6, r6, r0
        ldrh    r7, [r6]
        lsls    r7, r7, #17
        lsrs    r7, r7, #17             @ r7 = its card number
        ldr     r0, =KONAMI_IDS
        lsls    r1, r7, #1
        ldrh    r0, [r0, r1]
        ldr     r1, =CARD_ID
        cmp     r0, r1
        bne     done
        adds    r6, #0x95
        ldrb    r0, [r6]                @ its effect is switched off
        lsls    r0, r0, #28
        bmi     done

        ldr     r6, =BATTLE
        movs    r0, #12
        muls    r0, r4, r0
        adds    r0, r0, r6
        ldrb    r0, [r0, #8]
        movs    r1, #2 << 5             @ place 2 = field, in bits 21-24 of the trigger
        lsls    r0, r0, #28
        bpl     survived

        movs    r0, #12                 @ Destroyed as well. Against a Fiend beside Dark
        muls    r0, r5, r0              @ Ruler Ha Des its effect is cancelled
        adds    r0, r0, r6
        ldrh    r0, [r0, #8]
        lsls    r0, r0, #20
        lsrs    r0, r0, #27
        cmp     r0, #FIEND
        bne     from_grave
        movs    r0, r5
        ldr     r1, =HA_DES
        ldr     r3, =COUNT_FACE_UP
        bl      call_r3
        cmp     r0, #0
        bgt     done
from_grave:
        movs    r1, #3 << 5             @ place 3 = Graveyard
survived:
        ldrb    r2, [r6, #1]            @ its zone
        lsrs    r3, r2, #5
        ldr     r0, =TURN
        ldrb    r0, [r0]
        lsrs    r0, r0, #1
        eors    r0, r4
        lsls    r0, r0, #31
        bne     has_zone                @ not the turn player: the defender
        lsls    r3, r2, #27
        lsrs    r3, r3, #29
has_zone:
        orrs    r1, r3
        lsls    r1, r1, #16
        orrs    r1, r7
        movs    r0, #0x17               @ event 0x17, battle finished
        lsls    r0, r0, #25
        orrs    r0, r1
        lsls    r4, r4, #31
        orrs    r0, r4
        movs    r1, #0
        ldr     r3, =QUEUE_TRIGGER
        bl      call_r3
done:
        pop     {r4-r7}
        movs    r0, r5
        movs    r1, #1
        ldr     r3, =MONSTER_TO_GRAVE
        bl      call_r3
        movs    r0, r5
        ldr     r3, =BACK
call_r3:
        bx      r3

        .pool

@ r0 = own chain entry; returns 0 when finished.
        .org    0xE0
RESOLVE:
        push    {lr}
        ldrb    r1, [r0, #4]            @ negated
        lsls    r1, r1, #29
        bmi     resolved
        ldrb    r1, [r0, #2]
        movs    r0, #1
        bics    r0, r1                  @ the opponent
        ldr     r1, =DAMAGE
        ldr     r3, =EFFECT_DAMAGE
        bl      call_r3
resolved:
        movs    r0, #0
        pop     {r1}
        bx      r1

        .pool

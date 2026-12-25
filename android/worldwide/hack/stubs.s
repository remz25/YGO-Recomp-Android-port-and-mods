@ Where the game enters wwe.c: make_wwe.py reads this table and makes the jumps.
        .section .start, "ax"
        .word   day_begins, map_step, map_chosen, map_duel_over, make_deck, make_our_pack, new_game, speech, background
@ converge.c
        .word   menu_actions, fusion_action, arrived, idle, list_for, monster_with_bonus, new_turn, may_act, destroy_card, battle, won_battle, resolve, stein, trade_card

@ Link trade, right after a card was chosen from the trunk: r0 = its place (r1 + r2), r3 = its number, 0 = none. A Convergence Monster counts
@ as none: they come from the Shadow Encounters only.
        .thumb_func
trade_card:
        adds    r0, r1, r2
        ldrh    r3, [r0]
        ldr     r0, =1087
        cmp     r3, r0
        blo     1f
        movs    r3, #0
1:      bx      lr
        .pool

@ Where the game enters wwe.c: make_wwe.py reads this table and makes the jumps.
        .section .start, "ax"
        .word   day_begins, map_step, map_chosen, map_duel_over, make_deck, make_our_pack, new_game, speech, background
@ converge.c
        .word   menu_actions, fusion_action, arrived, idle, list_for, monster_with_bonus, new_turn, may_act, destroy_card, battle, won_battle, resolve, stein

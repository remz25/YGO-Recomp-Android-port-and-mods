# The computer plays better

`cards/systems/ai.s` changes the computer's main phase in the campaign and the Championship. Whether a card may be played
and which attack is good is still decided by the game's own checks.

| Situation | Before | Now |
|---|---|---|
| It can win a battle | draw cards stay in the hand | first Pot of Greed, Upstart Goblin, Fusion Sage, Graceful Charity (with 8 or more cards in the Deck and 6 or fewer in the hand) |
| You have a card in a Spell or Trap zone | Harpie's Feather Duster often stays in the hand | played before the attack |
| You have more Spells and Traps on the field than it has | Heavy Storm **never played** | played before the attack |
| You have two or more monsters | attacks one, Raigeki stays in the hand | Raigeki first |
| Dark Hole | when you have any monster, or only for Sangan's or Witch's sake | if your monsters could defeat it, if you have two or more monsters more, or if your best beats its best and it does not lose more |
| No good monster in the hand | sets the first one | sets the one with the highest DEF |
| It wins already and no monster helps | ends the phase | still plays Spells while it has fewer than three monsters |
| Holding back Spells because of a set answer (Magic Jammer, White Hole and others) | rarely, from opponent 11 on often | often from opponent 6 on; in the Championship everybody |
| Elegant Egotist, Curse of the Masked Beast | **never played** | played |
| It summons Senju of the Thousand Hands or Sonic Bird | **you** had to choose the card from its Deck | it chooses, as with Sangan and its other search cards |

Opponents 1-5 keep the careless side of the original, so that the start stays easy.

**It does not see hidden cards more than before.** The original already looks at set cards for "holding back" and at the DEF
of set monsters.

## Tests

| Check | Result |
|---|---|
| 25 situations, 16 times each, before and after (`cards/tests/computer_choices.py`) | PASS |
| In the running game, whole turns: Pot of Greed, Graceful Charity, Raigeki, Feather Duster, Heavy Storm, Dark Hole (played and kept), best wall, Elegant Egotist, The Masked Beast's Ritual | PASS |
| Senju and Sonic Bird of the computer, with and without a fitting card in the Deck; then its Ritual of Relinquished | PASS |
| Senju and Sonic Bird of the player: the list appears as before, one card comes to the hand | PASS |
| 7 Completed | FAIL: the game asks for ATK or DEF, the computer never answers, the duel hangs. So it is left out, as in the original |

## Limits

* The computer does not Convergence Summon.
* It judges monsters by ATK and DEF, not by their effects.
* After summoning a monster that wins a battle it plays no more Spells in this phase, as in the original.

# New effects: status

* **Implemented**: the code exists.
* **Functional**: it works in a duel.
* **Verified**: it passed repeatable tests, including edge cases. Tests ran on
  the desktop build with the same card patch; phone results are listed apart.

| Card | Slot | Status | Seen on a phone |
|---|---|---|---|
| Arcane Suppression | Armored Zombie (no. 95) | Verified | not yet |
| Crimson Avenger | Corroding Shark (no. 523) | Verified | not yet |
| Abyssal Collector | The Illusory Gentleman (no. 894) | Verified | not yet |
| Guardian of the Last Light | Sorcerer of the Doomed (no. 780) | Verified | not yet |
| Crimson Flame Emperor and the five other Sovereigns | nos. 131, 225, 473, 266, 481, 30 | Verified, see [the report](../CONVERGENCE_TEST_REPORT.md) | not yet |
| Temporal Reversal | | Not implemented | |

The ROM file is never changed. To get an original card back, remove its entry
from `cards/cards.toml` and run `make_patch.py` again.

## Arcane Suppression

> While this monster remains face-up on the field, your opponent cannot
> activate Spell Cards.

`cards/effects/arcane_suppression.s`, 156 bytes, runs in front of the check at
`0x0803E06C` and answers "no" for a Spell when the other side has this monster
face-up. It remembers nothing, so it ends by itself.

Rulings chosen: Spells may still be set. Spells already face-up go on working,
including effects used from the field. A Spell already on the chain resolves.

| Test | Result |
|---|---|
| Player: Normal, Continuous, Equip, Field and Quick-Play Spells from the hand | playable without it, blocked with it |
| Player: set Normal and Quick-Play Spells | same |
| Setting a Spell; activating a set Trap | still possible |
| Computer: every Spell in the game, 41 turns, some also already set | 0 activated, 289 checks refused (17 activated in the same turns without it) |
| Monster face-down, or on your own side | nothing blocked |
| Monster owned by one player and controlled by the other | follows the controller |
| Destroyed by battle or by Dark Hole | Spells work again after battle; leaves normally with Dark Hole |
| Call of the Mummy already face-up | its effect can still be used |
| Save state, program restarted, loaded | still blocked; released once the monster is gone |
| Three duels without the card, old patch against new | identical steps and duel memory |

Not tested: Ritual Spells beyond the blocked case (the test hand could not
perform a ritual either way), and a control-changing card played in a duel (the
result above was set up directly in memory).

## Crimson Avenger

> When this monster destroys an opponent's monster by battle and sends it to the
> Graveyard, inflict 500 damage to your opponent.

`cards/effects/crimson_avenger.s`, 260 bytes, in two parts. The first runs at
`0x0802BFF0`, where the game has just sent a monster to the Graveyard by battle,
and queues a trigger if the other fighter was this monster. The second is its
entry in the game's effect table and does the damage. The trigger is an ordinary
chain link and waits in the game's own list, so it is part of a save state.

The effect table has a fixed length. The entry takes the place of `0x1231`, a
card that is not in this game and that no code mentions.

Rulings chosen: it also triggers when both monsters are destroyed, and when the
opponent attacks into it. If it is destroyed by a Fiend beside Dark Ruler Ha Des,
its effect is cancelled, as Ha Des's text says.

| Test | Result |
|---|---|
| Wins its attack; target in attack, defense or face-down | 500 damage, after battle damage |
| Opponent attacks into it and loses | 500 damage |
| Both destroyed | 500 damage |
| Two Crimson Avengers destroy each other | 500 damage to each player |
| It loses; nothing is destroyed; direct attack; another monster wins | no effect damage |
| Computer's copy attacks in the computer's turn | 500 damage to the player |
| Banisher of the Light out, or Cockroach Knight destroyed (not sent to the Graveyard) | no effect damage |
| Its effect switched off (set in memory) | no effect damage |
| Beside Dark Ruler Ha Des: destroyed by a Fiend / wins | none / 500 damage |
| Together with Mystic Tomato, Sangan and Giant Germ | both effects resolve in one chain |
| Opponent at 800 LP | the damage ends the duel |
| Dark Hole destroys it and others | no effect damage |
| Save state while the trigger waits, program restarted, loaded | same result as without saving |
| Three duels without either new card, 0.5.0 patch against this one | identical steps and duel memory |
| Arcane Suppression, five Spells again | still blocked |

The fields for these tests were set up in memory; the battles were then played.
Not tested: the opponent answering the trigger with a Counter Trap, and a
control-changing card played in a duel.

## Abyssal Collector

> When another monster is sent from your field to your Graveyard, gain 300 Life
> Points. This effect can only activate once per turn.

`cards/effects/abyssal_collector.s`, 484 bytes. It runs in front of `0x0805EEB8`,
which the game calls for every card that goes to the Graveyard, and acts only on
the four calls that mean "from the field". The trigger is an ordinary chain link,
with its own effect-table entry in place of `0x1397`, a card not in this game.

"Once per turn" is kept in each copy's own zone (byte +0x97, bits 2-7), so it is
part of a save state and is cleared when the copy leaves the field.

Rulings chosen: Tributes count. Each copy has its own use per turn. A Collector
that leaves together with the other monster gains nothing. A monster that belongs
to the opponent goes to their Graveyard and does not count.

| Test | Result |
|---|---|
| Another monster lost in battle, in your turn or in the computer's | +300 |
| Another monster destroyed by the computer's Fissure | +300 |
| Another monster Tributed for a Tribute Summon or for Cannon Soldier | +300 |
| Two others Tributed at once | +300, once |
| A second monster lost in the same turn, also after save, restart and load | nothing |
| Another monster lost in your next turn | +300 again |
| Two Collectors out, another monster lost | +600 |
| Two Collectors out, one lost | +300 |
| Computer has two Collectors and loses another monster | computer +600 |
| Collector itself destroyed or Tributed | nothing |
| Collector and another monster leave together (Dark Hole, two Tributes), either order | nothing |
| Opponent's monster destroyed; lost monster belongs to the opponent | nothing |
| Collector face-down, or its effect switched off | nothing |
| Banisher of the Light out | nothing |
| Own Spell used up; own set Spells destroyed by Heavy Storm | nothing |
| Together with Sangan, and with Crimson Avenger | both effects resolve |
| Save state while the trigger waits, program restarted, loaded | same result as without saving |
| Three duels without the new cards, 0.5.0 patch against this one | identical steps and duel memory |
| Arcane Suppression and Crimson Avenger tests again | still pass |

Fields were set up in memory; the moves were then played.
Not tested: the fourth route to the Graveyard (`0x0802B8D4`), a control-changing
card played in a duel, and a trigger answered with a Counter Trap. Known limit:
if a Collector returns to the hand or is removed from play while its trigger is
still waiting for a chain to end, it still gives the 300.

## Guardian of the Last Light

> If another monster you control is destroyed and sent to the Graveyard by an
> opponent's card effect, gain 1000 Life Points.

`cards/effects/guardian_of_the_last_light.s`. It runs in front of `0x0805ECE8`
and acts only on the call from `0x0802A7C2`: a monster that an effect destroyed
and that goes to the Graveyard. The trigger is an ordinary chain link, with its
own effect-table entry in place of `0x1316`, a card not in this game.

Whose effect it was: the player of the last chain entry, which is always the one
being carried out. Destructions without a chain, or that are only a consequence
of something else, are listed in the source by the address that orders them.

Rulings chosen: one card that destroys several monsters gives 1000 in total. A
Guardian destroyed by the same card gives nothing. Each copy triggers for itself.
A monster you control but do not own counts. A monster that goes because its Call
of the Haunted or Premature Burial was destroyed does not: your own card did it.

| Test | Result |
|---|---|
| Computer plays Fissure on another monster | +1000 |
| One card destroys one, two or three others | +1000 in total |
| Two Guardians out, others destroyed | +2000 |
| Both players have one, one card destroys on both sides | only the opponent of the card's player gains |
| Your own card destroys your monster | nothing |
| Raigeki or Dark Hole takes the Guardian too, first or last | nothing |
| Battle; Tribute Summon | nothing |
| Guardian face-down, or its effect switched off | nothing |
| Banisher of the Light out | nothing |
| Destroyed monster belongs to the other player | +1000 |
| Together with Abyssal Collector | both, +1300 |
| Without a chain: opponent's King Tiger Wanghu, Goblin Fan, Needle Wall, Bottomless Shifting Sand, Sword of Dragon's Soul | +1000 |
| Your own King Tiger Wanghu, Bottomless Shifting Sand | nothing |
| Opponent's Blind Destruction | trigger queued (the gain itself was not waited for) |
| Dark Dust Spirit destroys the Guardian and others | nothing |
| Premature Burial or Call of the Haunted destroyed by Heavy Storm (link set in memory) | nothing for the lost monster |
| Two links of one chain destroy something (second one simulated in memory) | second trigger is queued |
| Save state while the trigger waits, program restarted, loaded | same result as without saving |
| Three duels without the new cards, 0.5.0 patch against this one | identical steps and duel memory |
| Arcane Suppression, Crimson Avenger, Abyssal Collector: part of their tests again | still pass |

Fields were set up in memory; the moves were then played.
Not tested: Infinite Dismissal, Ekibyo Drakmord and a flipped Dark Dust Spirit
(only read in the code), a real chain with two destroying cards, a control-changing
card played in a duel, and a Counter Trap answer. Known limits: Ekibyo Drakmord
always counts as the opponent's; if both players have King Tiger Wanghu, Goblin
Fan or Infinite Dismissal face-up, theirs is taken to be the cause.

## Bone Mouse, Clown Zombie and Lord of the Skull Servants (0.12.0)

> **Bone Mouse** (Zombie, Level 1, 400/300): When this card is sent from the field to the
> Graveyard, add 1 "Skull Servant" from your Deck to your hand.
>
> **Clown Zombie** (Zombie, Level 2, 1350/0): When this card is Normal Summoned, you can Special
> Summon 1 "Skull Servant" from your hand or Graveyard in Defense Position.
>
> **Lord of the Skull Servants** (Zombie, Level 1, 0/0, in place of Dark Plant): Gains 600 ATK
> for each "Skull Servant" and "Bone Mouse" in your Graveyard.

`cards/systems/servants.s`: hooks 0x5EEB8 (sent to the Graveyard), 0x6F92C (Normal Summon) and
0x1C72C (ATK), each passed on to the earlier effects at the same place. The exact card texts are
in `cards.toml`.

| Test | Result |
|---|---|
| Lord with 3 matching cards in your own Graveyard, 1 in the opponent's | 1800 ATK |
| Mouse Tributed for a Convergence Summon | Skull Servant added, Arrival Effect still runs |
| Mouse lost in battle, yours and the computer's | Skull Servant added |
| Mouse, no Skull Servant in the Deck | nothing |
| Dark Hole on two of your Mice (one face-down) and the computer's | each player gets theirs |
| Mouse lost in battle while Abyssal Collector stays | Skull Servant added, +300 Life Points |
| Clown: from the hand; No, then from the Graveyard; No twice | works; works; nothing |
| Clown without a Skull Servant to summon, and Clown Set | no question |
| Clown flipped by an attack | nothing |
| Computer Normal Summons Clown, Skull Servant in hand or in the Graveyard | summoned face-up in Defense |
| Sangan and Giant Rat with the new limit of 1700 | list shows monsters up to 1700 only |
| Three duels of several turns against the computer with these cards and Convergence Monsters | no freeze |
| The 53 other checks of earlier effects and of Convergence Summoning | as before |
| A duel of 2415 logged steps, first card patch against this one | the same steps; some are drawn one frame later |

Fields were set up in memory; the moves were then played. Not tested: a save state made while one
of these effects waits, the other five recruiters in a duel (they share Giant Rat's routine and
number), and anything on a phone.

# Duelist Progression, Levels, Titles, Challenges, Collections: audit

**State: this was the audit. All of it was approved and is built since; what was done, and how it differs, is in [worldwide-edition.md](worldwide-edition.md).** It covers both specifications, *Duelist Progression & DP Milestones* and *Duelist Levels, Titles, Secret Challenges & Collection Rewards*.
Looked at: *Worldwide Edition* (USA, AYWE) as our build changes it (`make_wwe.py` checks the original). Events were read from a copy of the build that wrote the duel's commands down; that copy is
not in the project. **Measured** = seen in that copy; **used** = our build relies on it and its tests cover it; **read** = from the code only; **open** = still to be found out.

## Events of a duel

The game puts everything that is shown in a duel into a queue (`order`, 0x264D0; first value: command, bit 15: player).

| To count | Where | Found | Class |
|---|---|---|---|
| Spell or Trap activated | command 0x72 with the card's number, once per activation, also for Equip, Field and continuous Spells and for a set Trap; the card's data say which it is | measured: 7 Spells, Trap Hole | feasible with additional code |
| ... and not negated | the effect's call at 0x28BD4 with its "negated" bit; Equip Spells have no such call | used; measured | with limitations: count activations, not resolutions |
| Normal Summon | 0x4F328 with kind 5 | measured | feasible with additional code |
| Tribute Summon | the same, after command 0x93 for each Tribute | measured | feasible with additional code |
| Special Summon | 0x4F328 with kind 7 | measured (Monster Reborn) | feasible with additional code |
| Fusion, Ritual Summon | Special Summon of a card whose data say Fusion or Ritual, and by which card; the Ritual Spells' summon is hooked already | used; the Fusion count itself open | feasible with additional code |
| Flip Summon | command 0x7E | measured; what else sends it: open | further investigation |
| Set | 0x4F328 with kind 8 | measured; not a Summon, not counted | |
| Attack declared | commands 0x33 (at a monster) and 0x34 (directly) | measured | feasible with additional code. An attack stopped afterwards counts: it was declared |
| Battle damage, other damage, Life Points gained | battle 0x249E8; damage 0x22F18, gain 0x23038; every change passes command 0x43 | measured, used | feasible with additional code |
| Monster destroyed | by effect 0x385A8, in battle 0x53724 | used | with limitations: destruction outside these two is not seen |
| Cards drawn, turns | 0x23098; new turn 0x16898 | used | feasible with additional code |
| Lowest Life Points of the duel | looked at after each change | read | feasible with additional code |

Each count is kept in RAM and written to the save once, together with the duel's result. That covers the second counting of one duel and the loading of an old save.

## End of a duel

| Case | What the game does | Proposed rule |
|---|---|---|
| Won, lost, drawn | result 1, 2, 3 | counts |
| Surrender | command 0x40, Life Points to 0, then an ordinary defeat (measured) | open decision; can be told apart |
| Switched off, crash | no result; our own duels know that one was running | never counts. The two cannot be told apart |
| Quest, boss, championship, challenge, Underground, merchants' duels | our own result routine | counts |
| Ordinary duels, tournaments, limitation tests, raids | four result routines of the game, all hooked for the DP | counts |
| Matches (best of three) | the game reports the match; single duels inside: | open, to be measured in phase 2 |

## What is there already and overlaps

| Specification | In the build | Proposal |
|---|---|---|
| Level 1-100 | 8 ranks from Rookie Duelist to King of Games, by Battle City points | open decision |
| Titles | the rank is the title; championship titles are counted | titles become a list of their own, one equipped |
| Deck restrictions: no Spells, no Traps, low Levels, no Fusion Deck, one Type, one Attribute | 14 challenges with fixed opponents and these rules, 250 DP the first time | keep them, use the same checks for the new ones |
| Themed sets: Forbidden One, Gate Guardian, all Dragons, Zombies, Dinosaurs, Insects, Machines, FIRE ... | 16 collections, 375 DP each once complete | keep them, no second payment for the same set |
| Packs | 11 themed packs of five cards, delivered safely, one at a time | the same way; several owed at once need a queue |
| Duelist Points | one balance, all payments through one routine | the same |

## Room

| | |
|---|---|
| Save | 32 KB. The game ends at 0x21E0, our data at 0x2400; behind that 23 KB were empty in the save looked at. Plan: a block of its own, two copies with counter and checksum, 512 bytes each. The present block stays as it is, so older saves go on and builds without the new system ignore it. |
| Code | 71 of 128 KB used, ROM behind it empty |
| RAM | about 200 bytes free next to our duel data (0x0202DF00), enough for the counters of one duel |
| Screens | the pages of the Battle City screen are reusable: list, detail, bars. Four to six new pages |

## Cards, by the build's own data

1146 numbers. This is what exists, tokens and prizes included; what a player can really obtain is still to be counted, so thresholds near the end are uncertain. The trunk holds each card's copies,
so different cards can be counted exactly.

| Attribute | LIGHT | DARK | WATER | FIRE | EARTH | WIND | DIVINE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Monsters | 88 | 232 | 122 | 47 | 279 | 80 | 2 (3 with Ra) |

So: 50 is out of reach for FIRE, 100 for LIGHT, FIRE and WIND.

| Type | | Type | | Type | | Type | |
|---|---:|---|---:|---|---:|---|---:|
| Warrior | 102 | Machine | 60 | Winged Beast | 33 | Pyro | 20 |
| Fiend | 99 | Beast | 53 | Plant | 25 | Thunder | 17 |
| Spellcaster | 78 | Insect | 47 | Beast-Warrior | 22 | Dinosaur | 16 |
| Aqua | 74 | Fairy | 45 | Fish | 21 | Reptile | 14 |
| Dragon | 44 | Zombie | 35 | Rock | 35 | Sea Serpent | 8 |

So 75 is only possible for three Types, 50 for six, 25 for thirteen (Plant exactly), and Sea Serpent does not reach 10. Fixed steps do not fit; proposal: a quarter, half, three quarters and all of what can be obtained.

## Proposals to decide

**Pace.** Assumption, not measured: 4 Spells, 2 Traps, 5 Summons and 6 attacks a duel. The Spell ladder pays 8,225 DP in all and would be done after about 125 duels, some 66 DP a duel. An average
player earns about 818 DP a week today. Five ladders of that size would more than double it, so the others should pay half of the Spell ladder.

**Level curve.** From level n to n + 1: 20 + 2n XP. All in all 11,880 XP. With about 25 XP a duel, wins and events included:

| Level | 10 | 25 | 50 | 75 | 100 |
|---|---:|---:|---:|---:|---:|
| XP | 270 | 1,080 | 3,430 | 7,030 | 11,880 |
| Duels, about | 11 | 43 | 137 | 281 | 475 |

**Duel bonus.** 20 DP for each duel that was played to its end.

## Challenges: what can be recognised

| Class | Challenges |
|---|---|
| with additional code | Last Stand, Untouchable, Comeback King, Heavy Hitter, Tribute Master, Special Delivery, Spellbound, Trap Specialist, Empty Hand, The Impossible Comeback, No Magic Needed, No Traps Needed, The Long Game, all deck restrictions |
| with limitations | Monster Breaker (see "destroyed"); One-Monster Victory (battle damage only); Common cards only (by the game's rarity) |
| to be made precise | Fusion Frenzy (Fusion count open), The Last Card, Perfect Summoner. Untouchable and Perfect Control mean almost the same: one of them should go |

"Life Points below 1,000" can be checked after every change, "1,000 or less at the end" at the result; the text on the screen has to say which.

## Order of work

1. Save block and counters, no reward yet; compare the counters with played duels, matches included.
2. Lifetime milestones, their payment and the Duelist Records page.
3. XP, level, titles, profile.
4. Visible challenges, then the hidden ones.
5. Collections and packs.

Each step with its own tests and the full run. Risks: a counter that sees one event twice (chains, replayed effects), payments at the moment of switching off, and too many DP.

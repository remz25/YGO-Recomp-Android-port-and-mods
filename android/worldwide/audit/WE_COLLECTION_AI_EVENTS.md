# Collection, computer opponents, events: audit and result

By the *Collection, AI and Events Expansion* specification, section 7. Everything here was found in this ROM (*Worldwide Edition*, USA, AYWE, SHA-1 53d4ae06d1b605f8925c53d6c585478d73ff55c0) by disassembly
[ROM] or in the running game [SEEN]; nothing is taken over from the 2004 game. The audit came before the code of build 0.12. The words: **existing**: the game or our build could do it already; **modified**: it needed new code; **not feasible**.

Decided by the player: the catalogue shows all cards and all sources; both kinds of AI work, themed duelists first; one weekly event and special ones; more ways to earn DP: weekly tasks, challenges, feats, boss trials.

## Outcome

| Feature | Outcome | Where | State |
|---|---|---|---|
| Every card, owned or not, with picture, numbers and full text | modified | `hack/catalogue.c`; names, stat words and texts from the game's own tables | implemented, tested |
| My collection, missing, newest (the last 40), favourites, themes, Fusion and Convergence | modified | `hack/catalogue.c`, block `Owned` at 0x5200 of the save chip | implemented, tested |
| Attribute and Type collections | existing (Battle City's collections) and as filters | `city.toml`, `hack/catalogue.c` | implemented, tested |
| Filters: owned, kind, Attribute, Type, Level, ATK, part of a name; sorted by name, number, ATK, DEF, Level | modified | `hack/catalogue.c` | implemented, tested |
| Sources of a card, with open / locked / claimed / repeatable | modified: worked out from the tables that *give* the cards, not written down a second time | `where()` in `hack/catalogue.c`, `make_wwe.py` | implemented, tested |
| History of where and when each card came | **partly**: the week and day of the last 40 first copies. A place would need a hook at every one of the game's own ways to give a card | block `Owned` | deferred |
| Rewards for collections | existing | `hack/progress.c`, build 0.9 | unchanged |
| AI: the winning blow, Monarchs for their effect, Power Bond | modified | `hack/ai.c` | implemented, tested |
| AI: aggressive, defensive, control, tribute, fusion, balanced | modified, few rules each | `styles.toml`, `hack/ai.c` | implemented, tested |
| AI: "combo" as a style of its own | **not feasible** in general: the game looks one Summon or Spell ahead. Power Bond, Convergence Summons and Monarchs are planned one by one instead | | deferred |
| Difficulty chosen by the player | not done: by the progress in the campaign instead, as the specification allows: lists 1 to 6 play as in the original ("standard"), later ones with plans | `styles.toml` | implemented |
| One event a week, eight special ones | modified | `events.toml`, `hack/events.c` | implemented, tested |
| Themed week, small cup, Rare Card Hunt, shadow event | modified; one a week in turn, 10 in all | the same | implemented, tested |
| Ancient relic events | "The Tomb Guardians" (three duels). No God Card or Convergence Monster is the prize of any event: `make_wwe.py` refuses it | the same | implemented, tested |
| Weekly tasks, boss trials, 12 further challenges, 8 further feats | modified | `events.toml`, `city.toml`, `progress.toml` | implemented, tested |

## Verified behaviour of the game

**Cards.** 1086 cards of its own, 73 added ones behind them. The copies in the trunk and in the deck share one word per card (0x02008 of the save, 10 bits and 4 bits). The game's own card list shows only what is owned and
cannot search; it stays as it is. Convergence Monsters, Gods and themed cards have records of their own in every table, so the catalogue needs no special cases for them.

**Calendar.** The day counter is the only clock; the week follows from it. The event of a week follows from the number of the week alone, so it cannot be rolled again by loading. Saved is only what happened in it. The game's own
tournaments are looked up elsewhere (WE_CALENDAR_AND_EVENT_FLOW.md) and are not touched.

**Computer opponents** [ROM; the scenarios SEEN]

| Address | What it does |
|---|---|
| 0x6D710 | Main Phase 1, a machine of steps; its step at 0x02015BFA, a chosen Spell at 0x02015BF6 (200) and 0x02015BFB. Step 0 forgets what was chosen before |
| 0x66A24, 0x66CE0, 0x66A50 | is an attack possible; a Summon without Tribute, then straight to the battle; the best Summon with Tributes. **Most Spells come only after the battle** |
| 0x66790, 0x66868, 0x667F8, 0x668F4, 0x667C4 | it plays a battle in its head: copy the duel (0x1B0C bytes), Summon, make ready, fight, put everything back |
| 0x6661C, 0x6640C, 0x66308 | the next attacker, whom it attacks, what comes of it |
| 0x6BA54, 0x6BC28, 0x6BDE8, 0x6B6DC | effects on the field, Spells on the field and in the hand, may this one be used |
| 0x6C5E0, 0x6DC3C | what is Set; Main Phase 2, attack or defence |
| 0x67350 | its answers to the player's cards |

* Decks are lists by number (0x0806909C); how a list is played is one word at 0x02015BEC. Its upper half is free: our style lies there. Nothing of it is saved.
* **An error in the original**: in the thought battle (0x6696E) one bit of the result is taken for a zone, so after every blow the monster in the *second* zone disappears, whoever fell. For opponents with a plan it is counted
  right; "standard" ones keep the original sum.
* **The original peeks**: against a face-down monster it reckons with that monster's real DEF, scaled by the turn (0x66308). We neither added that nor use it: our own plans look only at what lies face-up and at the *number* of the player's hidden cards.
* At most six plans a turn, so no endless loop can arise. How long a thought takes was not measured by itself; none of the test duels stood still.

## What the computer does better now

| | Before | Now |
|---|---|---|
| Raigeki, Change of Heart, Monster Reborn | after the battle, or never | before it, when that wins the duel in this turn; `control` also when it is worth 1500 damage |
| Monarchs | Tribute Summoned only when 2400 ATK are enough | also for their effect: the strongest monster removed, Set cards destroyed |
| Power Bond | Polymerization first, or Cyber Dragons given as Tributes | before every other Spell when the damage at the end can be paid; Cyber Dragons are kept for it |
| Defensive | attacks and then stands before a stronger monster | does not |

Nobody gets Life Points, cards or knowledge for it. Life Points above 8000 in events and trials are written on the page before the duel.

## Save

| Place in the chip | What | Added |
|---|---|---|
| 0x2200 + 0x100 x copy | our block of 144 bytes; behind it `More`, 112 bytes: events, trials, challenges beyond 16 | 0.12 |
| 0x2400 + 0x200 x copy | lifetime counters, now also the weekly tasks | bytes that were 0 |
| 0x2800 to 0x5200 | Deck Recipes | 0.11 |
| 0x5200 to 0x5600 | seen, favourite, newest cards | 0.12 |
| 0x5600 to 0x7FFF | free: 10.5 KB | |

Two copies of everything, each with counter and sum; the older one is overwritten. A save of an earlier build has zeros there: events and tasks begin, nothing else changes; what is owned already does not count as new. The game's
own 0x0000 to 0x21DF bytes are written only by its own routines. A 0.12 save should not go back to an older build.

**Risks, and what was done:** a reward given twice or lost: result, DP, cards and the end of the day are one store, tried with the power off at nine moments; loading again: a finished event is saved with its result; running short of
room: 7 KB are left of the 128 KB for our code (the ROM behind it is empty, so there could be more).

## Shared by the three

`b_->victories` opens events; one `earn`/`draw_pack` gives all prizes; the lifetime counters serve levels, feats *and* weekly tasks, so no count can disagree with another; the catalogue reads the event table for its sources and the
event's state for "claimed". Order of work: catalogue, events, tasks and trials, computer opponents, everything together.

## Unknown

Real hardware; trade between two consoles; other emulators than mGBA; whether a person finds the difficulty right.

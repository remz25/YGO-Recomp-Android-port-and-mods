# Duel engine notes (European ROM, BYWP)

What we know about how the game runs a duel, for writing new card effects.
Addresses are for the European ROM only. Menus, Fusion Deck, Tributes and Special
Summons are in [convergence.md](convergence.md).

**Proof levels.** *Seen running*: confirmed in a traced duel. *Read*: read from
the machine code, not yet confirmed by a test. *Open*: not known.

## Effect table: 0x08C4313C (read; column 1 seen running)

742 records of 24 bytes, sorted by Konami ID and found by the binary search at
`0x0805EF1C`. Each is a u32 ID and five routine pointers (0 = not used):

| Column | Offset | Role |
|---|---|---|
| 1 | +4 | resolve: r0 = own chain entry, r1 = entry below it or 0 |
| 2 | +8 | is this a legal target? r0 = entry, r1 = player and zone |
| 3 | +12 | may it be activated now? r0 = entry, r1 = entry it responds to or 0 |
| 4 | +16 | pay the cost |
| 5 | +20 | choose targets |

298 records use the do-nothing routine `0x0805EF14`. Their cards (Gravity Bind,
Solemn Wishes, Fire Princess, Banner of Courage...) work through ID checks in
the rest of the code. A card without a record works too (Yata-Garasu has none). **There is no registration of continuous effects**: the
rule being changed asks "is card X face-up?" each time.

## Chain: 0x0201A660 (seen running)

| Offset | Meaning |
|---|---|
| +0x000 | waiting triggers, 20 bytes each; count u16 at +0x3C4 |
| +0x280 | the chain, 20 bytes each; count u16 at +0x3C0; the last resolves first |
| +0x3D0, +0x3D2 | state of the cost/target step and of the resolving step (bit 0 = active) |
| +0x3D8 | the resolve routine being run |
| +0x496, +0x498, +0x49D | the latest event: number, data, player and flags |
| +0x4B4 | made-up chain entry carrying the event to the condition routines |

Entry: +0 u16 card number; +2 bit 0 player, bits 4-9 zone; +3 bits 2-7 event or
timing number; +4 bit 2 **negated**; +6 and +8 parameters.

* `0x0803203C` queue a trigger. r0 = card | zone<<16 | place<<21 | event<<25 | player<<31, r1 = parameters.
* `0x08031EF0` the same; r0 = 1 puts it straight on the chain instead.
* `0x08033944` runs the chain. Waiting triggers move onto a new chain when the current one is done.
* A negated entry is skipped: the resolver tests +4 bit 2 at `0x08033580`.
* Negating = command 0x88 (the entry below), then 0x89 (destroy that card). Magic Jammer's routine is `0x08046E4C`.
* `0x0803E000` spell speed: 0 none, 1, 2, 3 (counter trap). One ID check gives an effect monster speed 1 or more.

## Events: 0x0805A2E0 (r0 player asked first, r1 event, r2 data)

There is **one slot**. A later event overwrites an earlier one, and nothing is
asked until the chain is over: Dark Hole destroying six monsters raised six
events and opened one response window (seen running). A mandatory trigger must
therefore be queued where the thing happens, not hung on the event.

The window (`0x08059C64`, scan `0x08058D1C`) only looks at Spell and Trap Cards
in zones 5-9 and quick-play Spells in the hand. Monsters are never offered.
Maryokutai (0x148C) is the one monster with a chain check of its own, at `0x0803E5C4`.

| Event | When | Proof |
|---|---|---|
| 0x01 | draw phase | seen running |
| 0x11, 0x12 | battle damage | seen running |
| 0x13 | effect damage | read |
| 0x14, 0x15 | attack declared, damage step | seen running; exact meaning read |
| 0x17 | battle finished; data = defender<<16 or attacker place, 0xFFFF = survived | seen running |
| 0x18, 0x19 | Spell, Trap destroyed on the field | read |
| 0x1D | card equipped | seen running once |
| 0x1E | effect drew cards | read |
| 0x22 | monster went to the Graveyard, not by battle | seen running |
| 0x1C, 0x1F, 0x21 | | open |

## Leaving the field

| Routine | When | Proof |
|---|---|---|
| `0x0802A9A0` -> `0x0802A584` | sent by an effect; r0 player, r1 zone, r2 = 1 destroyed | seen running (r2 = 0: open) |
| `0x0802BBB4` | by battle; r1 player, r2 zone, r3 copy of the zone | seen running (r0: open) |
| `0x0802B628` | tribute | read |
| `0x0802B8D4` | another way, name unknown | open |

All of them call `0x0805ECE8` (r0 owner, r1 count), where Fatal Abacus works:
"a monster went from the field to the Graveyard". `0x0802A584` only calls it for
a monster with r2 = 1. Banisher of the Light leaves
earlier, so its removals are correctly not counted. Zone +1 bit 7 is the
**owner**; the controller is the side the zone is on.

At battle time the attacker's zone copy is at `0x0201AC20` and the defender's
at `0x0201ACB8` (each seen running once). While an effect resolves, its entry is
the last one on the chain, so its player and card can be read.

## May it be activated: 0x0803E06C

r0 = entry, r1 = entry it answers or 0, r2 = flag; returns 0 for no. Jinzo is
checked here. Every use found, by the player and by the computer, comes through
it, also for a set card and in response windows (seen running with Arcane
Suppression).

The zone in r0 is only filled in for cards on the field; for a hand card it is
left-over data. Two callers ask about face-up cards: return addresses
`0x0803E310` (field menu) and `0x08074C94` (computer).
Setting a card does not come through here.

## Other routines

| Address | |
|---|---|
| `0x08018298` | how many of card ID r1 are face-up and not disabled on side r0 |
| `0x08018424` | the same, monsters only; does not check "disabled" |
| `0x0802D158` | gain LP: r0 player, r1 amount |
| `0x0802CF68` | effect damage: r0 player, r1 amount |
| `0x0802D000` | battle damage |
| `0x0802D22C` | draw: r0 player, r1 count |
| `0x080311A4` | queue a duel command (r0 number, +0x8000 for player 1), list at 0x0201AD80 |
| `0x0801A8E0` | ATK and DEF, worked out from scratch each time it is asked |

Zone (0x0201BFD0 + player * 0x13C4 + zone * 0x98): +0 card number, +0xA bit 0
defense, bit 1 face-up, +0x95 bit 2 may be activated, bit 3 disabled.
0x0201E780 (u16) counts turns: it rose at both turn changes in one test; 0x0201E782 bit 1 is the turn player.

## Battle

`0x0201AC00` holds the current battle: +1 bits 2-4 attacker's zone, bits 5-7
defender's zone; then per player (+12 each) +8 bit 3 destroyed, bits 7-11 monster
type, +0xA card number. `0x0201AC20 + player * 0x98` is a copy of each fighter's
zone, still valid after the monster has left the field.

`0x08065D0C` runs a battle. At its end it calls `0x0802BBB4` once per destroyed
monster (r0 the other player, r1 its player, r2 zone, r3 the zone copy, stack:
effect cancelled by Dark Ruler Ha Des). That routine leaves early when the
monster does not go to the Graveyard (Banisher of the Light, Cockroach Knight).
Otherwise it queues that monster's own trigger. From `0x0802BFF0` on, r5 is the
player who lost it.

A trigger is queued with `0x0803203C`: r0 = card | zone << 16 | place << 21 |
event << 25 | player << 31, r1 = extra data. Place 2 is the field, 3 the
Graveyard. Event 0x17 is "battle finished". Triggers are resolved after the
battle, through the card's record in the effect table.

## From the field to the Graveyard

`0x0805EEB8` (Coffin Seller; r0 player, r1 card number) is called for every card
that goes to the Graveyard. Four return addresses mean "from the field"; the zone
is still filled in at that moment, except after battle:

| Return address | Route | Zone | Contents |
|---|---|---|---|
| `0x0802A7D6` | destroyed or sent by an effect (`0x0802A584`) | r8 | address in sl |
| `0x0802B732` | Tribute (`0x0802B628`) | r7 | address in r9 |
| `0x0802B9C8` | `0x0802B8D4`, not seen running | r8 | address in r9 |
| `0x0802C00A` | battle (`0x0802BBB4`) | r8 | card number in r6 |

Waiting triggers: list at `0x0201A660`, 20 bytes each, count (u16) at
`0x0201AA24`; +0 card, +2 bit 0 player, bits 1-3 place, bits 4-8 zone. They wait
until the current chain has ended.

## Whose effect destroyed it

`0x0802A9A0` (r0 player, r1 zone, r2 1 = destroyed) orders a destruction; the
card itself goes in the call at `0x0802A9E2`, cards that depend on it in later
calls. The chain count at `0x0201AA20` is 0 when no effect is being carried out;
otherwise the last entry at `0x0201A8E0` is the effect that runs. Destroying
calls outside a chain: `0x080674B0` Sword of Dragon's Soul, `0x080684A8` Ekibyo
Drakmord, `0x0806F916` `0x0806FEBA` `0x0807071A` `0x08070A20` King Tiger Wanghu,
`0x0807020C` Goblin Fan, `0x0806826E` Infinite Dismissal, `0x0802C48C`
`0x0802C6FA` `0x0806FAF4` `0x080704B8` Dark Dust Spirit, `0x0806A4FC` Blind
Destruction, `0x0806A5AA` Needle Wall, `0x08068C96` Bottomless Shifting Sand.

A monster's zone lists its equips: count at +0x8E, entries (player | zone << 8)
from +0x0E, their kinds from +0x4E (1 = equipped, seen).

## Free duel memory

Zone byte +0x97, bits 2-7: no code uses them, and they stayed 0 in 430 samples of
play. `0x080177F4` clears the zone when a card is placed, `0x08018088` when it
leaves. Abyssal Collector and Guardian of the Last Light use them; bit 7 marks a
Convergence Monster whose Arrival Effect is still to come.

## Effect table

`0x08C4313C`, 742 records of 24 bytes sorted by Konami ID: ID, resolve, target
check, condition, cost, select. Resolve gets r0 = chain entry (+0 card, +2 bit 0
player, +4 bit 2 negated) and returns 0 when finished. A card without a record
does nothing when its trigger resolves. The length is fixed in many places, but
149 records belong to cards that are not in this game; `make_patch.py` uses some
that no code mentions.

## Steps and the main loop

A resolve routine is called every frame; the number it returns is its next step (u8 at
`0x0201AA44`: 0x80 at the first call, usually down to 0x7C, 0 = done). The main loop calls
the summon (`0x08070D18`), the chain (`0x08033944`), then the answers (`0x0805A394`). It
reaches `0x080342E0` only when all three have nothing left to do (seen running).

`0x0801C72C` is inside the ATK routine, after Milus Radiant and similar cards were added.
No card in this game switches off a monster's continuous effect.

## Saving

A save state made with Sangan's trigger waiting behind Dark Hole, loaded in a
fresh start of the program, ended the same way. Everything above lives in game
memory. **Anything a new effect must remember has to live there too**, never in
our own variables. For a place, see "Free duel memory".

## Tools

`duel_trace.h` is the tracer used for these notes. It is not part of the app. In
a separate desktop copy, call `trace::on(pc)` from `interpret_guest_code` and set
`DUEL_TRACE` to a log file name. `PROBE_BLOCK` is the Spell probe described above.

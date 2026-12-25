# Calendar and events

## Days [ROM, SEEN]

The save holds one day counter (`+0x2150`, u16, from 0). Weekday = day mod 7 (0 = Sunday), week = day / 7 + 1.
`0x08087F88(day)` returns today's events as bits; nothing is stored about future events. **A duel ends the day**, won or lost. Five routines
advance the day: ordinary duel `0xC3B0`, tournament `0xCA68`, limitation test `0xA030`, a map event `0xBCCC`, special encounter `0xDE88`.

| Event | When | Condition |
|---|---|---|
| Saturday tournament | every Saturday; place changes weekly (`(week-1) mod 14`) | none |
| Challenge Cup | weeks 13, 26, 39, 52: Monday news, Thursday reminder, **Friday, Saturday, following Sunday** | 100 points; each round needs the one before |
| K.C. Cup | weeks 24, 48: the same days | none in the calendar |
| Target Week | news on Monday of every 5th week, result the Monday after | more than 4 duelists known |
| Ghouls | news on Sunday of week 8, then every 3 weeks; end a week later | |
| Ghouls' raid | every 25 days from day 50 | while the Ghouls are not active |
| Tuesday event | every Tuesday, once | INFERRED: the magazine "Duelist Weekly" |
| Limitation tests | ten kinds (type, ATK, DEF, cards, level, no Spells ...), tied to places | how they open: UNKNOWN |

Checked for a whole year with the ROM's own routine (`audit_rom.py`). Saturday and day 49 also seen in the running game.
**Missed cup rounds are lost without a warning on that day.** Announcements are the only notice.

## From the map to a duel [ROM]

The game runs lists of step routines (a table of addresses, a step counter at `0x030048B9`): map, talk, duel, result, pack. The day's list
is at `0x230430`, one list per kind of event behind `0x230318`. A new event can be a new list of steps, mostly made of existing ones.

| State | Meaning |
|---|---|
| `0x030048BC` | bits 2-4 kind of duel (0 map, 1 Saturday, 2 Challenge Cup, 3 K.C. Cup, 4 encounter), 5-6 duels won, 7-8 lost, 12-16 duelist |
| `0x030048B0` | bits 1-5 deck, bits 6-7 result (1 won, 2 lost, 3 draw) |
| `0x030048B1` | bits 0-1 number of the duel in this match, 2-3 length of the match: **1 or 3** |

## Tournaments as they are

* No bracket, no groups, no table: each round is one match against one opponent, **best of three**. More wins than losses after the third duel decides; two wins end it earlier.
* The Saturday tournament is a single match. The cups are three matches on three days.
* Prizes: a special pack (`0x6B` Saturday, `0x6C` K.C. Cup, `0x6D` Challenge Cup), points, a mark for the place.

## Result of an ordinary duel [ROM, SEEN]

`0xC3B0`: opponent's record (wins, losses, draws for each duelist), points (+5 won, -3 lost, +2 draw), winning streak, then the pack, next day, save.
It handles ordinary map duels only, so **this is the one place where "4 ordinary campaign wins" can be counted**. Ghouls' duels pass through it too, but carry
a mark (`0x030048C9` bit 0); they would not count.

## Proposed: one shared event state

One list of events, each with: kind, week, deadline, status (hidden, announced, open, in progress, won, missed, reward due). Saved together (see `WE_SAVE_DATA_MAP.md`).

* **Weekly overview** screen from the map: this week's old and new events, days left, pending boss. Choose what to do first.
* **Warning** when a duel would end the last day of an open event.
* The old calendar routine stays untouched; the overview asks it for each day of the week. The old events keep their fixed days: "flexible" means that new events wait, and old ones are warned about.

### Grand Championship

* Every 4th week, moved one week later when a cup is held: weeks 4, 8, 12, 16, 20, 25, 28, 32, 36, 40, 44, 49, 53 ...
* Open from Sunday to Saturday of that week (from Monday in weeks 25, 49 and 53, when a cup ends on the Sunday). Eight players, two groups of four, three group matches, then semi-final and final: 5 to 7 duels for the winner.
* The player may play one match after another or pause between them; saved after every match. **Proposal:** the whole tournament costs one day, when it ends.
* Other players' matches are decided by strength and chance, once, and saved, so that switching off cannot change them.
* Decided by you: one duel a match, final best of three. A draw in the knockout rounds is replayed. A duel interrupted by switching off is played again (surrendering is a loss).
* Equal wins in a group: match against each other, then a decider drawn at the start and shown. In the group phase a draw gives half a win (**proposal**).
* Winner's prize: any one pack already open. Never a boss pack.

### Shadow Encounters

* Every 4th ordinary win makes one boss wait. He stays until beaten. While he waits, wins do not count further.
* Order: win, pack marked "due" and saved, pack shown, mark removed and counter set to 0, saved. Lost or drawn: he keeps waiting.

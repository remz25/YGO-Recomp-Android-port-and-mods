# Effects, Field Spells, summons, computer opponents

## Engine [ROM]

| | Address |
|---|---|
| Player data | `0x02018FE4 + player x 0xD64`: LP, cards in hand (+2), deck (+3), Fusion Deck (+5) |
| Field | `0x0201900C + player x 0xD64 + zone x 0x94`; zones 0-4 monsters, 5-9 Spells and Traps, **10 Field Spell** |
| Hand, deck, Fusion Deck | `0x02019668`, `0x020197A8`, `0x02019A28` (+ player x `0xD64`), u32 a card |
| Order a duel command | `0x080264D0`, list at `0x020182C8` |
| Effect table | `0x08232BF4`: ID, carry out, right target, may activate, cost, choose targets |
| Trigger, event, chain | `0x080272BC`, `0x0804F328`, `0x08028CF4` |
| May be activated | `0x0803539C` |
| ATK and DEF | `0x080140F8` |

Of 361 effect cards that both games have, 353 use the matching routines in the same columns. A new effect card needs a record; the table has to move to grow.

## A Field Spell from the start [SEEN]

Yami was put face-down into the opponent's zone 10 right after "Start Duel"; the game's own commands `0x7F` (turn over) and `0x11` (background) followed.
Result: face-up on the right side, Yami's background, ATK changed for Fiends, Spellcasters and Fairies. It lies in the ordinary zone, so removal by
the usual cards is expected, but **NOT TESTED**. 14 Field Spells exist: Umi, Umiiruka, Forest, Gaia Power, Wasteland, Mountain, Rising Air Current, Sogen, Yami,
Mystic Plasma Zone, Molten Destruction, Luminous Spark, Chorus of Sanctuary, Fusion Gate. A unique look for each boss needs new backgrounds: pictures, not game rules.

## Convergence Summon

Rule: Tribute two face-up monsters you control with the same Attribute (or Type); Levels do not matter; once per turn, shared; check everything before the Tribute.

| Needed | Counterpart here | Likeness |
|---|---|---|
| Actions of the Fusion Deck, menu | `0x08056D9C`, `0x080253B0` | 0.84, 0.94 |
| List of cards to choose | `0x0803334C` | 0.51 |
| Field cursor | `0x0806164C` | 1.00 |
| Tribute | `0x080216AC` | 0.78 |
| Special Summon, its record | `0x08064864` | 0.90 |
| Monster has arrived | `0x08063EF8` | 0.59 |
| May the player Special Summon? | `0x08053C70` | 1.00 |
| Main loop with nothing left to do | `0x080293A0` | 0.90 |
| Messages, YES/NO | `0x08072FF4`, `0x0807305C` | found through their calls |

The likeness (0 to 1) compares the instructions with the 2004 routine, which Convergence uses there. Below 0.8 the routine has to be read before it is used [INFERRED until then].
The Convergence Monsters go into the Fusion Deck, as Fusion Monsters without a Fusion recipe. **Fusion Deck room in the saved deck and Metamorphosis-like cards that could cheat them out: to be checked in Phase 5.**

## Computer opponents [ROM, SEEN]

* **Their decks are program code**, not tables (`0x0806909C`). A list shorter than 40 is filled at the start, partly with **cards chosen against the player's deck** (`0x0806B260`), e.g. more Spell removal against many Spells.
* 26 decks for 23 duelists; the number has 5 bits, so 27-31 are free: **five, not nine**. Boss decks therefore need their own mark and a small loader that reads tables. It also switches the filling off.
* The computer decides card by card in program code (`0x0806BDE8`, `0x0806D498`). It Fusion Summons (seen). A card without such code is only used in the general way.
* Boss decks should use cards the computer already handles; `WE_OPPONENT_DECKS.md` shows which.
* Convergence Summon by the computer needs a new decision step. Until it is proven, no boss deck should depend on it.

## The proposed bosses

Rare Hunter, Weevil Underwood, Mako Tsunami, Seto Kaiba, Maximillion Pegasus, Marik, Bakura, Bandit Keith and Rex Raptor are all in the game, with pictures and
talks in six languages. Whether separate pictures for *Yami* Marik and *Yami* Bakura exist: some of their talks suggest it, **UNKNOWN**. The music is chosen by deck number (`0x231138`).

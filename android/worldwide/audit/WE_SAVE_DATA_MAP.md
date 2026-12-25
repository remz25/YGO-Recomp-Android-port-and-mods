# Save data

One block of `0x21E0` bytes (8672), in memory at `0x02011C20`, written whole to the start of the 32 KB save chip. One copy, no backup.
Save `0x08088EB8` (writes, compares, up to 32 tries), load `0x080897F0`, checksum `0x0808AAAC` / `0x0808AA4C`, new game `0x0808AB24` [ROM].
A block made by hand was accepted by the game [SEEN].

| Offset | Content | |
|---|---|---|
| `+4` | language | ROM |
| `+8` | card trunk: u32 for each card number, 2048 places. Bits 0-9 in the trunk, 10-11 deck, 12-13 side deck, 14-15 fusion deck; flags above | ROM; which of the two is the side deck: INFERRED |
| `+0x2008` | main deck, card numbers; then two more lists at `+0x2080` and `+0x209E` | ROM |
| `+0x20C6` | four counts: trunk, main deck, other lists | ROM, SEEN |
| `+0x20D0` + 4 x duelist | wins (11 bits), losses (11), draws (10) | ROM, SEEN |
| `+0x2150` | day | ROM, SEEN |
| `+0x2154` | last pack, counter for better odds | ROM, SEEN |
| `+0x2158` | last opponent | ROM, SEEN |
| `+0x215A` | bits 0-3: counter of special encounters | INFERRED |
| `+0x215C` | duelist points | ROM, SEEN |
| `+0x215E` | round of the K.C. Cup, round of the Challenge Cup, Ghouls | ROM |
| `+0x215F` | bits 1-4 Saturday tournaments won, bit 5 Challenge Cup won, bit 6 K.C. Cup won, bit 7 on: winning streak | ROM |
| `+0x2162` | limitation tests passed | ROM |
| `+0x2164` | Target Week: two duelists and "beaten" | ROM |
| `+0x216C` + 4 x duelist | place on the map, known or not | ROM, SEEN |
| `+0x21CC`, `+0x21CE`, `+0x21D0` | places won at (two lists), packs opened | ROM |
| `+0x21D4` | mark `0xFBC1`; `+0x21DE` checksum: minus the sum of all u16 before `+0x21DC` | ROM, SEEN |

## Free space

`0x21E0` to `0x7FFF` of the save chip: **24,096 bytes**. No routine was found that uses it, and it stayed untouched by a won duel and its saves [ROM, SEEN].

## Proposal for new data

* Own block from `0x2200`, about 256 bytes, in **two copies**, each with mark, version, running number and checksum. The newer valid one counts.
* The old block is not changed, so the added cards simply use their unused trunk places.
* Content: ordinary wins 0-3, waiting boss, bosses beaten, first prize given, **reward due**, event list, Grand Championship (week, players, groups, results, current match).
* A new game clears it. A damaged or missing block starts with empty values, never with an error. You start fresh, so no old save has to be converted; an old one would still load.

## What the original does when switched off [SEEN]

After a won duel the win, points and day are saved first and the pack comes later. Switched off in between: the win stays, **the pack is gone**. Never two packs.
For boss packs this is not good enough: hence the saved mark "reward due", with the cards drawn and saved once. The proposed prototype has to prove it.

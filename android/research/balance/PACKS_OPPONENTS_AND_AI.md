# Packs, opponents and the computer's decks

How the game hands out cards. Read from the ROM's code; the unlock rules were also run in an emulator. Packs are numbered in the game's internal order. Their names are pictures, not text, so none are given here.

## Packs

| Pack | Opens with | Rare tier | Common tier | Level 1-2 | Level 3 | Level 4 | Level 5-6 |
|---|---|---|---|---|---|---|---|
| 1 | from the start | 22 | 40 | 6 | 21 | 8 | 1 |
| 2 | from the start | 26 | 40 | 9 | 13 | 14 | 9 |
| 3 | from the start | 21 | 40 | 13 | 6 | 18 | 14 |
| 4 | from the start | 24 | 57 | 10 | 13 | 18 | 14 |
| 5 | from the start | 32 | 0 | 1 | 0 | 0 | 4 |
| 6 | 10 wins and at least 50% against Rex | 16 | 39 | 4 | 5 | 11 | 7 |
| 7 | 10 wins and at least 50% against Roba | 17 | 38 | 5 | 5 | 14 | 8 |
| 8 | 10 wins and at least 50% against Weevil | 17 | 40 | 4 | 1 | 7 | 5 |
| 9 | 10 wins and at least 50% against Bonz | 10 | 42 | 6 | 8 | 8 | 5 |
| 10 | 10 wins and at least 50% against Mako | 15 | 50 | 0 | 4 | 21 | 6 |
| 11 | 10 wins and at least 50% against Mai | 13 | 83 | 4 | 17 | 26 | 15 |
| 12 | 10 wins and at least 50% against Keith | 10 | 134 | 21 | 21 | 32 | 47 |
| 13 | 10 wins and at least 50% against Joey | 12 | 133 | 35 | 50 | 31 | 10 |
| 14 | 10 wins and at least 50% against Pegasus | 9 | 90 | 17 | 19 | 28 | 21 |
| 15 | 10 wins and at least 50% against Arkana | 32 | 104 | 10 | 8 | 25 | 7 |
| 16 | 10 wins and at least 50% against Rare Hunter | 40 | 101 | 20 | 19 | 34 | 13 |
| 17 | 10 wins and at least 50% against Umbra & Lumis | 34 | 96 | 6 | 13 | 34 | 9 |
| 18 | 10 wins and at least 50% against Strings | 27 | 101 | 16 | 20 | 30 | 16 |
| 19 | 10 wins and at least 50% against Odion | 19 | 61 | 5 | 10 | 17 | 7 |

Monster columns count cards of the original game. Packs 20-24 open with 20 wins and at least 80% against Simon, Yami Bakura, Yami Marik, Duel Computer, Yami Yugi, in that order. They have no list: 20 every Spell Card; 21 every Trap Card; 22 a special class chosen by the routine 0x080175CC (not decoded); 23 every monster; 24 every card.

**What is in a pack:** 5 cards. The first comes from the rare tier in 40% of packs, otherwise from the common tier. The other four are common. Opening the same pack twice in a row halves the chance to 20%; after more than five misses it is doubled once. All cards in a tier are equally likely.

**A card can be in several packs:** 533 of 1138 are.

**Moving cards:** swapping two cards between packs is safe, because a pack is a plain list of card IDs. Making a list longer is possible but needs a new place for it. Packs 20-24 cannot leave single cards out without new code. This has been read, not yet tried.

## Opponents

| Stage | Opponents | Opens with |
|---|---|---|
| 1 | Tea, Tristan, Bakura, Trusdale, Yugi | start |
| 2 | Rex, Roba, Weevil, Bonz, Mako | each of stage 1 beaten 3 times, and half of the matching pack (1-5) collected |
| 3 | Mai, Keith, Joey, Pegasus | each of stage 2 beaten 5 times, and owning a certain card outside the active deck: Harpie's Feather Duster, Barrel Dragon, Jinzo; for Pegasus Toon World, Toon Summoned Skull and Blue-Eyes Toon Dragon |
| 4 | Arkana, Rare Hunter, Umbra & Lumis, Strings, Odion | one win against Marik. The Ghouls gauntlet, open once each of stage 3 is beaten 7 times, is the first way to meet Marik |
| Special | Ishizu, Marik, Kaiba, Shadi | their own conditions |
| Last | Simon, Yami Bakura, Yami Marik, Duel Computer, Yami Yugi | each of the four special ones beaten 15 times |

## How the computer's decks are built

* Each opponent has a short list of their own cards. The rest, up to 40, comes from three shared lists of monsters: 15 of Level 7 and more, 106 of Level 5-6, 403 of Level 4 and less.
* The shared lists run from strong to weak. Early opponents take from the weak end, late ones from the strong end.
* **These lists do not look at ATK.** If weak monsters get stronger, early opponents get stronger, and the order no longer fits.

Average ATK of the monsters in the deck, today and with the draft values of the three reviews:

| Opponent | Today | Level 3 only | Level 4 only | Level 5-6 only | All |
|---|---|---|---|---|---|
| Tea | 775 | 793 | 775 | 897 | 915 |
| Tristan | 879 | 924 | 879 | 1021 | 1065 |
| Bakura | 994 | 994 | 1000 | 1110 | 1115 |
| Trusdale | 858 | 981 | 858 | 900 | 1022 |
| Yugi | 1096 | 1096 | 1096 | 1126 | 1126 |
| Rex | 1156 | 1346 | 1191 | 1263 | 1488 |
| Roba | 1075 | 1157 | 1075 | 1168 | 1250 |
| Weevil | 1026 | 1166 | 1026 | 1072 | 1212 |
| Bonz | 1328 | 1528 | 1328 | 1385 | 1585 |
| Mako | 1338 | 1400 | 1338 | 1422 | 1483 |
| Mai | 1582 | 1609 | 1663 | 1677 | 1785 |
| Keith | 1814 | 1886 | 1818 | 1902 | 1978 |
| Joey | 1787 | 1804 | 1808 | 1787 | 1825 |
| Pegasus | 1414 | 1414 | 1414 | 1414 | 1414 |
| Arkana | 1637 | 1787 | 1637 | 1743 | 1893 |
| Rare Hunter | 564 | 564 | 564 | 564 | 564 |
| Umbra & Lumis | 1598 | 1616 | 1655 | 1643 | 1719 |
| Strings | 1572 | 1614 | 1648 | 1645 | 1762 |
| Odion | 1288 | 1288 | 1288 | 1288 | 1288 |
| Ishizu | 1325 | 1325 | 1378 | 1393 | 1446 |
| Marik | 1207 | 1226 | 1207 | 1207 | 1226 |
| Kaiba | 2035 | 2035 | 2035 | 2035 | 2035 |
| Shadi | 1639 | 1639 | 1693 | 1664 | 1718 |
| Simon | 1152 | 1152 | 1152 | 1152 | 1152 |
| Yami Bakura | 1558 | 1558 | 1558 | 1558 | 1558 |
| Yami Marik | 706 | 739 | 706 | 706 | 739 |
| Duel Computer | 1904 | 1904 | 1904 | 1904 | 1904 |
| Yami Yugi | 2178 | 2178 | 2178 | 2228 | 2228 |

**What this means:** several early and middle opponents gain 150 to 330 points, while the strongest late ones (Kaiba, Duel Computer, Yami Yugi) gain 0 to 50. Your own cards all improve. The start gets harder and the end easier. If the rebalance is built, I recommend sorting the shared lists again by the new ATK and giving late opponents some of the improved monsters.

## What 0.12.0 changed

The two shared lists of Level 5-6 (106 cards) and Level 4 or lower (403 cards) hold the same cards as before, sorted again by the new ATK. Average monster ATK of each opponent's deck, built by the game's own routine:

| Opponent | Before | New ATK, old order | 0.12.0 |
|---|---|---|---|
| Tea | 775 | 928 | 913 |
| Tristan | 879 | 1082 | 1044 |
| Bakura | 994 | 1123 | 1140 |
| Trusdale | 858 | 1022 | 933 |
| Yugi | 1096 | 1178 | 1191 |
| Rex | 1156 | 1500 | 1376 |
| Roba | 1075 | 1264 | 1304 |
| Weevil | 1026 | 1208 | 1190 |
| Bonz | 1328 | 1593 | 1548 |
| Mako | 1338 | 1487 | 1607 |
| Mai | 1582 | 1826 | 1881 |
| Keith | 1814 | 2006 | 2032 |
| Joey | 1787 | 1825 | 1825 |
| Pegasus | 1414 | 1414 | 1414 |
| Arkana | 1637 | 1943 | 1927 |
| Rare Hunter | 564 | 564 | 564 |
| Umbra & Lumis | 1598 | 1723 | 1720 |
| Strings | 1572 | 1766 | 1764 |
| Odion | 1288 | 1288 | 1288 |
| Ishizu | 1325 | 1446 | 1446 |
| Marik | 1207 | 1226 | 1226 |
| Kaiba | 2035 | 2035 | 2035 |
| Shadi | 1639 | 1718 | 1718 |
| Simon | 1152 | 1152 | 1152 |
| Yami Bakura | 1558 | 1558 | 1558 |
| Yami Marik | 706 | 739 | 739 |
| Duel Computer | 1904 | 1904 | 1904 |
| Yami Yugi | 2178 | 2228 | 2228 |

Sorting softens the jump for Rex (1376 instead of 1500), Trusdale and Tristan. Mako and Mai get a little stronger. No pack was changed.

## Recommended order of changes

1. Decide on Levels 3, 4 and 5-6 together. One alone puts the Levels out of order.
2. Sort the opponents' shared lists again in the same version.
3. Then move cards between packs.
4. Test the first ten opponents before anything else is added.

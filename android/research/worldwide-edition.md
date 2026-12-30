# Worldwide Edition – Expanded Championship Edition

*Yu-Gi-Oh! Worldwide Edition - Stairway to the Destined Duel* (USA, AYWE, SHA-1 53d4ae06d1b605f8925c53d6c585478d73ff55c0), made larger by [worldwide/make_wwe.py](../worldwide/make_wwe.py). The result is a
GBA ROM for emulators, a second game beside the 2004 one. Its tournaments and days stay as they are; ATK and DEF are those of the 2004 version.

    python3 worldwide/make_wwe.py "Worldwide Edition.gba" expanded.gba

## What is in it

| | State |
|---|---|
| The opening: a thank-you to Kazuki Takahashi in place of the makers' logos, then the title *Yu-Gi-Oh! Battle City Worldwide Edition* with Press Start, New Game and Continue | implemented, tested |
| Card Masters: win five duels with the Dark Magician and Arkana calls you out; five cards and a title | implemented, tested |
| The Blue-Eyes Usurper: win five duels with a Blue-Eyes White Dragon (or the Ultimate Dragon) and Kaiba calls you out, once; five cards, or he takes every Blue-Eyes White Dragon | implemented, tested |
| The Red-Eyes Cup: win five duels with Red-Eyes B. Dragon in the deck and Joey invites you; Rex Raptor in the semi-final, Joey in the final, five Red-Eyes cards | implemented, tested |
| The Queen of the Sky: win five duels with at least one Harpie card in the deck and Mai Valentine invites you; the eight Harpie cards of the sheet for the winner, nothing lost in defeat | implemented, tested |
| The Creator's Challenge: win five duels with at least one Toon monster in the deck and Maximillion Pegasus invites you; five Toon cards for the winner, nothing lost in defeat | implemented, tested |
| The Shadow's Invitation: win five duels with an Egyptian God in the deck and Yami Marik invites you; five cards around Ra for the winner, nothing lost in defeat | implemented, tested |
| Destiny's Meeting: win five duels with Destiny Board, Dark Necrofear or Curse Necrofear in the deck and Yami Bakura meets you in the street; his six cards for the winner, nothing lost in defeat | implemented, tested |
| Five cards of the Dark Magician, given by Arkana only, who plays them himself: Dark Magician of Chaos, Dedication through Light and Darkness, Magician's Circle, Skilled Dark Magician, Dark Magical Circle | implemented, tested |
| The Nameless Duelist: after every five duels a stranger may stop you in the city; one of five decks at random, three of his fifteen cards for each victory | implemented, tested |
| Every attack hits with the element of the monster: light, dark, water, fire, earth or wind, with its own animation and sound | implemented, tested |
| Overview of the week (SELECT on the map) | implemented, tested |
| Shadow Encounters: 9 bosses with a deck, a field, a Field Spell, a pack and Convergence Monsters of their own; the first victory gives a Convergence Monster for certain | implemented, tested |
| Grand Championship: groups, semi-finals, final best of three; an interrupted duel is replayed; never a Convergence Monster as prize | implemented, tested |
| Convergence Summoning: 26 added monsters, two materials of one Attribute or Type, every effect; the computer uses them | implemented, tested |
| Two-Material Collection: 15 further Convergence Monsters, two monsters of one Attribute, one Arrival Effect each, no bonus on the field. Won from the bosses, who also play some of them | implemented, tested |
| 16 further cards of the 2004 version: Arcane Suppression, Crimson Avenger, Abyssal Collector, Guardian of the Last Light, Lord of the Skull Servants, five Spell Cards around Rituals and the Graveyard, six monsters without an effect. In the bosses' packs | implemented, tested |
| Bone Mouse and Clown Zombie have an effect, as in the 2004 version . Clown Zombie's Skull Servant may be summoned in either position, in 2004 only in Defense Position | implemented, tested |
| A new game offers the decks WATER, FIRE and EARTH, with their names on the boxes. Games already begun are not touched | implemented, tested |
| Their frame in black and crimson, on large and small cards | implemented, seen in pictures |
| Real pictures on the small cards of a duel, instead of black | implemented, tested |
| Toon Kingdom, a new Field Spell: all Toon monsters on the field gain 500 ATK and DEF. Pegasus' field and in his pack; the computer plays it | implemented, tested |
| Added cards cannot be traded by link cable: the original game does not know them | implemented, its routine tested alone |
| Animations with sound for 24 key cards, those of the 2004 version; B ends them | implemented, tested |
| New decks for the 23 ordinary opponents (26 lists): 40 cards or more around each one's theme, stronger from Kaiba's little brother to Yugi | implemented, tested |
| Battle City, a screen in the overview: rank with 8 titles, 14 achievements, points from every victory | implemented, tested |
| 26 challenges: no Spells, no Traps, Level 4 at most, no Fusion Deck, one Type or Attribute, 4000 Life Points, and "Legends" that wait on the other side (Dark Magician, Perfectly Ultimate Great Moth, B. Skull Dragon, Gate Guardian, Blue-Eyes Ultimate Dragon) | implemented, tested |
| Champion's Ladder: once all bosses were beaten, all of them again in a row with 9000 to 12000 Life Points | implemented, tested |
| 16 collections (Types, Attribute, Level, rarity, groups) worth points once complete | implemented, tested |
| Duel mats (the fields of beaten bosses) and card backs in 6 colours, one more with each rank | implemented, tested |
| Rivals: words of their own before a duel you ask for, and after the fifth victory | implemented, tested |
| Slifer the Sky Dragon and his quest; the full run of that build (0.7): 111 parts, 781 checks, no failure | implemented, tested |
| Obelisk the Tormentor and his quest | implemented, full run: 124 parts, 857 checks, 0 failed |
| The Winged Dragon of Ra and his quest | implemented, tested |
| The Pharaoh's Challenge: four duels in a row, Atem last; two titles, golden card back, five cards | implemented, tested |
| 11 themed cards (Cyber Dragon and his Fusions, Power Bond, Ancient Gear Golem, six Monarchs) and nine themed duelists who give them | implemented, tested |
| Temporal Reversal, the fifth experimental card; the Rare Hunter plays it, it is in the boss pack | implemented, tested |
| Deck Recipes: 24 decks with names, saved, loaded, renamed, copied, deleted (SELECT on the map) | implemented, tested |
| Card catalogue: every card with picture, numbers, full text, every way to get it and whether that is open now; search, filters, favourites, newest cards (`hack/catalogue.c`) | implemented, tested |
| Events: one a week, eight special ones; weekly tasks; boss trials (`events.toml`, `hack/events.c`) | implemented, tested |
| Computer opponents that look for the winning blow, use Monarchs for their effect, plan Power Bond, and have a style each (`styles.toml`, `hack/ai.c`) | implemented, tested |
| Balance: a gentler start of the bosses, cheaper Convergence Monsters, see "Balance" | implemented, measured |
| Build 0.14.1 (Arkana in place of the Rare Hunter; data only, the same code) | not the full run: `test_masters.py`, ten parts, and the 61 parts that read the same data | no failure |
| Full run of build 0.17 (The Red-Eyes Cup) | 350 parts, 2101 checks, 0 failed; 55 parts could not start at first (a folder was missing in the copy they ran from) and were run on the same build afterwards |
| Full run of build 0.18 (The Queen of the Sky) | 380 parts, 2271 checks, 0 failed |
| Full run of build 0.19 (The Creator's Challenge) | 403 parts, 2389 checks, 1 failed: an outdated check (a Toon stays when another Field Spell replaces Toon Kingdom; it is meant to go). Corrected, that part passes on the same build |
| Full run of build 0.20 (The Shadow's Invitation) | 429 parts, 2501 checks, 0 failed |
| Full run of build 0.21 (Destiny's Meeting) | 460 parts, 2632 checks, 0 failed |
| Full run of build 0.22 (duel mats and card backs) | 470 parts, 2768 checks, 0 failed |
| Full run of build 0.16 (The Blue-Eyes Usurper) | 328 parts, 1980 checks, 1 failed: The White Stone of Legend (DEF 250) and Kaiser Sea Horse (1650) had no full hundreds. Now 200 and 1600, two bytes of the ROM; after that the 33 parts about these cards, stats, catalogue and Card Masters again: 0 failed |
| Full run of build 0.15 (the Dark Magician's cards) | 312 parts, 1878 checks, 0 failed |
| Full run of build 0.14 (Card Masters) | 299 parts, 1781 checks, 0 failed; ten of the parts are `test_masters.py` |
| Full run of build 0.13 (the opening) | 289 parts, 1734 checks, no failure left; `test_opening.py` 42 checks. 7 parts failed at first because the tests pressed blindly through the old title and closed the next page; corrected and repeated on the same build |
| Full run of build 0.12 | 289 parts, 1734 checks, no failure left. One check expected the original's way to attack from an opponent who now plays defensively, 26 compared a number that now also holds the style: tests corrected, repeated on the same build |
| Full run of build 0.11 | 238 parts, no failure left (14 failed at first through the tests, not the game: a save read before it was written, a name missing in a table; corrected and repeated on the same build) |
| Full run of build 0.10 | 224 parts, 1372 checks, no failure left (one check expected the old menu line, was corrected and its part repeated) |
| Duelist Level 1 to 100, 16 titles, 32 feats (24 until build 0.11; 7 of them hidden), lifetime milestones, collection rewards, 28 exclusive packs, Duelist Profile | implemented; full run of build 0.9: 157 parts, 1038 checks, no failure left (5 parts failed at first through expectations of the tests, not the game, and were repeated) |

Data: [expanded.toml](../worldwide/expanded.toml) (bosses, Championship), [opponents.toml](../worldwide/opponents.toml) (the others' decks), [convergence.toml](../worldwide/convergence.toml) (added cards), [starter_decks.toml](../worldwide/starter_decks.toml), [city.toml](../worldwide/city.toml) (Battle City). Code: [worldwide/hack](../worldwide/hack). What was found out before: `worldwide/audit`.
| New ATK and DEF for 504 monsters: 479 as in the 2004 version, 25 rounded down to full hundreds, so all monsters have full hundreds. Sangan and the six recruiters find monsters up to 1700 ATK, in all six languages' texts (`stats.toml`, `../cards/balance.toml`) | implemented, tested |
| Duelist Points (DP): one balance for everything, up to 999,999; a note on the map after each duel (`economy.toml`) | implemented, tested |
| Four merchants who move every week, seen on the map; packs, weekly single cards, stock with conditions; Convergence Pack 1,500 DP, featured Convergence Monster 6,000 DP | implemented, tested |
| Underground Duels: three fixed wagers and a hidden champion after 8 victories there, at a place that changes every week | implemented, tested |

## Tests

All in mGBA with the built ROM; the last build, except for the idle duels (an earlier one). They need a save of a started campaign.

| Program | Looks at | Result |
|---|---|---|
| `test_wwe.py`, 11 parts | overview, victories, defeats, all bosses and their packs, repeated victories, Championship won and lost, dates, damaged saves, switched off in the middle, old content | PASS |
| `test_converge.py`, `collection_1` to `3` and `aegis` | each of the 15 of the Two-Material Collection summoned by the player and by the computer, every effect; Radiant Aegis Knight against the computer's attacks and the player's | PASS, 68 checks |
| `test_others.py`, 7 parts | the 16 other cards, Bone Mouse and Clown Zombie: effect, what must not happen, what the computer does with them | PASS, 55 checks |
| `test_starters.py` | each box: exact cards, saved, first duel | PASS, 9 checks |
| `test_city.py`, 18 parts | every page; points, ranks, collections, mats, backs; each kind of rule with a wrong and a right deck; all 26 challenges and the ladder won, lost, drawn, interrupted; three Legends played to the end by the computer | PASS, 117 checks |
| `test_converge.py`, the other 11 parts | each of the 26 monsters, what must be refused, battles, activated effects, the computer, deck editor and save, trade, Toon Kingdom | PASS, 137 checks |
| `test_pictures.py`, 10 parts | 16 and 17 different cards at once; a long duel against each of the 9 bosses: every face-up card shows its own picture | PASS |
| `test_opponents.py` | all 26 lists: the deck in the duel is the one in the file, card by card; the computer plays it through against a player who only draws and has 30000 Life Points | PASS, 52 checks; it won all 26, in turn 10 to 40 |
| Whether the new decks are as hard as intended for a person | | NOT TESTED |
| Idle duels against all 9 bosses | hangs: none; 8 of 9 summoned a Convergence Monster, the Rare Hunter did not | PASS |
| Speed with and without small pictures, two duels (earlier build) | frames without a new picture: 95 and 128 of 5800 with, 76 and 179 without | no difference to be seen |
| Speed of duels before and after the animations came in, bosses 2 and 9 | 274 and 283 before, 257 and 285 after, of 12400 | no difference to be seen |
| Animation when there is no room for its tiles | | NOT TESTED |
| `test_nameless.py`, 16 parts | the 15 cards of the Nameless Duelist's decks: values, effect, what must not happen, what the computer does with them; Kycoo, Dark Magic Curtain and Nobleman of Extermination played by the computer | PASS |
| `test_rival.py`, 18 parts | the Nameless Duelist: when he comes, his five decks card by card and played through, how often each is drawn, winning, losing, the cards he gives, the last stage, and how the computer plays his equips and Dust Tornado |
| `test_attacks.py`, 10 parts | the element of each attribute in a battle and in a direct attack: which film, on which side, whole, with its sound, the usual result; attacks of the computer; ties, a weaker attacker, DEF, face-down; ended with B, hurried with L: the screen is the same afterwards; Obelisk and other cards |
| `test_animations.py`, 9 parts | each of the 24 cards: shown to its end, then its effect; ended with B, effect and screen are the same afterwards; negated by Solemn Judgment: nothing shown; played by the computer; six sounds compared sample by sample | PASS, 63 checks |
| `test_stats.py`, 3 parts | every card's values against the lists, no other card changed; each of the seven searches offers 1700 and not more; texts | PASS, 23 checks |
| `test_economy.py`, 20 parts | see "Duelist Points" | PASS, see there |
| `test_gods.py` obelisk, untargeted, computer_obelisk, targets_1, targets_2 | Obelisk: Summon, effect, no attack that turn, seven cards that target against an ordinary monster, him alone and him beside another; Magic Cylinder; the computer with him and against him | PASS |
| `test_quests.py` second_opening and seven parts o_... | Obelisk's quest: opening at 30, both quests at once, duels, card exactly once, all three decks played to the end | PASS |
| `test_gods.py`, 6 parts | Slifer: pictures, three Tributes, refusals, Trap Hole, each effect, revived, the computer, deck editor | PASS |
| `test_quests.py`, 11 parts | Slifer's quest: opening, talks, duels won, lost, drawn, switched off; the card exactly once; older saves; log; both decks played to the end | PASS |
| `test_progress.py`, 33 parts | each count in duels really played, Fusion and Flip Summon, negated Spell, Mirror Force; every threshold of every ladder one short and reached; every level reward; every feat done, just missed, done twice, duel lost; every title; five collections counted against Python's own count; packs switched off and on; matches; surrender; older and damaged saves; every page | PASS |
| `test_gods.py` ra, ra_changes, computer_ra | Ra: Summon, Life Points paid, refused, only 100 left, 12000; 1000 for a monster, twice in a turn, B, too few, Obelisk; Monster Reborn; taken by Change of Heart; the computer with enough and too few Life Points | PASS |
| `test_gods.py` deck, deck_1147 to deck_1158 | Slifer, Ra and each themed card: from the trunk into deck or Fusion Deck, saved, loaded, in the next duel | PASS |
| `test_quests.py` third_opening and seven parts r_... | Ra's quest: opening at 60, talks, three duels, the card exactly once, all three decks played to the end | PASS |
| `test_themed.py`, 32 parts | each themed card for player and computer; page, announcement, the nine duels with deck, victory, reward, rematches to three copies, defeat, draw, switched off at every state of the save; each deck played to the end by the computer | PASS |
| `test_pharaoh.py`, 12 parts | who is invited; all four trials in order with their decks; no way to the map; defeat in each trial; draw; switched off in a duel, between two, and at every state of the save after the last victory; reward once; second time without reward; titles, collection, card back; each deck played to the end | PASS |
| `test_reversal.py`, 8 parts | Temporal Reversal used by the player and by the computer: the cards it answers, Traps in a chain, and when it must not be offered | PASS |
| `test_catalogue.py`, 4 parts | every section, theme, filter and order against the cards' own numbers; pictures by the pixel; sources; marks; damaged save | PASS |
| `test_events.py`, 10 parts | the event of 13 weeks of a year; won, lost, drawn, switched off in and between duels; rules; trials; tasks; older saves; power off at nine moments; the whole way from the catalogue's hint over the event to the card in the collection | PASS |
| `test_ai.py`, 9 parts | 58 positions, one turn of the computer each | PASS |
| `test_recipes.py`, 5 parts | every page; loading into other decks, missing cards, the rules' limits; all 24 places; each byte of the newer copy damaged, switched off at every moment of writing; the game's own save unchanged | PASS |
| Snatch Steal and the like on a monster of Power Bond | | NOT TESTED |
| How fast levels and DP come for a person | | NOT TESTED |
| The quest played by a person from the first victory on, and how hard its duels are | | NOT TESTED |
| Trade between two consoles | | NOT TESTED |
| The game's own tournaments from beginning to end, every match won (`test_economy.py`) | Saturday, all three rounds of the Challenge Cup and of the K.C. Cup | PASS |
| Limitation tests and a raid's first three duels: their DP | begun by the event's number, not found on the map by play; the 250 DP extra for a raid's fifth duel were not reached | PASS; the extra NOT TESTED |
| Real hardware, other emulators than mGBA | | NOT TESTED |

## Room for cards

`worldwide/added_cards.py` has 1280 places: stats 0xC00000, IDs 0xC01400, palettes 0xC01E00, then the names and texts; pictures at 0x1400000, behind the animations. IDs from 0x700 to 0x7CF can be used
(from 0x7D0 on an ID means a second picture), so 208 cards at most; 60 are taken. The save counts 2047 numbers.

Radiant Aegis Knight ("the opponent cannot select another monster"): the player's cursor for a target is asked at 0x58CF8, the computer weighs each of its attackers at 0x6640C. With the knight there it
attacks the knight if that monster is stronger, else not with this monster. The game's own Legendary Fisherman binds only the player.

## Places in the engine used by the other cards

| Address | What |
|---|---|
| 0x20B14, 0x2176C, 0x21E02 | the orders "this card goes to the Graveyard": destroyed or thrown away, Tributed, lost a battle |
| 0x28BD4 | the call of the effect being carried out: tells whose effect destroys a card |
| 0x3539C | may this card be activated? Asked 15 times, for the hand and the field, the player and the computer |
| 0x50812 | the summon of all 16 Ritual Spell Cards |
| 0x4F328, 2nd argument | what kind of summon: 5 Normal, 8 Set, 6 Flip, 7 Special |
| orders 0xD0, 0xD2, 0xD3 | a card of the Graveyard to the top of the Deck, to the hand, away for a Special Summon; 0xC2 out of the hand, 0x65 out of the Deck |
| 0x6B6DC | the computer tries a Spell Card by its ID; 0x6BE6E is the first try, Pot of Greed |
| 0xE4C8, 0xE3FC | the deck of a new game, by box; one card into the deck |

## Battle City

Its state lies in bytes of our save block that were always 0 before, so a save of build 0.4 goes on with 0 points. A purchase is paid and drawn in one and the same store; the cards then come the way
a boss's pack does, so switching off neither loses nor doubles them. The rules look at the deck before the duel; nothing is forbidden during it. Life Points other than 8000 are given by the game's own
commands for damage and gain (0x22F18, 0x23038), the only ones that draw the number. A mat takes the place of the game's background 0, so a Field Spell still shows its own. The backs' 16 colours are
at 0x9AEE94, on the screen in palette 1 of the field and palette 0 of the sprites; `pictures.c` changes them there, and only where the game's own lie. The packs' cards: 0x23D298, 32 packs with 8 lists each, the
rarest first.

## Duelist Points, merchants, Underground Duels

Everything is in `worldwide/economy.toml`; `hack/economy.c` carries it out. On the map, L visits whoever is at the place the player looks at (standing there, or holding a direction). T, D, K, R and U mark the
places. Battle City > Merchants shows the week's places on a small map.

**The game's own "duelist points"** (profile +0x215C, needed for the Challenge Cup) are something else and are left alone.

| Merchant | Always | Another one each week | With a condition |
|---|---|---|---|
| Card Trader | 3 packs, 250 | 2 packs, 250; 2 single cards, 300 | |
| Underground Dealer | Black Case (rare cards), 750 | single cards, 800 and 1,500 | a second very rare card, 1,200: 3 Underground wins |
| KC Exchange | Spell Archive, Hidden Snares, 375 | a Spell and a Trap Card, 500 each | Champion's Case, 600: a Grand Championship title |
| Relic Merchant | Convergence Pack, 1,500 | the featured Convergence Monster, 6,000 | there only once a boss was beaten; the packs of the beaten bosses, 375 |

Single cards are sold once a week; packs without a limit. Where everybody is and what they sell follows from the day counter alone (twelve weeks, then again; each list of cards in a fixed shuffled order), so
nothing of it is saved but the purchases of the week.

**Nothing can be lost or doubled.**
* Purchase: paid and drawn in one store of our block; the cards then come the way a boss's pack does. A single card is put into the trunk by us; whether it had arrived is seen by counting the cards.
* DP of a duel in the game's own hands: the game saves such a duel only a little later, a raid's only when the next one begins. So they are promised for the following day, and paid once the save itself
  holds that day (0x0E002150). Switched off before, neither the day nor the DP are there; behind it, both are.
* Wager: written down when it is accepted, paid once the hands are dealt, settled with the result in one store. Switched off before the hands are dealt: nothing lost. Behind that: the stake is lost, and it is
  said at the next start, because the ROM cannot tell a crash from leaving. The day is not used up then. A draw gives the stake back.

| Place | What |
|---|---|
| 0x230338 -> 0xCA68 | result of a match in the game's own tournaments; afterwards the number of what is said next tells: 432 won for good, 420 and 426 a round won, 414 lost |
| 0x23040C -> 0xA030, 0x230388 -> 0xDE88 | results of limitation tests and of encounters |
| 0x03004470 | the sprites' list the game copies to the screen; the map uses its first 20 |
| sprite tiles 528 to 575, 848 to 895 (columns 16 to 31), sprite palette 15 | not used by the map on any of 14 days looked at |
| 0x173A88 | the 14 places' neighbours, four each |

**Where Convergence Monsters come from:** boss packs (the first victory's one is certain, as before), the Relic Merchant's two wares. All other wares, the packs of the challenges, the hidden champion's prize and the game's own
32 packs were looked through: none. Link trade refuses them.

**Old saves:** Battle Points of build 0.5 become DP, 25 for each, once. The save of build 0.6 should not be used with an older build again: that one would not know the DP.

`economy.py` simulates 52 weeks. How often a player wins is assumed there, not measured:

| Player | DP a week without wagers | with careful wagers | Weeks to the first 1,500 / 6,000 DP, without wagers |
|---|---:|---:|---:|
| beginner | 668 | 124 | 3 / 8 |
| average | 1,064 | 816 | 2 / 5 |
| expert | 1,592 | 2,256 | 1 / 4 |

With events and weekly tasks (60, 85 and 100 per cent of the tasks). Before them, `--old`: 510, 818 and 1,250 DP a week without wagers.

So wagers are for those who win more than they lose. Nobody gets stuck: every ordinary victory brings at least 50 DP.

`test_economy.py`, by the list of the specification: each tier won, lost, drawn and with 1 DP too few; left in the duel and before it; a duel's result counted twice, also after switching off at every moment between the
duel and the next day; places early and late in the week and in the next one; restocking; sold out; 40 and 41 of 41 Convergence Monsters owned; first victory over a boss; every list of cards searched for Convergence Monsters;
Saturday tournament and both cups won to the end; limitation tests; three duels of a raid, switched off after each. Full trunk: refused from 999 copies on, NOT TESTED.

## The God Card quests

`worldwide/quests.toml` holds them, `hack/quests.c` carries them out. A quest opens with a number of campaign victories (Slifer 10, Obelisk 30; Ra 60), apart from the bosses, and never closes. The
Antiquarian (portrait 37) announces it once. A red ! stands on the map where the next stage waits; L there. Battle City > God Card Quests is the log.

| "The Sky Dragon's Awakening" | Where | Who |
|---|---|---|
| 1 | Far North-East | the Antiquarian: words |
| 2 | South Coast | Shadi: duel, 40+ cards with an answer to everything |
| 3 | Far North-East | the Antiquarian: words |
| 4 | North | Strings: duel, the Trial of the Sky; Spellcasters, walls and drawing. Then the card |

A quest duel takes the day whatever its end. Lost or drawn: the stage stays. Switched off in a duel: the stage stays and no day passes. Victory in the last duel writes "quest done" and "card owed" in one save;
it is handed over like the other rewards, once. It brings no Duelist Points. Strings has no Slifer in his deck.

**Save.** The block is version 2: 144 bytes, the first 128 as before, then the stages of three quests and what was announced. Version 1 (builds to 0.6) is read and goes on with everything in it. A save written by
this build is not read by build 0.6: it would start its own data (victories, DP, bosses) at nothing. The game's own save is the same for both.

**Slifer** (`hack/gods.c`, number 1145, ID 0x73A). The game knows one or two Tributes, so he has a Normal Summon of his own: menu, three monsters, question.

| Real card | Here |
|---|---|
| Three Tributes, cannot be Normal Set | the same |
| Normal Summon cannot be negated, nothing can be activated then | the same |
| ATK and DEF 1000 x cards in the hand | the same |
| Opponent's monster Normal or Special Summoned in Attack Position: -2000 ATK, destroyed at 0 | the same; the loss ends if the monster leaves its place, so also if it changes sides |
| Special Summoned: to the Graveyard in the End Phase | the same |
| DIVINE, Divine-Beast | shown so in the card view, in duels and in the lists. Stored with the Type Reptile, because the engine takes the real one for no monster: a filter by Type in the deck editor finds him there |

The computer Tributes its three weakest monsters for him if he will have 2000 or more, more than each of them and more than the strongest monster of the player.
He is in no pack, shop, prize or collection. One copy exists; added cards cannot be traded.

**Places in the engine:** Normal Summon 0x642F8 (player, place in the hand, zone, zones to Tribute, 1 = face-up); it leaves the mark "Normal Summon used" (side + 8, bits 4 and 5) to its caller. "Can it be Summoned"
0x62ADC; menu actions Summon and Set at 0x25B34; the event others answer to: 0x4F328, not called for a God. Icons: card view 0xEACE and 0xFC06, line below the field 0x326EC, lists 0x75612, trunk 0x7862A and 0x78636.
**Obelisk** (number 1146, ID 0x73B) uses the same Summon. In the Main Phase his menu offers the effect while two others can be Tributed and the opponent has a monster: choose
two (B stops before anything is paid), then all of the opponent's monsters are destroyed. He has no Attack in his menu for the rest of the turn; the computer's cannot attack either.
*No target:* each card that targets has a routine for it in the sixth column of the effect table (0x232BF4). While it runs (called at 0x5F438, 0x4FB7C, 0x27EEC, 0x27F2A), and while the
game checks if the card can be activated, his zone reads as empty, for person and computer alike. Left out: routines that choose a Tribute or a card in the Graveyard. Magic Cylinder,
Enchanted Javelin and Mask of Weakness target the attacker without a routine, so they cannot be activated while he attacks. Cards that do not target (Raigeki, Fissure) take him.
The computer pays for the effect against three monsters or more, or one of 4000 ATK; else it attacks.
*Found by the full run and mended:* the game asks "may this card of the hand be activated?" (0x35524) with an entry on the stack it fills only in part. What our code left there read as
"kind 0x11", and Swords of Revealing Light was refused as the last card of the hand. The rest of the entry is now cleared first.
Limits: only the cards named in the test were played against him, the others share their routines or were read in the code. Equip cards' routines count as targeting too, your own included.
Nobleman of Crossout is wasted when a face-up monster is chosen with it; the build before Obelisk does the same.

**Obelisk's quest**, "The Trial of Strength": Duke Devlin (East, talk), Bandit Keith (South-East, attackers only), Rex Raptor (West Coast, Tributes for giants), Kaiba Seto (Centre South,
Warriors and Machines, the guardian). None of them has Obelisk in the deck.

**Ra** (number 1158) uses the same Summon.

| Real card | Here |
|---|---|
| Three Tributes; cannot be Special Summoned; the Summon cannot be negated, nothing can be activated then | the same |
| When Normal Summoned: pay Life Points until 100 are left, gain that much ATK and DEF | the same; asked with YES and NO. The gain goes with him if he changes sides and is lost if he is turned face-down |
| Pay 1000: destroy a monster on the field | the same, as often as wanted, B stops before anything is paid. Refused with exactly 1000 left, which would lose the duel |

The computer Summons him in Main Phase 1 if his blow ends the duel, or if it has 4000 Life Points or more; and only if he will be stronger than the strongest monster of the player. It pays 1000 with more than 2500 left
for a monster nothing of its own can beat. Nobody's effects of the animated series are in him.

**Ra's quest**, "The Sun God's Secret", five stages: the Antiquarian (North-West), Ishizu Ishtar (West: first fragment, LIGHT), Bakura Ryou (South-West: second fragment, risks his Life Points),
the Antiquarian again, Marik Ishtar (Centre North: FIRE, Tributes, Life Points). None of them has Ra in the deck.

## The Pharaoh's Challenge

`worldwide/pharaoh.toml`, `hack/pharaoh.c`. Once all three quests are done the Antiquarian brings the invitation, and a white sign stands in the Far North-East. New places cannot be added to the map, so it is an existing one.
The page says before anything begins: four duels, no map in between, one defeat ends the attempt.

| Trial | Who | Deck |
|---|---|---|
| Sky | Ishizu Ishtar | Spellcasters, drawing, answers; Slifer |
| Obelisk | Kaiba Seto | strong attackers, Tributes; Obelisk |
| Sun | Marik Ishtar | FIRE, Life Points, Thestalos; Ra |
| Final Test | Atem (portrait 38; in the duel the game's Yugi Muto, with his music) | Magnet Warriors, Dark Magician, all three Gods |

The attempt takes one day. Lost: it is over, nothing else is gone. Draw: the same trial again. Switched off within or between duels: the trial that was due is played again, the passed ones stay passed; until the end the game always
comes back to this page. There is no way out but the duel itself, where one can give up. First victory: *Pharaoh's Legacy* and *Pharaoh's Chosen* (each plan names one title for it), the card back *Pharaoh's Gold*, a pack of five fixed
cards, "completed" in the quest log, points and DP of a challenge. It can be played again from the log, for points and DP only.
In duels played to the end the computer Summoned Obelisk and Ra from these decks by itself; Slifer was seen in `test_gods.py` computer.

## Card Masters

`worldwide/masters.toml`, `hack/masters.c`, tests in `test_masters.py`. Battle City > Card Masters. Not campaign victories open such a duel, but duels won in which the player brought one certain card into play.

**What counts.** The card, whichever of its pictures it has (the Dark Magician is three numbers, 789 to 791), Summoned by the player in any way, not Set; a Spell or Trap Card when it is activated. `arrived` and `seen_order` note it in `Counting`,
the duel's result decides. Every duel against the computer counts; those of the game's own days once the game has saved the day, like the other counters. Counting begins with this build.

**The call.** With the fifth victory Arkana speaks once, then his invitation is shown; it waits in the menu. The card must be in the Main Deck. Lost or drawn: only the day is gone. The first victory brings
the five cards below and the title Master of the Dark Arts, a rematch one more of each owned fewer than three times.

**The second one, Kaiba.** `in_deck`: a victory counts when a Blue-Eyes White Dragon lies in the Main Deck, or the Ultimate Dragon in the Fusion Deck (`also`), or when one came into play. `takes`: a page warns and
says how many copies are at stake, then he speaks. Who loses, loses all copies of both pictures in Main Deck, Side Deck and trunk, through the game's own routines (0x0808B0E4, B170, B094), because it keeps a list of
each deck beside the numbers; counter and call begin anew. `once`: after the victory there is no second duel. A duel that is switched off takes nothing. With fewer than 40 cards left the referee sends the player away, as always.

**The third one, the Red-Eyes Cup.** A competition: `[master.semi]` is a duel that comes before the real one, with an opponent, a deck and speeches of its own (`master_duel`). Who wins it is in the final, which stays so
when the game is switched off; who loses either duel begins with the semi-final again, at once, and loses nothing else. A draw is played again. A victory counts with Red-Eyes B. Dragon or Red-Eyes Black Metal Dragon in the
Main Deck. After the first victory the whole cup can be played again for one more of each card owned fewer than three times. Joey's deck: the Red-Eyes cards, dice and other luck, Equip Cards, cards that draw. Tests in `test_cup.py`.

**The fourth one, the Queen of the Sky.** `any = true`: any card with "Harpie" in its name in the Main Deck counts, one victory per duel (`MASTER_ANY`). Mai has her own Harpie deck. The eight cards come together: `reward` holds the first five,
`more` the other three, all in one store(). Tests in `test_sky.py`.

**The fifth one, the Creator's Challenge.** `any = true` as Mai's: the six Toon monsters (Toon Alligator, Toon Summoned Skull, Manga Ryu-Ran, Toon Mermaid, Blue-Eyes Toon Dragon, Toon Dark Magician) count, Toon World and Toon Kingdom do not.
A victory brings Toon Dark Magician, Toon Kingdom, Manga Ryu-Ran, Toon Table of Contents and Comic Hand; a rematch brings one more of each. Tests in `test_creator.py`.

**The sixth one, the Shadow's Invitation.** `any = true`: The Winged Dragon of Ra, Slifer the Sky Dragon and Obelisk the Tormentor count, a card that only names Ra does not. The words are those of the proposal. `rises = true`: between his last
words and the duel the card appears in its own light (`P_RISE`, `draw_rise` in `hack/masters.c`), just under two seconds, any key goes on. His deck has 40 cards. Not in this game, so not in it: Ra's Disciple (Giant Germ does the same work), Battle
Fader, Planet Pathfinder, Marshmallon, Mystical Shine Ball, Mound of the Bound Creator, Blaze Cannon, Millennium Revelation, Foolish Burial, Metal Reflect Slime, Sun God Unification, Call of the Haunted.

**The seventh one, Destiny's Meeting.** `any = true`: Destiny Board, Dark Necrofear and Curse Necrofear count; the proposal names no condition, this one follows the others. The words are those of the proposal. `shadow = true`: in place of the card
the Millennium Ring glows (`draw_ring`), and the duel has the field of the boss Yami Bakura. His deck has 40 cards around Destiny Board. Tests in `test_destiny.py`, with three duels played through.

**Save.** Who is in the final: one more byte of `More`. Counters: 16 bytes of `Progress`, which were 0. Called, won: two bytes of `More`, which were 0; victory and cards owed are one store(). Eight Card Masters at most.

**Mended with it:** the page of a single card said "A GOD IS WITH YOU" for every card below Slifer's number (signed subtraction), so also for a merchant's.

## The Dark Magician's cards

`hack/magician.c`, numbers 1160 to 1164, tests in `test_magician.py`. Only Arkana gives them; his deck (41 cards) is built of Spellcasters around three Dark Magicians.

| Card | How it works here | Different from the real card |
|---|---|---|
| Dark Magician of Chaos | In the End Phase of the turn he was Normal or Special Summoned, one Spell Card from the Graveyard to the hand, if wanted. What he destroys in battle is removed from play, and so is he, face-up, whenever he would leave the field: destroyed, Tributed, returned to hand or Deck | nothing known |
| Dedication through Light and Darkness | Quick-Play. The Tribute is the cost; Chaos from the hand, Deck or Graveyard | a face-up Dark Magician; with several the first one is Tributed |
| Magician's Circle | At the attack of a Spellcaster of either player. Its owner chooses first, then the other | not usable if its own player has no fitting monster in the Deck |
| Skilled Dark Magician | One Spell Counter for each Spell Card that was activated and not negated, three at most; they are drawn on his small card. With three he offers his effect | none for a Spell Card while he is face-down |
| Dark Magical Circle | A look at the top three cards and one to the hand; whenever Dark Magician comes, one card of the opponent's out of play. Each once per turn | the cards left keep their order; the real card lets the player order them anew |

**Out of play.** Where a card leaves the field the game asks for Banisher of the Light (0x11BFC); four of these calls ask `stays_out` first, the two ways to hand and Deck go through `to_elsewhere`.
**Spell Counters** are not in this game: `Themed.counters`, cleared with the zone. Pictures 1165 to 1167 are his with one to three orbs.
**The computer** plays the Circle first, then Thousand Knives while its Dark Magician is there, then Dedication; it uses three counters at once, and Magician's Circle at every attack that allows it.

## The cards of the Blue-Eyes White Dragon

`hack/kaiba.c`, numbers 1165 to 1169, tests in `test_kaiba.py`. Where they differ from the real cards:

- **Dragon Spirit of White**: in the opponent's turn the player is asked once, when the Battle Phase begins, not at any moment. In the own turn it is an action of its menu. It is a Normal Monster for Ancient Rules only.
- **The White Stone of Legend** has no Tuner, because there are no Synchro Monsters. The dragon is fetched once nothing else is being carried out, wherever the Stone came from.
- DEF in full hundreds, as every monster here: The White Stone of Legend 200, Kaiser Sea Horse 1600.
- **Kaiser Sea Horse**: the game asks whether he alone shall be Tributed; No leaves two others, as always. LIGHT monsters of Level 7 and more, not Blue-Eyes Toon Dragon. He cannot be used to Set.
- The computer uses all five (`kaiba_plan`): Kaibaman or the Spirit when a dragon is in its hand, Kaiser Sea Horse, Ancient Rules for the strongest.

Found on the way: the computer's Tribute Summon (0x080642F8 with 0x90 | zone) always means player 1's monster. For the player the monster is Tributed first and the card Summoned afterwards.

## The Red-Eyes cards

`hack/joey.c`, numbers 1170 to 1174, tests in `test_joey.py`. "Red-Eyes" monsters are Red-Eyes B. Dragon, Red-Eyes Black Metal Dragon, Red-Eyes Wyvern and Red-Eyes Darkness Dragon.

- **Black Metal Dragon** is an Equip Card out of the hand or from the Monster Zone (Activate). Sent from the field to the Graveyard, as a monster or as an Equip Card, it fetches one of the four monsters or Red-Eyes Spirit. It cannot equip face-down
  monsters. The game knows by a list which Equip Card takes which monster (0x08033948); all seven calls ask `may_equip` first.
- **Red-Eyes Wyvern** asks once at the end of the own turn if nothing was Normal Summoned or Set in it. It is removed from play before the monster is chosen.
- **Red-Eyes Spirit and Wyvern** cannot bring back Red-Eyes Black Metal Dragon (a rule of the game for this monster) or Red-Eyes Darkness Dragon.
- **Inferno Fire Blast** cannot be activated after a Red-Eyes B. Dragon has attacked in this turn; after it none of them attacks.
- **Red-Eyes Darkness Dragon**: Special Summon in the menu of the hand, as with Cyber Dragon. With several face-up Red-Eyes B. Dragons the first one is Tributed.
- The computer uses all five (`joey_plan`): Darkness Dragon as soon as it can, the Spirit in its own Main Phase, Black Metal Dragon on its strongest Red-Eyes, Inferno Fire Blast to win or when something at least as strong as the dragon stands there.

## The Harpie cards

`hack/mai.c`, numbers 1175 to 1182, tests in `test_mai.py`. A "Harpie" card has the word in its name: Harpie's Brother, Harpie's Pet Dragon, Harpie's Feather Duster, Harpie Lady, Cyber Harpie, Harpie Lady Sisters and the new ones except Icarus
Attack and Hysteric Sign. Selected, implemented and tested, all eight. Where they differ from the real cards:

- **Harpie Queen, Channeler, Dancer** count as Harpie Lady on the field for Elegant Egotist, Harpie's Pet Dragon, Cyber Shield and the Hunting Ground. The deck limit is per card, as everywhere in this game.
- **Harpies' Hunting Ground**: also with the opponent's Hunting Ground the player who Summoned chooses. If it is the only Spell or Trap Card, it has to go itself.
- **Icarus Attack**: the Winged Beast is Tributed and the two cards are chosen when it resolves, not before; so no answer can save the Winged Beast.
- **Harpie Channeler** cannot bring Harpie Lady Sisters, whom only Elegant Egotist brings. Level 7 beside a Dragon matters for Gravity Bind and Harpie's Feather Rest; the picture at the lower edge keeps showing 4.
- **Hysteric Sign**: one of its two effects per turn and player. In both places the player chooses between Graveyard and Deck.
- **Harpie Dancer**: the extra Normal Summon may need Tributes and leaves the turn's own Normal Summon as it was. No Set.
- **Harpie's Feather Storm**: until the end of the turn; monsters that come later are not struck, Gods never. In the computer's turn the player is asked for the one in the hand whenever other Effect Monsters stand there; it needs a free Spell and
  Trap Zone. The computer uses only a Set one, against the effect of a monster.
- The computer (`mai_spell`, `mai_plan`, `mai_answers`): Sign, then the Hunting Ground when a Harpie Lady can be Summoned and there is something to destroy; it then Summons her face-up in any case. Queen is discarded when another Harpie is there.
  Icarus Attack for two cards, one of them at least as strong as its own Winged Beasts, or when the player's card would destroy something.
- Found on the way: the search in the game's effect table knew only 256 pairs of places; it now counts in fours. What a monster gives itself (0x08015344) now stops while its effects are switched off.

## Pegasus's Toon cards

`hack/toons.c`, numbers 1183 to 1185 (IDs 0x760 to 0x762) and Toon Kingdom, 1113; tests in `test_toons.py`. Where they stand:

| Card | proposed | selected | implemented | tested |
|---|---|---|---|---|
| Toon Dark Magician, Toon Table of Contents, Comic Hand | yes | yes | new | yes |
| Toon Kingdom | yes | yes | was there before, now with the effect of its picture as well | yes |
| Manga Ryu-Ran | yes | yes | the game's own card | yes |

Where they differ from the real cards:

- **Toon Kingdom** counts as Toon World, for every card of the game that asks for it. When it is activated the top three cards of the Deck go out of play, face-up. A Toon that would be destroyed, in battle or by an effect, stays, and the top card of the
  Deck goes out of play instead: always, without a question, and never the last card. The opponent cannot choose the player's Toons. It keeps the 500 ATK and DEF it had here before, which the real card does not give.
- Another Field Spell in its place destroys the Toons, as Toon World's leaving does. Not if Toon World lies there too.
- **Toon Dark Magician** needs Toon World and a Tribute, cannot attack in the turn he comes, attacks directly when the opponent has no Toon. Once a turn: discard a Toon card, then a Toon monster out of the Deck, or a "Toon" Spell Card Set out of the Deck.
- **Comic Hand** is a Snatch Steal to the game's code (hooks at 0x0801B370, 0x0801B3D2, 0x0803ECAC, 0x0802086A, 0x08020B80, 0x08049CFA, 0x08049F1C, 0x08049FBE), without the opponent's 1000 Life Points. It needs Toon World, and goes when that goes.
- The computer: Table of Contents first, then Kingdom, then Toon World, Comic Hand on a monster of 1500 ATK or more that is at least as strong as its own; Toon Mermaid out of the hand as soon as there is a Toon World; Toon Dark Magician's effect every turn.
- Found on the way: the game's Dark Hole and Raigeki strike the first monster they find until there is none; protected Toons are hidden from them meanwhile (`toons_hide`). And a bug of 0.17 and 0.18: the computer's Black Metal Dragon and the player's
  Harpie's Feather Storm out of the hand moved the first card of the hand instead of themselves. Both corrected, test part `places`.

## Yami Marik's cards around Ra

`hack/marik.c`, numbers 1186 to 1190 (IDs 0x763 to 0x767); tests in `test_marik.py` and `test_shadow.py`. All five: proposed, selected, implemented, tested. Where they differ from the real cards:

- **Reactor Slime**: two Slime Tokens (500/500) once a turn, then only Gods can be Summoned this turn; Setting is allowed. Metal Reflect Slime is not in the game: once in the opponent's Battle Phase he can be Tributed for a Slime Token with 0 ATK and 3000 DEF.
- **Slime Tokens** can be Tributed for a God (and for Obelisk's effect). The game itself lets no token be Tributed for anything, and that stays so for every other monster.
- **Guardian Slime** comes out of the hand after battle damage or damage by an opponent's card, once a turn; into the Graveyard from hand or field he brings Ancient Chant or The True Sun God, once a turn.
- **Ancient Chant** takes Ra from Deck or Graveyard and gives one more Tribute Summon this turn. In the Graveyard it can be removed when Ra is Tribute Summoned: he gains the original ATK and DEF of the Tributes, besides what is paid in Life Points.
- **Soul Crossing** Tributes three monsters of either side for a God in the hand, in a Main Phase; the Normal Summon stays. With a monster of the opponent's among them: one card or effect a turn until the end of the next turn, the Gods' own excepted.
- **The True Sun God** finds Ra, Ancient Chant or Guardian Slime. Special Summoned monsters other than Ra cannot attack in that turn. Ra's Sphere Mode is not in the game: when Ra goes to the Graveyard, this card can be sent there to take him back to the hand.
- The computer: The True Sun God, then Ancient Chant if Ra is not in its hand; Reactor Slime's tokens when a God waits or nothing else is to be Summoned; Soul Crossing for two monsters of the player's, or one that is too strong. It pays for Ra from 4000 Life
  Points on, or for the winning blow.

## Yami Bakura's cards around Destiny Board

`hack/bakura.c`, numbers 1191 to 1196 (IDs 0x768 to 0x76D); tests in `test_bakura.py` and `test_destiny.py`. All six: proposed, selected, implemented, tested. Destiny Board, its four Spirit Messages and Dark Necrofear were in the game. Where they differ from the real cards:

- **Destiny Board**: the game's own card. Its message now comes when nothing else is being carried out, from the Deck, else from the hand; the Board, all four messages, in the Monster Zone or not, win. If one of the set leaves the field, the others go too, wherever they are.
- **Dark Sanctuary**: a message as a monster is 0/0, DARK, Fiend (the screen shows no Level). It cannot be destroyed, chosen, attacked, moved or Tributed, and it is no Convergence material. The player is asked each time while there is room for both; with full Spell & Trap Zones it goes to the Monster Zone by itself. The coin is tossed for every attack.
- **Sentence of Doom**: Set, as any Trap; when it is face-up, its effects are used in the owner's own Main Phase only.
- **Dark Spirit's Mastery**: its second effect is on the menu of the player's own Graveyard (A), which appears only when it can be used; else A shows the pile at once, as before.
- **Dark Spirit of Malice** answers after the opponent's card has been carried out, not before. Neither Dark Spirit can call a Fiend that cannot be Summoned from the Graveyard, such as a Dark Necrofear that never was on the field.
- **Curse Necrofear**: with exactly three Fiends out of play they are taken without a question.
- The computer keeps zones free for the messages, uses Monster Zones for them while it has more than one, fetches Destiny Board first, and calls a Fiend with Dark Spirit of Banishment when the attack would hurt.

## The themed duelists

`worldwide/themed.toml`, `hack/duels.c`; the cards: `hack/themed.c`. Battle City > Themed Duelists. They open with 5, 20, 25, 32, 40, 48, 56, 64 and 70 campaign victories; one announcement for all that are new.

| Duel | Who | First victory |
|---|---|---|
| Cyber Dragon | Espa Roba | 3 Cyber Dragons |
| Ancient Gear | Bandit Keith | Ancient Gear Golem |
| Thunder, Rock, Frost, Firestorm, Storm, Shadow Monarch | Tea Gardner, Odion, Mako Tsunami, Joey Wheeler, Mai Valentine, Arkana | Zaborg, Granmarg, Mobius, Thestalos, Raiza, Caius |
| Cyber End | Espa Roba | Cyber Twin Dragon, Cyber End Dragon, Power Bond |

A rematch brings one more of each card owned fewer than three times, wherever the copies are. A duel takes the day and brings the points and DP of a challenge. Victory and cards owed are one save.
The effects are those of the real cards. Fusion Substitutes do not work for the two Fusions, as in reality. The computer keeps a Monarch in the hand if his effect could only hit itself, and plays Power Bond only if the blow is
worth the damage of the End Phase.

An empty pointer in the icon table freezes the game: found with Slifer in the list of Monster Reborn, mended.

**Code** moved from 0xBC0000 to 0xD60000: 128 KB, 90 KB used. The data (0xBD0000) has 128 KB now, up to 0xBFFFFF.

## The opening

`hack/opening.c`, pictures by `worldwide/opening.py` from the two supplied ones (1671x941), tests in `test_opening.py`.

**How the original starts.** The main loop's first mode, 0x08000764, goes through the list at 0x082284DC: preparation, "Licensed by Nintendo", Konami, Konami Computer Entertainment Japan; the last one's last step sets the mode to the title, 0x08000F64,
with the list at 0x082285F0: look at the save (0x080009F8), picture (0x08000A8C), fade in (0x08000AE4), choice (0x08000BC0), fade out (0x08000B90), the warning before a save is deleted (0x08000C9C), the beginning of a campaign (0x08000EB0).
A step returns 1 when it is over. 0x02014F7E: bit 0 there is a good save, bit 1 Continue is chosen. The game has no keys for a reset.

**What is changed.** One pointer in the first list, four in the second. The save check, the warning and the beginning of a campaign are the game's own. No byte of the save is used and no memory outside the steps' own counters.

**Pictures.** Mode 4, 240x160 in 256 colours: 239 for the picture, 8 for letters that light up. Both pictures are made smaller by the same factor both ways (0.148; 3 or 4 of 247 columns are cut at each side); a dark bar fills the 21 lines that are left. Written anew
because it would be too small: the message (the supplied picture had other words), the prompts, the small line under the title. The names, the logo and the signature are the picture's. LZ77 at 0x1A00000, 88 KB; unpacked by the console's own routine.

**Keys.** The thanks take A only, a second after they are complete, and only when it is pressed anew. The title takes Start only; then Left, Right, A, and B back.

## Duelist Level, titles, feats, milestones, collection rewards

All values are in `worldwide/progress.toml`; `hack/progress.c` carries them out. SELECT on the map, Battle City, Duelist Profile leads to Titles, Feats, Collection Rewards and Duelist Records.

| | |
|---|---|
| Duel played to its end, any mode, won or lost | 20 DP, 10 XP; won 10 XP more; won against a strong opponent (bosses, `strength` 8 and more) 15 more |
| Given up, or switched off | nothing: no DP, no XP, nothing counted |
| Other XP | tournament 100, boss beaten the first time 100, quest 75, Battle City challenge 25, Bronze and Silver feat 25, Gold and hidden feat 50 |
| Level n to n + 1 | 20 + 2n XP; level 100 at 11,880. Beyond that XP are only counted, to 999,999 |
| Ladders | Spells activated, Traps activated, Summons, Fusion Summons, Tribute Summons, attacks, duels: 7 ladders with 75 steps |
| Collection | different cards 50 to 1,000; each Attribute and Type a quarter, half, three quarters, all of what can be won; Legendary Monsters; Egyptian Gods |
| Packs | five cards of a list, cards you do not own first. They hold cards of the game and of this build; exclusive is the pack, not the card |

**What counts.** An activation counts even if it is negated. A Set is no Summon. An attack counts once it is declared. A Tribute, Flip or Special Summon is a Summon too. A Fusion Summon is one by Polymerization or Fusion Gate;
a Convergence Summon is a Special Summon. In a best of three each duel counts by itself. Only the player's own deeds count, only against the computer.

**Deviations from the specification.** *Perfect Control* is left out: it says the same as *Untouchable*. The feat *Trap Specialist* is called *Trap Tactician*, because a ladder and a title have that name.
*Spellbound* allows Setting and Flip and Special Summons. *Heavy Hitter* and *Monster Breaker* need a victory like all others. Fixed numbers for Attributes and Types (10, 25, 50 ...) would be out of
reach for some, so there are quarters. For FIRE, Dragons, Zombies, Dinosaurs, Insects and Machines the last step pays no DP, because Battle City's Collections pay that set. *Shadow Slayer* asks for all 9 bosses, there are
no 10.

**Save.** A block of its own, 512 bytes in two copies at 0x2400 and 0x2600. It says what was ever earned; the old block says how much of it was handed over (`taken`, `packs_taken`). Whatever moment the power goes, the difference is
paid at the next start, once. Duels of the game's own days are promised and paid once the game itself has saved that day. An older save goes on: its bosses, championships, challenges and quests bring their XP, its cards their
collection rewards. If both copies are damaged, counting begins anew and nothing already reached is paid again.

| Place in the engine | What |
|---|---|
| 0x264D0 | every command of a duel, before it is queued: 0x72 a card is activated, 0x33 and 0x34 an attack, 0x31 the battle is fought, 0x43 Life Points change, 0x40 surrender, 0x04 the result (0 won, 1 lost, 2 draw) |
| 0x02018150 | the battle: +0x12 and +0x1E damage to player and computer |
| 0x47F2C | the summon of Polymerization and Fusion Gate |
| 0x0300044E | what the game copies to the screen in every picture. Each screen of the game sets it to 1 first; ours now do too, else the text screen covers them straight after loading |

## Temporal Reversal

A Normal Trap Card (`hack/reversal.c`): "When your opponent activates a Magic or Trap Card that would destroy a card on your side of the field: negate the activation of that card and destroy it."

It is offered as a direct answer to such an activation only, and it knows the cards that count: each Magic and Trap Card of the game that destroys on the field was read in the engine, with what it needs to hit something of yours (Dark Hole:
a monster; Heavy Storm: this Trap itself is enough; Mystical Space Typhoon: its target is yours; Crush Card: a monster with 1500 ATK or more ...). The computer uses the same test.

Not counted, because nothing would be destroyed at that moment or because the game does it elsewhere: effects of monsters, battles, Earthshaker, Skull Lair, Horn of Heaven, Limiter Removal at the end of the turn.
The table in [new-effects.md](new-effects.md) that says "not implemented" is about the 2004 version.

## Catalogue, events, computer opponents

What was found and decided, address by address: [WE_COLLECTION_AI_EVENTS.md](../worldwide/audit/WE_COLLECTION_AI_EVENTS.md).

Weekly events come in the order Rare Card Hunt, themed week, cup, shadows; each has several versions that take turns, so the calendar can be told for years ahead. An event takes one day, however many duels it has; who switches off
between two of them goes on with the next. A boss trial needs a beaten boss, takes a day and pays its DP once. Three weekly tasks count what the lifetime counters count.

`test_ai.py` puts 58 positions on the field and lets the computer play its turn. Of the 48 that do not ask for a style, 13 went wrong before.

**Whole duels.** The same 69 duels (seven bosses, five later lists) with build 0.11 and 0.12: the test player won 9 and 10. So over whole duels no difference in strength can be shown; some bosses end a duel much earlier (turn 4 instead of 6 to 20),
others lose one they had won. No duel stood still. Illegal moves were not counted by themselves: every plan goes through the game's own checks for a Summon or a Spell. What is proven are the 58 positions, not a higher rate of victories.

## Deck Recipes

`hack/recipes.c`. 24 places of 224 bytes, each in two copies, in the save chip from 0x2800 (copy 2 from 0x3D00) up to 0x5200, which the game never touches. The newer good copy counts; the older one is what gets overwritten.
Loading takes the deck apart and puts the recipe together with the game's own routines (0x8AF18, 0x8AF6C ...), card by card, so the number of cards cannot change and its rules stay in force. What the player does not own is
left out, and the page says so before; nothing is replaced by another card. Recipes hold no cards: deleting one costs nothing.

RAM 0x0202B600 to 0x0202DA00 is used by the game nowhere: looked at on the map, in the deck editor, the overview, a duel and after it. Recipes work from 0x0202D600.

## Balance

`measure.py` plays whole duels against an opponent with a careful beginner's rules. It plays worse than a person, so only comparisons count. With a starter deck it loses nearly everything, *in the untouched game too*; with
a solid deck of 1700 to 1900 monsters and the usual staples (cards of the original only) it can tell opponents apart.

| Who, against that solid deck | Won by the test player |
|---|---|
| The 12 lists looked at, original decks (untouched game) | 11 of 24 |
| The same lists with our decks, build 0.10 | 4 of 24 |
| Lists 1 to 6, 8 and 11 after the change below | 3 of 24; the same eight before: 10 of 16 in the original, 3 of 16 with build 0.10 |
| The nine bosses, build 0.10 | 2 of 27 |
| Bosses 1 to 3 after the change | 0 of 9; before 0 of 9 |

So the change took cards away that end a duel at once, but **the test player did not win more often**: the numbers do not show that the beginning became easier. The samples are small, too. Whether it is right is for a person to say.

Changed for that reason:

| What | Before | Now | Why |
|---|---|---|---|
| First boss | after 4 ordinary victories | after 6; later ones still after 4 | he met a starter deck |
| Rex Raptor's boss deck | Raigeki, Change of Heart, Snatch Steal, Torrential Tribute, Premature Burial | more Dinosaurs and Rocks instead | first boss, stronger than the fifth |
| Weevil's | Raigeki, Change of Heart, Snatch Steal | three more Insects | second boss |
| Mako's | Change of Heart, Snatch Steal | two more of the sea | third boss |
| Convergence Pack, featured one | 2,000 and 8,000 DP | 1,500 and 6,000 | all 41 took an average player about 100 weeks |

From Kaiba on the bosses stay as hard as they were meant to be. Levels and the DP of victories were left alone. Of the ordinary opponents, lists 2 to 6 lost Raigeki and whatever takes a monster away, lists 7 to 12 the latter (`opponents.toml`).

## Small pictures

The work is done by [gba/faces.h](../gba/faces.h), the same code as in the 2004 ROM. What differs here:

- The window on the small cards is one pixel larger, the first tiles of the six colours lie 64 apart, each with an upright, two turning and a sideways face.
- Tiles for the field: the turning faces, which the game also loads for the field but shows as sprites only (192). Everything from 723 to 942 belongs to the message window, which clears it whatever its size.
- Colours for the field: rows 11 to 15. Rows 9 and 10 are the large card's that comes up at a summon. From the sixth different card on, cards share a row with the closest colours: at most 4.5 of 31 off on average, except while something lies over the card.
- Tiles for sprites: 800-863 and 944-1023; if the game itself shows something from there, it gets it back at once.

## Animations

`worldwide/animations.py` lays the films of `gba/films.xz` and Raigeki's pictures behind the original 16 MB, so the ROM has 32 MB (the game saves in SRAM, which that does not touch). The player is [gba/animations.h](../gba/animations.h), the same code as in 2004.

- The effect table is a copy of ours, so the 24 cards simply get another routine there. It asks `film_step` first and answers "call me again" until the film is over. No routine of the game is changed.
- The game's mixer has six channels and two rings of 704 samples at 0x03005314, left and right, played at 19997 a second. `mix_sound` follows at its end (0x0809452C) and adds the sound to what was just mixed. The 2004 sounds have 21024 a second and are converted when the ROM is made.
- Scroll of the field: 0x03004464. Step of the effect being carried out: 0x02017B20.
- Bell of Destruction is this game's name for Ring of Destruction. Bottomless Trap Hole does not exist here.

## How the computer decides on Field Spells

It first plays its battle through in thought. Only if it cannot win it tries 53 Spells from a list at 0x08175194, in order; twelve Field Spells are among them. Toon Kingdom stands before them now.

## Opponents' decks

- The campaign's list number goes to 0x0806909C, which puts the cards in; `make_deck` takes its place. All duels against the computer get their decks there.
- After that the game removes *every* copy of a card there are more of than allowed (0x08067B44), and fills up with random monsters. Its own opponents lose cards that way (Premature Burial). The bosses up to
  build 0.4 lost Pot of Greed, Raigeki and Monster Reborn; now `make_wwe.py` refuses such a deck, and `test_wwe.py` compares each boss's deck card by card.
- When Kycoo the Ghost Destroyer hits for the computer, the game asks the *player* which cards to remove, and Nobleman of Extermination does the same with its target. Since 0.24 the computer chooses itself (`kycoo`, `picks_set` in `hack/nameless.c`).
- 0x02015BEC holds how the computer plays (bit 0 smarter, 0x100 burning, 0x200 Exodia). Bosses did not set it, so the last opponent's stayed; now they always play the smarter way.

## Found

- The game's list of limited cards (0x23F6F4) forbids IDs that no card of this edition has, 0x76D to 0x778 among them: every copy was thrown out of the deck when a duel began. make_wwe.py allows them, since Dark Spirit of Malice is 0x76D.

| | 2004, Europe | Worldwide Edition | Proof |
|---|---|---|---|
| Cards | 1138 | 1086; 1014 names in both | counted |
| Card number -> ID | 0x08099A64, Konami's IDs | 0x08833C80, IDs of its own | effect table fits |
| Values, u32, same format | 0x08663A00 | 0x08832B84 | 759 of 759 shared monsters have the same ATK and DEF |
| Pictures, 72x80, 4320 bytes | 0x080BDC4C | 0x083964E4 (card 0) | looked at |
| Their palettes, 128 bytes | 0x0809A34C | 0x08810C04 (card 0) | looked at |
| Names | offsets | 64 bytes each; 0x08385524 and 0x0883663C-64 (card 0) | shown in the game |
| Texts | offsets | six tables of 1087 offsets from 0x08953AC0, 0x2000 apart; their bases: open | read |
| Effect table, 24 bytes, same columns | 0x08C4313C, 742 | 0x08232BF4, 425 | 353 of 361 shared cards use the same columns |
| Chain and triggers | 0x0201A660 | 0x02017740 | seen 268 times |
| Player, Life Points | 0x0201BFB0, +4 | 0x02018FE0, +4 | 8000 in a running duel |
| Zones, 0x98 and 0x94 each | 0x0201BFD0 | 0x0201900C | card shown in a running duel |
| From one player to the other | 0x13C4 | 0xD64 | second 8000 there |
| Queue a trigger | 0x0803203C | 0x080272BC | the same but for addresses |
| Raise an event | 0x0805A2E0 | 0x0804F328 | likeness 0.97 |
| Free in the ROM | 3.6 MB | 4.3 MB at 0x08BB422D; another 16 MB by making it larger | counted |

`worldwide/map_engine.py` finds counterparts: 919 routines well matched. Of the 255 places in the game's code that our work uses, 90 are found exactly, for 48 the routine is known, 117 have to be found by hand.

Test: Crimson Avenger's name, values, picture and palette written over Armored Lizard, put into the first zone of a running duel: field line and card view show it rightly (PASS; its text was not moved).

## Duel mats and card backs (0.22)

25 mats (the game's own, nine boss fields, fifteen of `looks.toml`) and 21 backs (the game's own, five colours by rank, the Pharaoh's Gold, fourteen with a picture of their own). What brings each one is a feat the save already knows, so older saves have at once what they earned: a Card Master's victory, a God quest, the Pharaoh's Challenge, the themed duelists, a Grand Championship, the Champion's Ladder.

- Pictures: `looks/draw.py` draws all of them itself (32x32 for a mat, 19x27 for a back) and is not needed for the build. `looks.py` lays them at 0xDA0000, the form is in `hack/looks.h`.
- The game keeps five views of a card's back, sixteen tiles each: upright, two while it turns, lying (0x9AF6D4), and the deck's (448 tiles further). `looks.py` puts the picture into the outline of each view. `colour_backs()` in `hack/pictures.c` swaps the tiles in each frame, on the field (0x06004E00, 0x06008600) and in the hand (0x06010800), only where the game's own lie, byte for byte. White, two greys and black of the 16 colours stay: other things on the screen use them.
- The save: `Block.mat` is 64 + the place in `looks.toml`, `Block.back` 7 + the place. New ones only at the end.
- The two pages show a sample beside the list, drawn on a layer behind it (`sample()` in `hack/city.c`), also of what is not earned yet, with the way to it below. Bosses not beaten stay "? ? ?".
- Tests: `test_looks.py`.

## The Nameless Duelist (0.23)

`rival.toml` holds everything about him; `hack/rival.c` runs him. After five duels since he was last met, choosing something on the map that is not a duel (a shop, the deck, ...)
brings him instead, in one of five streets of the city (`$b()` in `speech`: backgrounds of the game itself). Five stages with warriors, equip cards, cards that destroy Spells and Traps and
cards that draw; each has its own words, portrait and DP (decks and cards: next section but one). A stage that is lost comes again; afterwards he returns for DP. He needs a deck of 40 cards and waits while a reward is open.

- State: `rival_at` (duels at the last meeting) and `rival` in `More` (`hack/events.h`), in space of the save that was always zero, so older saves go on.
- Portraits: `portraits/draw.py` makes 160x96 pictures from the drawings; `portraits.py` lays a longer table of people. The card in his hand is taken from a portrait in the player's own ROM
  when the game is built: no picture of the original is in this repository.
- The computer's list of equips (0x1751FE) had only the first cards: Snatch Steal, United We Stand, Mage Power, Lightning Blade and Megamorph are added (`try_equip`; Megamorph only while it is behind).
  Dust Tornado is used by every computer opponent now (`tornado` in `hack/mai.c`).

## The element of an attack (0.23)

Every attack, direct or on a monster, of both sides, hits with the attribute of the monster that attacks. `elements.py` draws six films of 44 frames and mixes their sounds, all from nothing;
`elements.xz` holds them in the format of `gba/films.py`, laid at 0x1A16000. `hack/elements.c` shows them with the engine of the card animations. Gods, whose attribute is Divine, hit with light.

- The scene with the two large cards: 0x08070778 lays it out (r0 = the player's card, r1 = the computer's; left is always the player), 0x08070B48 is one step of it (r0, r1 = the ATK or DEF shown,
  not the cards; r2 = flags). Whose attack it is: bit 15 of 0x020182C0. State: 0x020182AC (3 = the cards are there), 0x020182AD (1 numbers, 2 shaking, 3 the loser goes, 4 a moment), counter 0x020182AF.
- The film begins 8 counts before the cards shake, so that both hit together; the shaking goes on until it is over. If nothing happens to anyone (r2 = 0) the scene waits for it. B ends it, L hurries it.
- The step writes the place of the shaking card (an affine layer) straight to the hardware: our drawing has to wait until after it, or the card tears.

## The Nameless Duelist's five decks and fifteen cards (0.24)

At each meeting `rival_meets` draws one of the five decks of `rival.toml`, each with the same chance, whatever the stage; it is kept in the save (`rival_deck`). Every victory gives three different cards of `pool`, first
those the player has the fewest of (`rival_gives`). His decks are played exactly as listed, also with two Swords of Revealing Light and two Slate Warriors: the game's check of the limits (0x08067B44) is left out for him only.
Jinzo is there once, not twice, in Mechanical Assault, which makes it 40 cards. Bell of Destruction is this game's name for Ring of Destruction. Dark Energy in Arcane Dominion fits only Fiends, and that deck has none.

The cards are in `hack/nameless.c`. The two Luster Dragons are Normal Monsters. The pictures (`cards/art/nameless/`) are not in this repository; without them the build draws a simple sign for each card. Where the cards differ from the real ones:

- Spirit Reaper: the first battle of each turn that would destroy it does not, the second one does (the player's wish). A targeting effect is carried out first, then the Reaper is destroyed.
- Reflect Bounder: the damage comes right after the battle, not before it.
- D.D. Warrior Lady: the two monsters are removed from play after the battle, from the Graveyard if they are there already.
- Cave Dragon cannot be Set either while there is another monster.
- Black Luster Soldier - Envoy of the Beginning cannot be brought back from the Graveyard at all. Kycoo stops its Summon, as in the real game.
- Twin-Headed Behemoth comes back once per duel and player, not once for each copy.
- The computer had never played Dark Magic Curtain and Nobleman of Extermination by itself; now it does (`nameless_spell`).

Seven more people wait in `portraits.py` (`seven_dark`, `_earth`, `_light`, `_water`, `_wind`, `_fire`, `_leader`), drawn small from the player's own characters by `portraits/draw.py --seven`. Nobody in the game uses them yet: their decks are still to come.

Full run of 0.23: 496 parts, 2892 checks passed, 5 failed: three parts read their result before the new, longer attack scene was over (`test_animations.py`, `test_toons.py`); they wait longer now and pass.

Full run of 0.25: 540 parts, 3196 checks passed, 2 failed, both in `test_nameless.py`: the test pressed "right" before D.D. Warrior Lady's question had slid in, and closed the Axe of Despair's message without choosing a monster. It waits and chooses now; both cards do what they should. The game did not have to be changed.

## Summons that vanished (fixed in 0.26)

Reported by a player: with Rush Recklessly in the hand, the Tributes of a Convergence Summon were paid and the monster never came, whatever was answered.

- The Tribute sets the flag "somebody may answer". The idle routine (0x4F3D8) then opens the window for answers (0x4ECC4), which clears the bits of the running menu action at 0x4EE1E. Everything the action still had to do was lost. The triggers of Tributed monsters (0x28CF4, Sangan) did the same.
- `cv->paid` is set when a cost is paid. Until the action has ended, `idle` and `triggers` (`hack/converge.c`) hold both routines back; they run as soon as the monster is there. The sequences of the computer (`cv->computer`) are held the same way.
- Affected: Convergence Summons, the three Gods, Red-Eyes Darkness Dragon and Darkness Metal Dragon, the Envoy, Cyber Dragon, Kaiser Sea Horse as two Tributes. `test_answers.py` tries each with Rush Recklessly in the hand and Set, used and not used.

## The Vagabonds (0.25)

Seven duelists of the player's own making (`worldwide/vagabonds.toml`, `hack/vagabonds.c`, `test_vagabonds.py`): Kai, Blaze, Zephyr, Noctis, Sol and Rocco, one for each attribute, and Ryker, who leads them and appears once all six were beaten.

- They stand on the game's own map. Each place has a list of kinds at MAP + 0xABA + 8 x place (MAP = 0x0201F8B0; 1 a duelist, 2 a passer-by, 3 and 4 special encounters). The third row is free on ordinary days: `places_filled` puts kind 5 there and lights the third star. `place_name`, `place_record` and `place_faces` answer for that row; everything else about it the game draws by itself. On a day of a special encounter whoever would stand at that place is away.
- Each day the seven are at seven different places, worked out from the date: nothing of it is saved. Victories and defeats are in the third save block (`won`, `lost` in `events.h`).
- 500 DP for the first victory over each, 200 for every other one. Seven titles and six feats belong to them. The feats are numbers 33 to 38: the first 32 filled their word in the save, so a second one follows (`feats_2`).
- Every victory also gives three different cards of the deck just beaten (`three_of` in `hack/rival.c`, shared with the Nameless Duelist): first those the player has the fewest of. They are owed in the same store as the victory, so switching off loses nothing. The catalogue names the Vagabonds as a source of each of these cards. New after 0.25.
- The faces for the map are made out of the portraits when the game is built (`portraits.py`, `face`).
- Ryker's deck is the player's own list. Like the Nameless Duelist he need not keep to the limits (three Slate Warriors).
- The code may now be up to 0x40000 bytes long.

## Result of the full test of 0.26

550 parts, 3345 checks, none failed.

## The Elemental HEROes (0.27)

29 cards from the player's own document (numbers 1212 to 1240, `heroes` in `worldwide/convergence.toml`, `hack/heroes.c`, `test_heroes.py`): 12 monsters, 6 Spells, 1 Trap, 10 Fusion Monsters. Their IDs are 0x698 to 0x6B4, a gap of the game's own numbers, because those from 0x700 on are used up. The table of the effects is therefore sorted anew.

- **Three ways to a Fusion.** Polymerization (field and hand), a Convergence Summon (exactly the named HEROes, face-up on the own field, under its usual limit of one a turn) and Miracle Fusion (field and Graveyard, out of play). The game's routine for Polymerization takes three materials at most: Electrum's fourth goes ahead of them.
- **Differences from the real cards.** ATK and DEF are multiples of 100. Rampart Blaster: once a turn, in Defense Position, damage of half its ATK, in place of an attack out of Defense Position. Thunder Giant, Wild Wingman and Tempest act in the own Main Phase only. Woodsman acts at the beginning of the own turn, before the player can move. Tempest protects one monster for as long as it is there. Winged Kuriboh works when it is destroyed on the field: the battle in which it falls still hurts.
- **Skyscraper** adds its 1000 only while a battle is worked out. The computer turns a weaker HERO into Defense Position before it thinks of attacks, so for it the card mostly helps HEROes Summoned in the same turn.
- **Frames.** Only the Convergence Monsters (1087 to 1128) are black and crimson in the large card view (`frame_view` and the others in `hack/stubs.s`). Until 0.26 Cyber Twin Dragon and Cyber End Dragon were too, though they are ordinary Fusion Monsters.
- **The field after a battle.** The game keeps the number of the background in four bits: 16 (Dark Sanctuary) came back as 0 and 17 (Skyscraper) as 1. `background` in `hack/wwe.c` asks the card itself now. In 0.26 Dark Sanctuary still loses its background after the first battle.
- **Koyo Hibiki** (the player's own choice of name and picture) is number 8 of `worldwide/vagabonds.toml`, though no Vagabond: no titles or feats of theirs. He comes once the player has Convergence Summoned five times (`C_CONVERGED`, the last free counter of the save; older saves begin at 0), says so once (`hero_told`) and stays. Every victory is a pack of five different cards of his whole deck, Fusion Monsters included, first those never owned.
- Electrum is made with Bubbleman, as on the player's own card; their document says Sparkman, and that this was still to be checked.
- His deck: the document's list has 39 cards, not 40 (its Spells add up to 14, not 15). A third E - Emergency Call fills it.
- Pictures: `cards/art/heroes/` and `worldwide/portraits/own/` are not in the repository. Without them the cards show a sign made from their letters, and he a shape with a question mark.

## Result of the full test of 0.27

586 parts, 3535 checks, none failed. `test_progress.py` counted the collection by hand only up to card 1211 at first; it knows the HEROes (to 1240) now.

# Starter deck "Verdant Dominion"

## How the game starts a campaign

There is no fixed starter deck. The routine at `0x080805D4` runs once, after "new game" has cleared the save, and **draws three
decks of 40 cards at random**; every card in them is owned, 120 in all. So there is no original list to keep; what is
kept is the routine itself.

At its end (`0x0808074C`) ours takes the cards of the first deck out of the trunk again and puts in the list of
`cards/starter_decks.toml`. Decks 2 and 3 have lists of their own since 0.16.0 ([report](WCT2004_THREE_ELEMENTAL_STARTER_DECKS_REPORT.md)); running campaigns stay as they are.

**Restore point:** delete `cards/starter_decks.toml` and run `make_patch.py`: three random decks again. The version before is
commit `9c10c5b`.

## The list

40 cards and 1 in the Fusion Deck. All exist under these names; nothing was swapped. "Limit" is what the game's limitation
list allows. ATK and DEF are those of the current balance, not changed for this.

| Card | Copies | Number | Konami ID | Limit | Attribute | Level | ATK / DEF |
|---|---|---|---|---|---|---|---|
| Goblin Attack Force | 2 | 964 | 1419 | 3 | EARTH | 4 | 2300 / 0 |
| Giant Rat | 3 | 809 | 1333 | 3 | EARTH | 4 | 1400 / 1400 |
| Sword Arm of Dragon | 2 | 11 | 0FB1 | 3 | EARTH | 6 | 2300 / 2400 |
| Trakadon | 2 | 554 | 11E0 | 3 | EARTH | 3 | 1600 / 800 |
| Jirai Gumo | 2 | 356 | 1115 | 3 | EARTH | 4 | 2200 / 100 |
| Big Shield Gardna | 2 | 706 | 129C | 3 | EARTH | 4 | 100 / 2600 |
| Giant Soldier of Stone | 2 | 74 | 0FF0 | 3 | EARTH | 3 | 1300 / 2000 |
| Moss Golem | 2 | 55 | 0FDD | 3 | EARTH | 4 | 1500 / 2000 |
| Stone D. | 1 | 413 | 1150 | 3 | EARTH | 7 | 2400 / 2300 |
| Arsenal Bug | 1 | 903 | 13A9 | 3 | EARTH | 3 | 2000 / 2000 |
| Gamma The Magnet Warrior | 1 | 721 | 12B8 | 3 | EARTH | 4 | 1500 / 1800 |
| Prevent Rat | 1 | 250 | 10A5 | 3 | EARTH | 4 | 500 / 2000 |
| Earthbound Spirit | 1 | 1005 | 146A | 3 | EARTH | 4 | 500 / 2000 |
| Wasteland | 2 | 320 | 10F1 | 3 | - | - | - |
| Axe of Despair | 2 | 296 | 10D6 | 3 | - | - | - |
| Rush Recklessly | 2 | 799 | 1329 | 3 | - | - | - |
| Raigeki | 1 | 326 | 10F7 | 1 | - | - | - |
| Dark Hole | 1 | 325 | 10F6 | 1 | - | - | - |
| Monster Reborn | 1 | 741 | 12EA | 1 | - | - | - |
| Pot of Greed | 1 | 743 | 12EC | 1 | - | - | - |
| Heavy Storm | 1 | 785 | 131B | 1 | - | - | - |
| Mirror Force | 1 | 781 | 1317 | 1 | - | - | - |
| Torrential Tribute | 1 | 941 | 13FA | 3 | - | - | - |
| Trap Hole | 2 | 735 | 12E4 | 3 | - | - | - |
| Widespread Ruin | 2 | 655 | 1254 | 3 | - | - | - |
| Magic Cylinder | 1 | 946 | 1404 | 1 | - | - | - |
| Ancient Verdant Dragon | 1 | 473 | 118D | 3 | EARTH | 8 | 2500 / 2800 |

## Tests (emulator, European ROM with the 0.15.0 patch)

| Check | Result |
|---|---|
| New game from an empty save: deck 1 is this list, 41 cards | PASS |
| Decks 2 and 3 the same bytes as without the change; the trunk holds exactly the three decks (121 cards) | PASS |
| The game's own deck check accepts it | PASS |
| Saved, loaded and played in campaign duels against opponents 1 to 3 | PASS |
| Convergence Summon in such a duel: Jirai Gumo and Big Shield Gardna for Ancient Verdant Dragon | PASS |
| Its list shows EARTH monsters of Level 4 or lower; Goblin Attack Force comes from the Deck (32 to 31 cards) | PASS |
| With one other EARTH monster it has 3000 ATK | PASS |
| On a phone | NOT TESTED |

The deck opens with Raigeki, Dark Hole, Monster Reborn, Pot of Greed, Heavy Storm, Mirror Force and Magic Cylinder, and is
clearly stronger than the random decks were. The first opponents will be easier.

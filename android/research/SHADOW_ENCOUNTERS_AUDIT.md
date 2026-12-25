# Shadow Encounters: technical audit and plan

**Status: built in 0.18.0 except Pegasus, see [shadow-encounters.md](shadow-encounters.md).** This is the audit made before, against 0.16.0 (not 0.12.0). [Seen] = tried in the emulator,
[Read] = found in the code, [Open] = needs a prototype.

## Result

**It can be done.** Nothing found rules it out. Most parts exist already. Four things need a decision, see the end.

| Subsystem | Class |
|---|---|
| Counting wins | Reusable: the campaign's own win records |
| Save data | Small extension: a block of our own, as for the Championship |
| Boss decks beside the normal ones | Small extension: the Championship already swaps decks this way |
| Field Spell active from the start | Small extension, prototype works [Seen] |
| Own picture for the field | Reusable: our custom fields, chosen by the boss instead of the player |
| Boss pack with a guaranteed card | Small extension [Read]; [Open] with our own list on the game's pack screen |
| Convergence cards only from bosses | Small extension, but several routes to close |
| Announcement | New code: a text screen like our Deck Recipes; portrait [Open] |
| Pending boss blocks ordinary duels | New code at the opponent selection |
| Boss Convergence Summons itself | New code, uncertain: the computer never does this today |

## Campaign and counting

* Records per opponent: total, wins, losses, draws, one byte each, at save +0x1412. Written at `0x0808A0A0`, called from `0x08034146`. A loss or draw never adds a win [Seen].
* Opponents and packs unlock from these records, nothing else [Read]. **A boss win must not get into them**, or it would unlock opponents. The Championship already does this.
* **Plan:** store only "wins when the last boss was beaten". Pending when wins now minus that number is 4 or more. No second counter can get out of step.
  A record stops at 255 wins per opponent; the count must allow for that.
* **Existing saves:** start from the wins they have, so nobody gets several bosses at once.

## Save data

The save is 32 KB. Used: campaign to +0x14AF, Championship +0x2000 and +0x2100, field and card back +0x2200 and +0x2300, recipes +0x2400 to +0x47FF.
**+0x4800 to +0x7FFF is free**, 14 KB. Needed: 64 bytes, twice, written in turn, with a checksum:

wins at the last boss, boss order position, bosses beaten, first reward owed or given, repeat reward owed, checksum of the campaign save after the cards.

* A duel left or a crash changes nothing: the boss stays pending. There is nothing to gain by resetting.
* Beaten and "reward owed" are written together, "given" with the cards. The Championship's reward was tested this way with the power cut after every write.

## Field Spell at the start

Tried by writing the card into the opponent's field place before the first turn [Seen]:

| Check | Result |
|---|---|
| Works at once: Mountain, Blue-Eyes White Dragon 3200 | PASS |
| Player plays another Field Spell: the boss's goes to the boss's Graveyard | PASS |
| Player destroys it with Mystical Space Typhoon | PASS |
| Four whole duels with the field there from the start (Weevil with Forest, Mako with Umi) | PASS, no freeze |
| Mako replaced it with the A Legendary Ocean of his own deck | seen twice |
| With our real code instead of the test tool, saved and loaded | NOT TESTED |

**Field Spells help both sides.** In the test the player's own Dragon got the bonus. A player with a WATER deck profits from Mako's ocean. That is the normal rule; a one-sided field would be a new effect.

| Boss | Existing Field Spell (card number / Konami ID) | Fits? |
|---|---|---|
| Rare Hunter | Chorus of Sanctuary (793 / 1323): +500 DEF in Defense Position | Good for stalling; no card advantage |
| Weevil | Forest (319 / 10F0): Insects, Beasts, Plants +200 | Yes |
| Mako | A Legendary Ocean (1078 / 150B) | Yes |
| Kaiba | Mountain (321 / 10F2): Dragons +200 | Yes |
| Pegasus | none: Toon World (722 / 12BE) is not a Field Spell | Needs a new card in a replaced place |
| Yami Marik | Mystic Plasma Zone (830 / 1349): DARK +500 | Yes |

Recommended: use the existing cards under their real names and give the *place* the new name, for example "Sunken Ocean", in the announcement.

## Bosses and cards

All six can be started directly, whatever is unlocked [Seen for all 28 opponents]. Main cards that exist (card number / Konami ID):

| Boss | Cards |
|---|---|
| Rare Hunter (16) | Exodia 21/0FBB and limbs 17-20/0FB7-0FBA, Gravity Bind 953/140E, Swords of Revealing Light 337/1102, Messenger of Peace 831/134A, Sangan 48/0FD6, Witch of the Black Forest 558/11E4 |
| Weevil (8) | Empress Mantis 986/1453, Insect Barrier 733/12E0, Flying Kamakiri #1 821/133F, Kuwagata Alpha 466/1186, Jirai Gumo 356/1115, Great Moth 57/0FDF |
| Mako (10) | The Legendary Fisherman 917/13CD, Tornado Wall 938/13F7, Mother Grizzly 820/133E, Kairyu-Shin 73/0FEF, Amphibian Beast 916/13CA, Torrential Tribute 941/13FA |
| Kaiba (22) | Blue-Eyes White Dragon 1/0FA7, Blue-Eyes Ultimate Dragon 369/1122, Luster Dragon 1068/14E5, Spear Dragon 1058/14D6, Stamping Destruction 1065/14E1, Dragon's Rage 1066/14E3 |
| Pegasus (14) | Toon World 722/12BE, Blue-Eyes Toon Dragon 710/12A5, Toon Summoned Skull 689/127F, Manga Ryu-Ran 687/127D, Toon Mermaid 688/127E, Relinquished 690/1281, Thousand-Eyes Restrict 693/1284 |
| Yami Marik (26) | Newdoria 1112/156C, Nightmare Wheel 1042/14B2, Just Desserts 763/1301, Ookazi 335/1100 |

**Not in this game:** Insect Queen, Pinch Hopper, Kaiser Glider, Viser Des, Bowganian, Drillago, Dark Jeroid, Melchid. Full lists follow before each boss is built.
Whether the computer uses every one of these cards well has to be tested per deck.

## Where Convergence cards come from today

| Route | Today | To close it |
|---|---|---|
| Packs 1-19, fixed lists | **All six Sovereigns are in them**: Crimson Flame Emperor in 1, Ancient Verdant Dragon in 2, Celestial Radiance in 4 and 18, Tidal and Tempest Sky Sovereign in 13, Abyssal Overlord in 14. Packs 1-4 are open from the start | Take them out of the lists |
| Packs 20-24, no list | Put together from all cards: Spells, Traps, effect monsters, all monsters, and any card | Leave our cards out; two places in the code |
| Championship reward | an ordinary pack | closed by the two above |
| **Starter decks** | **each contains a Sovereign** | see decision 1 |
| New game | random decks are replaced by ours; the draw behind it [Open] | check |
| Trading by cable | one card for one card | cannot create a card; leave |
| Cards already owned | stay | never taken away |

The 20 Fusion Monsters proposed as places for the Type bosses are in packs 1-4, 11, 12, 14 and 16. The same step takes care of them.
Unlocking opponents 6-10 asks for half of packs 1-5; with fewer cards in a list that gets very slightly easier.

## Boss pack

The pack routine `0x0807C398` gets a pack number and fills in five cards. For a boss we fill them in ourselves [Read]:

* **First win:** card 1 is always a Convergence monster of this boss, the other four from the boss's theme.
* **Repeat:** five from the theme, with a chance for a Convergence monster. Suggested: 1 in 3, one not yet owned first.

**Too few Convergence cards today:** only six exist, none an Insect or a Spellcaster. Weevil and Pegasus have no fitting reward until the Type Convergence bosses are in.

## Risks

| Risk | Answer |
|---|---|
| **A beginner cannot beat the boss and is locked out of the campaign** | the specification forbids skipping. Suggestion: after three losses ordinary duels open again, the boss stays pending |
| A boss win counts for the campaign, or the fourth win triggers twice | nothing is written to the records; pending is worked out, not stored |
| Reward twice or not at all | as in the Championship, tested with a cut after every write |
| The first boss comes after four wins, against a starter deck | start with a milder boss deck; measure it in duels |
| Championship and boss mixed up | only one mode at a time; the other systems stay untouched |

## Plan

| Phase | Content |
|---|---|
| 1 | Type Convergence bosses, at least one per Shadow Encounter boss, so that there is something to win |
| 2 | Save block, count, pending boss, plain announcement, **one boss: Rare Hunter**, own deck, field active from the start |
| 3 | Reward pack; close the other routes. Both together, so that the cards are never out of reach |
| 4 | Weevil, Mako, Kaiba, Yami Marik; Pegasus with his new Field Spell last |
| 5 | Rematches, nicer announcement with portrait |
| 6 | Optional: the computer Convergence Summons |

Order: Rare Hunter, Weevil, Mako, Pegasus, Kaiba, Yami Marik, then again from the start. It stands in one file, as do the number of wins (4), decks, fields and packs.

## Decisions needed

1. The starter decks each contain a Sovereign. Keep them as the one exception (recommended: they are the decks' whole point), or take them out?
2. Three losses open the ordinary duels again: yes, or strictly locked?
3. Existing Field Spells that help both players, or new ones for the boss alone?
4. Pegasus: which card may be replaced for Toon Kingdom? A proposal follows with his deck.

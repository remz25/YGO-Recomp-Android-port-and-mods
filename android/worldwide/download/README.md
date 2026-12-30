# Yu-Gi-Oh! Battle City Worldwide Edition 0.26

A free, fan-made expansion of *Yu-Gi-Oh! Worldwide Edition: Stairway to the Destined Duel* (GBA, USA).

**The game itself is not included.** You need your own copy of the original, and this patch turns it into the expanded version.

## Download
**[Download Battle-City-Worldwide-Edition-0.26.xdelta](https://github.com/remz25/YGO-Recomp-Android-port-and-mods/raw/android-port/android/worldwide/download/Battle-City-Worldwide-Edition-0.26.xdelta)** (3 MB)

## How to play
1. Open any program that applies `.xdelta` patches (xdelta3, Delta Patcher, or a ROM patcher that runs in the browser).
2. Choose your original `.gba` file. Its SHA-1 must be `53d4ae06d1b605f8925c53d6c585478d73ff55c0`.
3. Choose the patch, save the result as a new `.gba` file, and open that in an emulator.

The result has SHA-1 `d5389ef1b9ce220e9a5d0a4359df5ee7b1f5ec4c`. In the game, press SELECT on the map to find everything new.

## Updating without losing your save
Your progress is not in the game file. The emulator keeps it in a file of its own, usually ending in `.sav`, and a new version carries on with it.

1. Save inside the game, then close the emulator.
2. Copy your `.sav` file somewhere safe.
3. Apply the new patch to your **original** game, not to the version you already patched.
4. Give the new `.gba` file exactly the same name as your old one and put it in the same folder, in place of the old one.
5. Open it and choose **Continue**.

You can also keep the new name and rename the save to match: `Battle City 0.26.gba` needs `Battle City 0.26.sav`.

- **The game starts as if new?** The names don't match. Your save is still there: close the emulator and rename it.
- **Don't use save states** (the emulator's own quick save and load) from an older version. They can crash or bring back old data.
- **Don't go back:** a save from a newer version should not be loaded in an older one.

## Fixed in 0.26
- Convergence Summons, the God Cards and some other summons could take your Tributes and then not bring the monster, if you held a card you could respond with, such as Rush Recklessly. The monster now arrives first, and then the game asks whether you want to respond. Thank you to the player who reported it.

## What's in it
- An opening of its own: a thank-you to Kazuki Takahashi, then a new title screen
- 125 new cards, among them 41 Convergence Monsters, Slifer, Obelisk, Ra, Cyber Dragon and the Monarchs
- A new way to summon: Convergence Summoning
- Nine Shadow bosses, nine themed duelists, three God Card quests, the Pharaoh's Challenge and a Grand Championship
- Seven Card Masters who notice what you play and call you out: Arkana, Kaiba, Joey, Mai, Pegasus, Yami Marik and Yami Bakura, each with cards of their own to win. Careful: Kaiba takes your Blue-Eyes White Dragons if you lose
- **New: the Vagabonds.** Seven duelists on the map, one for each Attribute and their leader Ryker, who only faces those who have beaten the other six. Every win gives you three cards from the deck you just beat
- **New: the Nameless Duelist.** He turns up every five duels when you talk to somebody who is no duelist, with one of five decks, and gives three of his cards when you win
- Battle City: 26 challenges, weekly events and tasks, ranks, merchants and Underground Duels
- 100 Duelist Levels, 26 titles, 38 feats
- A card catalogue with search, and 24 places for deck recipes
- New decks and smarter play for the campaign's duelists
- Animations for 24 key cards, and attacks that hit with the monster's Attribute: fire, water, wind, earth, light or dark
- 16 more duel mats and 15 more card backs to unlock

## Good to know
- This was called *Worldwide Edition Expanded* until 0.12.
- Tested in the emulator mGBA only. Real hardware, other emulators and trading between two consoles are untested. Added cards cannot be traded.
- Saves from 0.12 and later carry on in this version.

This is an unofficial fan project, not connected with or approved by Konami or the owners of Yu-Gi-Oh!. All names belong to their owners. Not for sale.

How it was made, and every test: [worldwide-edition.md](../../research/worldwide-edition.md).

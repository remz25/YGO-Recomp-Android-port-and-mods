# Shadow Encounters

Version 0.19.0. Audit and plan: [SHADOW_ENCOUNTERS_AUDIT.md](SHADOW_ENCOUNTERS_AUDIT.md). Code: `cards/shadow/`, all data in
`cards/shadow/shadow.toml`.

| Phase | State |
|---|---|
| Type Convergence bosses | in 0.17.0 |
| Count, waiting boss, announcement, own decks and fields | implemented, tested |
| Reward packs; no other route to Convergence Monsters | implemented, tested |
| Rare Hunter, Weevil, Mako, Kaiba, Yami Marik (0.18.0) | implemented, tested |
| Pegasus; Mai, Joey, Ishizu, Yami Yugi (0.19.0) | implemented, tested |
| Toon Kingdom in the place of Spiritual Energy Settle Machine (0.19.0) | implemented, tested |
| Rematches, portrait on the announcement | implemented, tested |
| The computer Convergence Summons | not started (optional) |

## Rules

* After 4 ordinary campaign victories a boss waits. Losses, boss duels, rematches and the Championship do not count. The count starts with this
  version: victories from before do not bring a boss at once.
* The boss is announced right after the fourth victory's pack, and from then on whenever the campaign is chosen. B leads to the main menu.
* Lost: they stay, and no new victories are needed. After 3 losses START on the announcement opens the ordinary opponents, while the boss waits.
* Order: Rare Hunter, Weevil, Mako, Pegasus, Mai, Joey, Kaiba, Ishizu, Yami Marik, Yami Yugi, then from the start. Whoever was never beaten comes first:
  with the first five beaten in 0.18.0, Pegasus is next.
* The Field Spell lies face-up on the boss's side from the moment the hands are dealt, once. It is the game's own card: it helps both players, can be
  destroyed or replaced, and does not come back by itself. Who starts is drawn as always.
* First victory: one of the boss's signature Convergence Monsters, unowned first, and four cards of the theme. Later victories: 1 time in 3 a
  Convergence Monster, unowned first. The cards are drawn with the victory and saved, so starting again changes nothing.
* A boss duel is not written into the campaign's records, so it unlocks no opponent.

| Boss (opponent) | Title | Place, Field Spell | Pack | First victory: one of | Later also |
|---|---|---|---|---|---|
| Rare Hunter (16) | Keeper of Forbidden Cards | Forbidden Archive, Chorus of Sanctuary | Forbidden Relics | Demon Lord of the Abyss, Archmage of the Eternal Circle, Abyssal Overlord | - |
| Weevil Underwood (8) | Insect Overlord | Great Insect Forest, Forest | Insect Dominion | Ultimate Hive Overlord | Worldroot, Eternal Overgrowth, King of the Primal Hunt |
| Mako Tsunami (10) | Emperor of the Deep | Sunken Ocean, A Legendary Ocean | Tidal Sovereignty | Tidal Sovereign, Abyssal Worldbreaker, Leviathan, Devourer of Seas, Abyssal Leviathan Emperor | - |
| Maximillion Pegasus (14) | Master of Illusions | Toon Kingdom, Toon Kingdom | Illusionist's Dominion | Archmage of the Eternal Circle | Demon Lord of the Abyss, Abyssal Overlord |
| Mai Valentine (11) | Queen of the Skies | Stormwing Heights, Rising Air Current | Heavenly Talons | Heaven's Tempest Phoenix, Tempest Sky Sovereign | Raijin, Storm Sovereign |
| Joey Wheeler (13) | Champion of the Arena | Hall of Champions, Sogen | Heart of a Champion | War God, Feral Tyrant, Supreme General, World Conqueror | Crimson Flame Emperor, King of the Primal Hunt |
| Seto Kaiba (22) | Ultimate Dragon Emperor | Dragon's Dominion, Mountain | Dragon Emperor | Draconic World Emperor, Ancient Verdant Dragon | Omega Machine Colossus, Raijin, Storm Sovereign |
| Ishizu Ishtar (20) | Keeper of Destiny | Temple of Dawn, Luminous Spark | Light of Destiny | Seraphic Judgement Sovereign, Celestial Radiance | Titan of the Shattered World |
| Yami Marik (26) | Shadow Incarnate | Realm of the Shadow, Mystic Plasma Zone | Shadow Sovereign | Undying Emperor of the Dead, Infernal Sun Dragon, Abyssal Overlord | Crimson Flame Emperor, Titan of the Shattered World, Serpent King, Ouroboros, Extinction Dragon Tyrant |
| Yami Yugi (28) | King of Games | The Pharaoh's Gate, Yami | Pharaoh's Legacy | Archmage of the Eternal Circle, Celestial Radiance, Abyssal Overlord | Draconic World Emperor, Supreme General, World Conqueror, Omega Machine Colossus, Demon Lord of the Abyss |

## Toon Kingdom

Field Spell, card no. 1079: *Increases the ATK and DEF of all Toon monsters by 500 points.* It counts for both players, like every Field Spell. Toons are Toon Mermaid,
Toon Summoned Skull, Manga Ryu-Ran, Blue-Eyes Toon Dragon and Toon Alligator (an ordinary monster that the game's own list of Toons leaves out; its
name decides here). The picture is our own drawing. Spiritual Energy Settle Machine is gone with its effect: copies in a collection, in decks and in packs are
Toon Kingdom now. Any player deck that held it holds a Field Spell instead.

**Protection: possible, not built.** That Toons are not destroyed by battle while Toon Kingdom lies there would use the place where Titan of the Shattered World
protects Rocks. Protection from card effects has no single place in the game; every effect that destroys would have to be changed. That Toon Kingdom also counts as
Toon World is possible too: one routine asks for it (`0x080183C8`), used in six places. Both change the rules, so they wait for a decision.
The computer does not know the card, so it never plays it from the hand; Pegasus has it on the field from the start and not in the deck.

## For approval: where this differs from the specification

| Specification | Here | Why |
|---|---|---|
| Fields with new names | the place has the new name and picture; the card is a Field Spell of the game | decided earlier |
| Pegasus between Mako and Kaiba | there; Mai and Joey follow him, Ishizu comes before Yami Marik, Yami Yugi is last | four bosses added at the user's wish, chosen for the Field Spells and Convergence Monsters that had no fitting boss |
| Toon Kingdom supports the Toons' protection | +500 ATK and DEF only | see above |
| Messenger of Peace, Insect Barrier, Dragon's Gunfire, Stamping Destruction | not in the bosses' decks; in the packs | the computer has no code to play them: 0 of 9 tries each |
| Nightmare Wheel, Dragon's Rage | not in the bosses' decks; in the packs | drawn 4 and 2 times in whole duels, never activated |
| Convergence Monsters only from bosses | also one in each starter deck | decided earlier |
| Support in the packs | 28 cards that exist already for each boss | no new cards were asked for |
| Type bosses by theme | all 26 Convergence Monsters are spread over ten packs, seven of them in more than one | each must be somewhere; five moved from Weevil, Rare Hunter and Kaiba to Mai, Joey and Ishizu |

Taken out of the ordinary packs: the 26 Convergence Monsters from the lists of packs 1-19 (the lists are shorter, nothing took their place) and from what
packs 20-24 draw from. Those already owned stay.

## How it works

`shadow.c` is a mode of the game's main loop, like the Championship. That a boss duel runs is not a flag but the mode itself, so nothing can be left over.

| Place | What |
|---|---|
| `0x08C42C18`, `0x08C42C2C` | the campaign's first and last step: a waiting boss comes in between |
| `0x0808A0A0`, `0x08074798`, `0x080855B4` | result, deck, new campaign; handed on to the Championship's code when it is no boss duel |
| `0x0807C444`, `0x0807C524` | packs 20-23 and 24: no Convergence Monsters |
| `0x08DA0000`, `0x08DA8000` | the module, the data |
| save memory `+0x4800`, `+0x4900` | the block of 64 bytes, two copies written in turn, with a checksum. The original leaves this part empty. Room for 16 bosses; blocks of 0.18.0 are read as they are |
| save memory `+0x4A00`, `+0x4B00` | the [Duelist Cup](duelist-cup.md) |

The reward is in the save as *owed* until opened, then *being given* with the number of copies owned before, then done. After a power cut the numbers show
whether the campaign's save already has the cards.

## Tests

`python3 cards/tests/shadow_encounters.py <rom> rules|reward|cuts|packs|new_game`, and play in the emulator by key presses. Nothing here was tried on a phone yet.

| Test | Result |
|---|---|
| 1, 2, 3 victories: nothing; the 4th: one boss, right after the pack | PASS |
| Loss and draw keep the boss; START only after 3 losses; ordinary duel then; boss still there | PASS |
| Save of 0.18.0 with its five bosses beaten: Pegasus is next | PASS |
| Three rounds of all bosses with 0 to 4 losses in between: order and count | PASS |
| Power off while a boss waits, in the duel, before the pack | PASS |
| Power cut at each write of the reward: every card exactly once | PASS; 130 cuts inside the game's own save were not judged, they can break it in the original too |
| Damaged newest copy; both copies lost; new campaign | PASS |
| All ten: deck, opponent, place, Field Spell there before the first turn, on the right side | PASS |
| Field Spell removed by Heavy Storm, by Mystical Space Typhoon, replaced by the player's; does not return | PASS |
| 600 first and 600 later rewards | PASS; 227 of the 600 later ones with a Convergence Monster |
| Lists of packs 1-19, draws from packs 1-24 (3,500 cards from pack 24) | PASS, no Convergence Monster |
| New campaign owns no Convergence Monster besides the starter decks' | PASS |
| Whole duels by key presses, 0.18.0 | PASS: 29 duels, none got stuck; two ran past the test's own limit |
| Whole duels against the five new bosses | PASS: 30 duels, none got stuck. The simple test player lost 29; one against Pegasus ran past the test's own limit |
| Pegasus plays Toon World, summons Toon Summoned Skull, Blue-Eyes Toon Dragon, Manga Ryu-Ran, Toon Mermaid and Relinquished's ritual | PASS |
| The computer plays Elegant Egotist, Mage Power, United We Stand, Solemn Wishes, and its Field Spell again when it is gone | PASS |
| Toon Kingdom (`cards/tests/toon_kingdom.py`): +500 for the five Toons on both sides, for nobody else; nothing face-down; the old card's effect gone | PASS |
| Rare Hunter completes Exodia | PASS, several times (turns 15 to 45) |
| Championship (draw, league, reward, decks), [Duelist Cup](duelist-cup.md), deck recipes, starter decks, campaign decks | PASS |
| 55 older tests of cards and Convergence | 53 PASS; the two random-play tests FAIL as in every version since 0.13 |
| On a phone | NOT TESTED |
| Difficulty for a person | NOT TESTED. A simple test player with a plain Level 4 deck lost most of the duels |

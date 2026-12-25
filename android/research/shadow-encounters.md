# Shadow Encounters

Version 0.18.0. Audit and plan: [SHADOW_ENCOUNTERS_AUDIT.md](SHADOW_ENCOUNTERS_AUDIT.md). Code: `cards/shadow/`, all data in
`cards/shadow/shadow.toml`.

| Phase | State |
|---|---|
| Type Convergence bosses | in 0.17.0 |
| Count, waiting boss, announcement, own decks and fields | implemented, tested |
| Reward packs; no other route to Convergence Monsters | implemented, tested |
| Rare Hunter, Weevil, Mako, Kaiba, Yami Marik | implemented, tested |
| Rematches, portrait on the announcement | implemented, tested |
| **Pegasus** | not built: Toon Kingdom needs the place of a card, for the user to choose |
| The computer Convergence Summons | not started (optional) |

## Rules

* After 4 ordinary campaign victories a boss waits. Losses, boss duels, rematches and the Championship do not count. The count starts with this
  version: victories from before do not bring a boss at once.
* The boss is announced right after the fourth victory's pack, and from then on whenever the campaign is chosen. B leads to the main menu.
* Lost: they stay, and no new victories are needed. After 3 losses START on the announcement opens the ordinary opponents, while the boss waits.
* Order: Rare Hunter, Weevil, Mako, Kaiba, Yami Marik, then from the start. A boss who is added later comes first, as they were never beaten.
* The Field Spell lies face-up on the boss's side from the moment the hands are dealt, once. It is the game's own card: it helps both players, can be
  destroyed or replaced, and does not come back by itself. Who starts is drawn as always.
* First victory: one of the boss's signature Convergence Monsters, unowned first, and four cards of the theme. Later victories: 1 time in 3 a
  Convergence Monster, unowned first. The cards are drawn with the victory and saved, so starting again changes nothing.
* A boss duel is not written into the campaign's records, so it unlocks no opponent.

| Boss (opponent) | Title | Place, Field Spell | Pack | First victory: one of | Later also |
|---|---|---|---|---|---|
| Rare Hunter (16) | Keeper of Forbidden Cards | Forbidden Archive, Chorus of Sanctuary | Forbidden Relics | Demon Lord of the Abyss, Archmage of the Eternal Circle, Abyssal Overlord | Seraphic Judgement Sovereign, Celestial Radiance |
| Weevil Underwood (8) | Insect Overlord | Great Insect Forest, Forest | Insect Dominion | Ultimate Hive Overlord | Worldroot, Eternal Overgrowth, King of the Primal Hunt, War God, Feral Tyrant, Tempest Sky Sovereign, Heaven's Tempest Phoenix |
| Mako Tsunami (10) | Emperor of the Deep | Sunken Ocean, A Legendary Ocean | Tidal Sovereignty | Tidal Sovereign, Abyssal Worldbreaker, Leviathan, Devourer of Seas, Abyssal Leviathan Emperor | - |
| Seto Kaiba (22) | Ultimate Dragon Emperor | Dragon's Dominion, Mountain | Dragon Emperor | Draconic World Emperor, Ancient Verdant Dragon | Omega Machine Colossus, Raijin, Storm Sovereign, Supreme General, World Conqueror |
| Yami Marik (26) | Shadow Incarnate | Realm of the Shadow, Mystic Plasma Zone | Shadow Sovereign | Undying Emperor of the Dead, Infernal Sun Dragon, Abyssal Overlord | Crimson Flame Emperor, Titan of the Shattered World, Serpent King, Ouroboros, Extinction Dragon Tyrant |

## For approval: where this differs from the specification

| Specification | Here | Why |
|---|---|---|
| Fields with new names | the place has the new name and picture; the card is a Field Spell of the game | decided earlier |
| Pegasus between Mako and Kaiba | left out for now | see above |
| Messenger of Peace, Insect Barrier, Dragon's Gunfire, Stamping Destruction | not in the bosses' decks; in the packs | the computer has no code to play them: 0 of 9 tries each |
| Nightmare Wheel, Dragon's Rage | not in the bosses' decks; in the packs | drawn 4 and 2 times in whole duels, never activated |
| Convergence Monsters only from bosses | also one in each starter deck | decided earlier |
| Support in the packs | 28 cards that exist already for each boss | no new cards were asked for |
| Type bosses by theme | all 26 Convergence Monsters are spread over five packs | each must be somewhere; some move when Pegasus comes |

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
| save memory `+0x4800`, `+0x4900` | the block of 64 bytes, two copies written in turn, with a checksum. The original leaves this part empty |

The reward is in the save as *owed* until opened, then *being given* with the number of copies owned before, then done. After a power cut the numbers show
whether the campaign's save already has the cards.

## Tests

`python3 cards/tests/shadow_encounters.py <rom> rules|reward|cuts|packs|new_game`, and play in the emulator by key presses. Nothing here was tried on a phone yet.

| Test | Result |
|---|---|
| 1, 2, 3 victories: nothing; the 4th: one boss, right after the pack | PASS |
| Loss and draw keep the boss; START only after 3 losses; ordinary duel then; boss still there | PASS |
| Three rounds of all bosses with 0 to 4 losses in between: order and count | PASS |
| Power off while a boss waits, in the duel, before the pack | PASS |
| Power cut at each write of the reward: every card exactly once | PASS; 130 cuts inside the game's own save were not judged, they can break it in the original too |
| Damaged newest copy; both copies lost; new campaign | PASS |
| All five: deck, opponent, place, Field Spell there before the first turn, on the right side | PASS |
| Field Spell removed by Heavy Storm, by Mystical Space Typhoon, replaced by the player's; does not return | PASS |
| 300 first and 300 later rewards | PASS; 116 of the 300 later ones with a Convergence Monster |
| Lists of packs 1-19, draws from packs 1-24 (3,500 cards from pack 24) | PASS, no Convergence Monster |
| New campaign owns no Convergence Monster besides the starter decks' | PASS |
| Whole duels by key presses, before and after the last deck changes | PASS: 29 duels, none got stuck; two ran past the test's own limit |
| Rare Hunter completes Exodia | PASS, several times (turns 15 to 45) |
| Championship (draw, league, reward, decks), deck recipes, starter decks, campaign decks | PASS |
| 55 older tests of cards and Convergence | 53 PASS; the two random-play tests FAIL as in every version since 0.13 |
| On a phone | NOT TESTED |
| Difficulty for a person | NOT TESTED. A simple test player with a plain Level 4 deck lost most of the duels |

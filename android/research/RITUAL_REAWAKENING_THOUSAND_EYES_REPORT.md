# Ritual Reawakening: Thousand-Eyes Cult, report

**Five Ritual support cards, a 40-card deck and its duelist are in the game and tested in an emulator.** Not tested: a phone.

## 1. The five cards

| Card | Kind | Card No. | Konami ID | Text |
|---|---|---|---|---|
| Ritual Calling | Spell | 766 | 0x1304 | Add 1 Ritual Monster from your Deck to your hand. |
| Sacrificial Offering | Spell | 638 | 0x1236 | Special Summon 1 Level 4 or lower monster from your Graveyard. |
| Forbidden Ritual Recovery | Spell | 636 | 0x1233 | Add 1 Ritual Magic Card from your Graveyard to your hand. |
| Thousand-Eyes Offering | **Field** Spell | 1055 | 0x14D1 | When you successfully Ritual Summon a monster, draw 1 card. |
| Graveyard Rebirth | Trap | 838 | 0x1351 | Shuffle exactly 5 cards from your Graveyard into your Deck, then draw 2 cards. |

## 2. Artwork

New pictures, made for these cards with an image generator from our own descriptions (purple, black, crimson, a little gold).
`cards/art/ritual_calling.png`, `sacrificial_offering.png`, `forbidden_ritual_recovery.png`, `thousand_eyes_offering.png`, `graveyard_rebirth.png`:
centre cut to 9:10, scaled to 72x80; `make_patch.py` reduces them to the game's 64 colours, as with all our cards. Checked on the game's card screen.

## 3. How the effects work

| Card | Built from |
|---|---|
| Ritual Calling | the game's Reinforcement of the Army, with a list of Ritual Monsters |
| Sacrificial Offering | Monster Reborn, with a list of your own monsters up to Level 4 that may be revived |
| Forbidden Ritual Recovery | The Warrior Returning Alive, with a list of Ritual Spells |
| Thousand-Eyes Offering | an ordinary Field Spell; the draw hangs on the only place in the game that performs a Ritual Summon, after the summon |
| Graveyard Rebirth | new code: five choices one after the other, back into the Deck, shuffle, draw two |

Code: `cards/systems/ritual.s`; effect table entries: `RITUAL` in `cards/make_patch.py`.

**The computer:** Ritual Calling, Forbidden Ritual Recovery, Sacrificial Offering and Thousand-Eyes Offering joined the cards it plays before attacking (`ai.s`). Graveyard Rebirth joined Jar of Greed and Backup Soldier, the Traps it turns over in its own main phase. It returns Ritual cards first, then monsters.

## 4. Decisions in the effects

* **Thousand-Eyes Offering does not draw from an empty Deck.** The draw is not optional on the card, so by the strict text you would lose the duel; that seemed unfair for a bonus.
* **Graveyard Rebirth and Fusion Monsters:** a Fusion Monster you choose counts as one of the five but goes back to the Fusion Deck, as with other cards of the game.
* If fewer than five cards are left when Graveyard Rebirth resolves, nothing is shuffled and nothing is drawn.
* Sacrificial Offering cannot revive a Ritual Monster that was never properly summoned; that is the game's own rule.

## 5. Slots

| New card | Replaces | Why this one |
|---|---|---|
| Ritual Calling | Last Day of Witch | removes only Spellcasters; no other card needs it |
| Sacrificial Offering | Eternal Rest | removes only equipped monsters |
| Forbidden Ritual Recovery | Warrior Elimination | removes only Warriors |
| Thousand-Eyes Offering | Array of Revealing Light | Field Spell that is hardly played; its old effect (two places in the code) is switched off |
| Graveyard Rebirth | Metal Detector | Trap against Continuous Traps for a turn |

None of the five is in any opponent's deck (original, campaign or Championship), in no other card's text or effect, and none is a condition for progress.
**What it means for a save you already have:** copies you own of the five old cards become the new cards.
The first two, Forbidden Ritual Recovery and Graveyard Rebirth keep the old cards' places in the booster packs. For **Thousand-Eyes Offering no pack was found**, so you may not be able to win one yourself.

## 6. The duelist: Pegasus, in the Championship only

Pegasus (No. 14) invented Relinquished in the story, and his campaign deck already has Relinquished, Senju and Sonic Bird. In the Championship he had no special deck so far.

**The campaign does not change:** there he keeps his Toon deck. To go back, delete the block "Pegasus: the Thousand-Eyes Cult" in `cards/championship.toml`.

## 7. The deck: 40 cards, exactly as requested

* **Monsters 17:** Relinquished x3, Sonic Bird x3, Senju of the Thousand Hands x3, Magician of Faith x2, Man-Eater Bug x2, Sangan, Witch of the Black Forest, Cyber Jar, Penguin Soldier
* **Spells 15:** Black Illusion Ritual x3, Pot of Greed, Graceful Charity, Monster Reborn, Raigeki, Dark Hole, Heavy Storm, Ritual Calling x2, Sacrificial Offering x2, Forbidden Ritual Recovery, Thousand-Eyes Offering
* **Traps 8:** Mirror Force, Call Of The Haunted, Torrential Tribute, Ring of Destruction, Trap Hole x2, Graveyard Rebirth x2

All cards exist, and **the deck is legal for a player too**: the game keeps its copy limit for each card in the save (+0x806 + card number); all 26 different cards are within it.

## 8. Tests

In an emulator, with the patched ROM. "Computer" = played by it alone.

| Test | Result |
|---|---|
| Ritual Calling: finds Relinquished; list has Ritual Monsters only; no Ritual Monster in the Deck: cannot be activated; with seven cards in the hand | PASS |
| Sacrificial Offering: revives a small monster; Level 5+ only: cannot be activated; full field: cannot be activated; the other Graveyard is left alone | PASS |
| Forbidden Ritual Recovery: takes a Ritual Spell only; none there: cannot be activated | PASS |
| Thousand-Eyes Offering: exactly one card after a Ritual Summon; none without it, with the opponent's copy, after a Normal Summon or Monster Reborn; with 1 and 0 cards in the Deck | PASS |
| Graveyard Rebirth: 4 cards: cannot be activated; 5 and 7 cards: five back, two drawn; Fusion Monster back to the Fusion Deck | PASS |
| Computer: each of the five cards, then a whole turn with Ritual, Offering's draw and Relinquished taking Blue-Eyes White Dragon | PASS |
| Computer: does not play the cards without a target | PASS |
| Card pictures, names, texts | PASS |
| Championship decks built by the game: 24 changed decks; campaign decks the same | PASS |
| 12 real duels of the cult deck against a script player | computer won 9, lost 3; none hung |
| Older duel tests, including Convergence Summoning | 53 of 53 PASS, same results as before the Ritual cards |
| An activation of Graveyard Rebirth that is negated; the player turning it over in the computer's turn | NOT TESTED |
| A Championship match against Pegasus from start to end; other languages; phone | NOT TESTED |

**In the 12 duels** Relinquished came out in 10. Played by the computer in duels where drawn: Ritual Calling 9 of 10, Sacrificial Offering 5 of 6, Forbidden Ritual Recovery 3 of 6, Graveyard Rebirth 9 of 9 (set). Thousand-Eyes Offering was drawn in 8 and was never left in the hand at the end.
Against the same normal player the campaign Pegasus won 2 of 8, the cult deck 6 of 8.
For these duels Pegasus was given the deck in a campaign duel of a test ROM; that ROM is not part of the project.

## 9. Known limits

* The computer often keeps spare copies of Relinquished and Black Illusion Ritual, because it wants something to offer.
* After a Ritual with monsters from its hand, one empty place stays in the computer's hand. The original game does this too.
* The names and texts of the five cards are English in all languages, like our other cards.
* The script player is simple. How strong the deck is against you only you can tell.

## 10. Commit

One commit of its own, "Ritual Reawakening: five Ritual cards and the Thousand-Eyes Cult", after the campaign decks (0.13.0).

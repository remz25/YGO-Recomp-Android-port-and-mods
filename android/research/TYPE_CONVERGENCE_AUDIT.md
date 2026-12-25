# Type Convergence bosses: audit

**Status: audit from before the work. All decisions were approved; what was built and tested is in [TYPE_CONVERGENCE_BOSSES.md](TYPE_CONVERGENCE_BOSSES.md).**

## What was checked

| Question | Answer |
|---|---|
| Types | The game has exactly the 20 Types of the proposal, numbered 1 to 20 in the card word (bits 20-24): Dragon, Zombie, Fiend, Pyro, Sea Serpent, Rock, Machine, Fish, Dinosaur, Insect, Beast, Beast-Warrior, Plant, Aqua, Warrior, Winged Beast, Fairy, Spellcaster, Thunder, Reptile |
| Level 10, ATK 3300, DEF 3500 | fit the card data (Level up to 15, ATK and DEF up to 5110) |
| Two materials of one Type | small extension: `materials_match` in `convergence.s` compares Attributes; Types stand in the same word |
| Once per turn, shared | works by itself: one counter for all Convergence Summons |
| Places | a boss must replace a Fusion Monster. 55 exist; 6 are our Sovereigns, 10 are in decks, **39 are free**. 20 bosses leave 19; the 15 cards of the Two-Material Collection would leave 4 |
| Existing saves | who owns a replaced Fusion Monster owns the boss afterwards. The same happened with the Sovereigns |
| Computer | never Convergence Summons, so bosses help the player only |

## Materials in the game

Monsters of Level 4 or lower that are no Fusion or Ritual Monsters:

Aqua 63, Beast 43, Beast-Warrior 14, Dinosaur 12, Dragon 15, Fairy 31, Fiend 71, Fish 12, Insect 38, Machine 31, Plant 20, Pyro 13, Reptile 13,
Rock 26, **Sea Serpent 1**, Spellcaster 52, Thunder 13, Warrior 65, Winged Beast 20, Zombie 31.

**Sea Serpent is a problem:** the only easy material is Takriminos (three copies). All others need a Tribute or are Fusion Monsters.

## Effects

Reuse = a routine of ours or of the game does it. Small = such a routine with another filter, number or amount. New = new code at a place we have not
changed yet. Nothing looks impossible.

| Boss | On summon | Other effect |
|---|---|---|
| Abyssal Worldbreaker | small: return, twice | small: ATK per card in the Graveyard |
| King of the Primal Hunt | small: summon from the Graveyard | small: ATK per other Beast |
| War God, Feral Tyrant | small: destroy a monster | **new**: an effect the player starts, ATK until the end of the turn |
| Extinction Dragon Tyrant | small: destroy all up to 1500 ATK | reuse: Crimson Avenger |
| Draconic World Emperor | small: Graveyard | small: ATK per other Dragon |
| Seraphic Judgement Sovereign | reuse: Life Points | small: raises other Fairies |
| Demon Lord of the Abyss | small: destroy, then damage | none |
| Leviathan, Devourer of Seas | small: return, twice | small: Graveyard |
| Ultimate Hive Overlord | small: from the Deck, twice | small: raises other Insects |
| Omega Machine Colossus | small: Spell or Trap, twice | small: +500 with another Machine |
| Worldroot, Eternal Overgrowth | small: Graveyard | **new**: started by the player |
| Infernal Sun Dragon | small: damage | small: Graveyard |
| Serpent King, Ouroboros | reuse: return | **new**: watches destroyed monsters, ATK until the end of the turn |
| Titan of the Shattered World | small: destroy a monster | **new, or small** if Spirit Reaper's protection in battle can be used |
| Abyssal Leviathan Emperor | small: destroy all up to 2000 ATK | small: ATK per other Sea Serpent |
| Archmage of the Eternal Circle | small: from the Graveyard, twice | small: Graveyard |
| Raijin, Storm Sovereign | small: destroy a monster | reuse: Crimson Avenger |
| Supreme General, World Conqueror | small: Graveyard | **new, or small** if Hayabusa Knight's second attack can be used |
| Heaven's Tempest Phoenix | small: Spell or Trap back, twice | small: ATK during its attack, as Spirit of Flames |
| Undying Emperor of the Dead | small: Graveyard, twice | small: Graveyard |

These classes come from reading, not from trying. Each will be proven in a duel before it counts as done.

## Balance

* **3000 to 3300 ATK for two monsters of any Level** is more than the Sovereigns give (2400 to 2700, also for two materials). The Sovereigns would hardly be used any more.
* Strongest: Abyssal Leviathan Emperor (clears nearly the whole field; but few materials), Undying Emperor (two monsters back, and grows), Archmage
  (Raigeki and Dark Hole back to the hand, turn after turn), Supreme General (two attacks with 3200).
* Largest numbers: Archmage and Undying Emperor pass 5000 ATK with seven cards in the Graveyard. The display holds 9990. 8200 was tried in battle and works.
* No endless loop found on paper, because of one Convergence Summon per turn.

## Proposed cards to replace

None is in a deck of the campaign, the Championship or a starter deck. They are plain Fusion Monsters.

Barox, Kamionwizard, Darkfire Dragon, Fusionist, Flame Ghost, Dragoness the Wicked Knight, Bickuribox, Metal Dragon, Deepsea Shark, Kaminari Attack,
Punished Eagle, Soul Hunter, Vermillion Sparrow, Pragtical, Skullbird, Mystical Sand, Kwagar Hercules, Skelgon, Rose Spectre of Dunn, Marine Beast.

Left alone on purpose, as known or strong ones: Flame Swordsman, Meteor B. Dragon, Twin-Headed Thunder Dragon, Skull Knight, Rabid Horseman,
Giltia the D. Knight, Labyrinth Tank, Kaiser Dragon, The Last Warrior from Another Planet, Reaper on the Nightmare and nine more.

## Proposed order

1. Type materials and four bosses with small effects: Dragon, Warrior (without the second attack at first), Fiend, Spellcaster.
2. The other small ones, about four at a time, each group tested in duels.
3. The new effects: War God, Worldroot, Serpent King, Titan, second attack.

## Decisions needed

1. May the 20 cards above be replaced?
2. ATK as proposed, or about 300 lower, so that the Sovereigns stay useful?
3. Art: 20 pictures from the user's ElevenLabs credits.

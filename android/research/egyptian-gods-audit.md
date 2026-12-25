# Egyptian God questline and Pharaoh's Challenge: audit (phase 0)

**State: phases 1 and 2 are built for Slifer and Obelisk, with their quests; see "The God Card quests" in worldwide-edition.md. Ra and the Pharaoh's Challenge are not built.** The table is the audit as it was made before. Looked at: *Worldwide Edition* (USA, AYWE, revision 0, SHA-1 53d4ae06d1b605f8925c53d6c585478d73ff55c0) and our Expanded build 0.6 made from it.
**Verified** = read in the ROM or seen running. **Proposed** = follows from what is verified, but has to be built and tested.

| Question | Finding | |
|---|---|---|
| God Cards | Not in this ROM: no card, no name, no text of Slifer, Obelisk or Ra. So no IDs and no restrictions exist; all three would be new cards | verified |
| Room for cards | 208 added cards at most, 58 taken | verified |
| Values | ATK/DEF up to 5110, Level up to 15 fit the format; the game uses Level 12 itself | verified |
| Three Tributes | **The game knows one or two only**, for the player (messages at 0x36F0DA, 0x36F124) and the computer (0x62E68, 0x64E84, 0x66B2E). A God needs a summon of its own, in the way Convergence Summoning has one | verified / proposed |
| DIVINE, Divine-Beast | No card has a seventh Attribute or such a Type. Found later: the game owns both names and an unused icon (tiles 0x976E08, palette 0x9769E8), but takes Type 24 for no monster in 94 places | verified |
| Slifer: 1000 ATK for each card in the hand | same kind as Lord of the Skull Servants, which works | proposed |
| Slifer: a summoned monster loses 2000 ATK, destroyed at 0 | every summon passes one place we already use; the lasting loss needs a value kept for each monster | proposed |
| Obelisk: Tribute 2, destroy all of the opponent's monsters | the parts exist in our Convergence Monsters | proposed |
| Ra: pay down to 100 Life Points for ATK; pay 1000, destroy a monster | the game's commands for Life Points are known (0x22F18, 0x23038) | proposed |
| "Cannot be targeted / Special Summoned" | the player's cursor and the summons of Spell Cards are separate places; each has to be found and tested | open |
| The computer | It would not summon a God by itself. It can be led to, as with Convergence Monsters | proposed |
| Map | 14 places, no new one can be added safely; a marker and L at an existing place work already for merchants | verified |
| Campaign progress | The game has a day counter and points for the cups, but no story chapters. Our save counts ordinary victories and beaten bosses | verified |
| Dialogue | our own texts, three lines a page, with any of the game's portraits | verified |
| Portraits | 38: Yami Yugi with a card (Atem). 27: Shadi. 37: a hooded figure in chains, the disguised Odion. 34: Ishizu. The game never says "Atem" as a name | verified |
| Several duels without the map | our Grand Championship already goes from page to duel to page | verified |
| Save | 132 of 256 bytes used in each of two copies; a new version of the block has to read the old one | verified / proposed |
| Interruption | the ROM cannot tell a crash from switching off. After each won duel the stage can be saved; an interrupted duel can be replayed, as in the Grand Championship | verified / proposed |
| Code | 62,274 of 65,536 bytes used: the quests need a second place in the ROM. About 10 MB are free there | verified |

## Phases proposed

1. Framework: second code area, save version 2 with old saves carried over, quest stages, the Antiquarian, markers, a quest page.
2. The three cards with summon, effects and pictures, tested in duels for the player and the computer.
3. Quests: Slifer, Obelisk, Ra. The card is given like a boss's reward: marked as owed with the victory, given once.
4. The Pharaoh's Challenge, Atem last. A God goes into a deck only once the computer is seen using it.
5. Title "Pharaoh's Legacy", a gold card back (colours only, as the present ones), a reward pack; full regression.

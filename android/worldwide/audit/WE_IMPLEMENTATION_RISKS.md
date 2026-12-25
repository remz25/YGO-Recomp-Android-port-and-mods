# Risks, order, decisions

## Risks

| Risk | Effect | Answer |
|---|---|---|
| Deck editor's list holds 1087 cards | with more, the deck in the editor is overwritten | move its lists to free memory **before** adding a card; test with every card owned |
| About 700 references to the stats table, 600 to the ID table | one missed: wrong card or crash | move them with a tool that proves every reference was found; compare all old cards before and after |
| Random prizes draw from all cards | Convergence Monsters outside boss packs | block both routes in the ROM and test with thousands of draws |
| Trade by link cable | they reach another copy, and an unmodified game does not know them | decision below |
| Pack lost when switched off | a boss prize would be lost | "reward due", saved together with the drawn cards |
| One copy of the save, written whole | switched off while saving: everything lost (already so today) | new data in two copies; the old block stays as it is |
| Only 5 free deck numbers | nine bosses do not fit | own boss mark and loader |
| Bosses' decks and the filling against the player | unplanned cards in their decks | switch the filling off for bosses |
| Computer does not know Convergence | boss plays badly | own step, tested by itself; decks work without it |
| Six languages | missing texts | new texts in English everywhere, translations later |
| Free memory above `0x02020420` | something unseen may use it | watch it during cups, trade, deck editor and credits before relying on it |

Not possible to test here: a real GBA and the link cable.

## Order of the phases

Your order holds, with one change: **one added test card (the start of Phase 5) moves right behind Phase 1.** If adding cards failed, boss prizes and packs would have to be planned differently.

1. Calendar and event state
2. *(moved up)* One added card, working in deck editor, pack, duel, save and card view
3. Tournaments
4. Shadow Encounters: the foundation
5. Boss decks, fields, prizes
6. Convergence: one Attribute and one Type monster, then all 26
7. Optional polish

## Proposed prototype (only after your approval)

Small, in a separate test ROM:

1. The new save block with two copies, and a simple weekly overview on the map.
2. One scheduled event: Grand Championship week with announcement, deadline and warning.
3. One tournament flow: groups with one group match and the final, saved between matches.
4. One boss duel: Rex Raptor waits after 4 ordinary wins, own deck of 40, **Wasteland** active from the start, a placeholder pack with "reward due".

Passed only if: success and failure both work; switched off at every step nothing is lost or given twice; the old Saturday tournament and a cup still work; an old save still loads.
Not in it: Convergence, new cards, new pictures, the other bosses.

## Decisions

| Question | Proposal |
|---|---|
| Grand Championship in a cup week? | one week later |
| What does it cost? | one day, at its end |
| Draw in the group phase? | half a win for both |
| Trading Convergence Monsters by link cable? | block it |
| Prize for beating a boss again? | the same boss pack, without the guaranteed Convergence Monster |

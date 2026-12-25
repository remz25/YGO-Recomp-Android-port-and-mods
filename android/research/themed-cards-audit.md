# Themed Card Expansion: technical audit

ROM: *Worldwide Edition – Stairway to the Destined Duel*, USA, AYWE, SHA-1 53d4ae06d1b605f8925c53d6c585478d73ff55c0. Everything here was read in that ROM; nothing was taken over from WCT2004.
This is the audit as it was made before the work. All eleven cards and the nine duels are built since; state and tests: [worldwide-edition.md](worldwide-edition.md).

## Result

| Card | Outcome | Evidence in the ROM | Work |
|---|---|---|---|
| Cyber Dragon | supportable with modifications | The Fiend Megacyber (0x546) has a condition of the same kind: 0x62D50, menu entry at 0x56F20 (bits 0x1800, Special Summon in Attack or Defense Position) | own condition and order; the computer has no plan for it |
| Cyber Twin Dragon | supportable with modifications | Fusion materials are a table (0x2329E8, 53 entries); two attacks: Hayabusa Knight (0x538), 0x168F6, 0x582F2, 0x59BB2, already lent to Supreme General | own materials, a second name in our list of the knights |
| Cyber End Dragon | supportable with modifications | three materials: 0x232B90, four entries (Blue-Eyes Ultimate Dragon); damage through Defense Position: Mad Sword Beast (0x53D), one comparison at 0x24D24 | own materials, one hook |
| Power Bond | supportable with modifications | Polymerization's routine 0x475ED serves two card IDs and Fusion Gate; the Fusion Deck's list is asked for by card ID at 0x50C88 | own list (Machines), doubled ATK, damage in the End Phase |
| Ancient Gear Golem | supportable with modifications | every activation is asked for at 0x3539C, where Obelisk already refuses three cards; damage as above; "cannot be Special Summoned": 0x10D64, 27 calls | three hooks |
| Zaborg | supportable with modifications | our Arrival Effects; destroys: 0x3A5A0 | data and one line |
| Granmarg | supportable with modifications | the same, face-down cards only | the cursor's places must be only the Set ones |
| Mobius | supportable with modifications | the same, up to two | one line |
| Thestalos | supportable with modifications | random discard: orders 0xC0/0xC1, 0x22A8C; damage 0x22F18 | choose and look at the card |
| Raiza | supportable with modifications | card of the field to the Deck: 0x222F4, order 0x81, five calls | one hook less than feared |
| Caius | supportable with modifications | card of the field out of play: 0x220B4, order 0x7A, seven calls (Nobleman of Crossout) | look at the card before it goes |

None of the eleven is "not currently supported".

## Limits

* Substitute materials (King of the Swamp and the like) are not accepted for Cyber Twin and Cyber End Dragon: so are the real cards.
* A Tribute Summon is told apart from another Normal Summon by the Tributes given to 0x642F8.
* The computer uses a new card only where it is given a plan. Each opponent gets his card only once its use was seen in a test.
* Save: the quantity of a reward follows from the number of victories, which goes into our own block, together with the card, in one store.

## Order

1. Pictures, records, texts; numbers 1147 to 1157, behind the Gods. 2. The six Monarchs. 3. Ancient Gear Golem. 4. Cyber Dragon. 5. Cyber Twin, Cyber End, Power Bond. 6. The computer. 7. The nine duels and rewards. 8. Full run.

## Tests

For each card: what it does, for player and computer; what must not happen (Set, flipped, Special Summoned, negated, no target, full field, wrong or too few materials); change of turn and End Phase; the monster gone before the End Phase; duel over through
Power Bond's damage. For each duel: locked, open, won, lost, given up, switched off before the reward; first victory, rematches to three copies and beyond; older saves.

# Convergence Summoning 0.10.0: test report

Tested: the patch that is in the 0.10.0 APK (compared byte for byte), running in the desktop build of the same engine. No card data, rule or code was changed for this report.

| Result | Tests |
|---|---|
| PASS | 72 |
| FAIL | 3 |
| NOT TESTED | 3 |
| BLOCKED | 14 |
| Total | 92 |

**Stable? Not yet.** Choosing, summoning, once-per-turn, saving and Fusion Summoning work. The opponent's answers do not: Solemn Judgment, Horn of Heaven and Bottomless Trap Hole cannot be used properly against a Convergence Summon. Nothing has been tested on a phone.

**Move on to Temporal Reversal? Not before BUG-1 and BUG-2 are fixed.** It is also a card that answers the opponent, so it should not be tested on top of a summon with known response faults.

**How to read the evidence.** "Duel from a prepared field" means that the monsters, hand or set cards were placed through memory and the action itself was then played with buttons. In the tests where the player answers as the opponent (section 1), the other side's summon was started through memory, because the computer never makes one; the answer was given with buttons. "Mark" is the byte that stores the turn of the last Convergence Summon. "Prototype" is an unreleased trial fix; its results do not count for 0.10.0. "Test-only recipe" means that the Emperor's requirement was changed in a test copy, because only one Convergence Monster exists.

**Pattern letters.** The checklist and the original design swap two letters. Checklist B (two different) is C in `research/convergence.md`; checklist C (three the same) is B there.

## 1. Negation and responses

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 1.1 | Solemn Judgment can answer the summon | **FAIL** | Duel from a prepared field, buttons; Solemn set, once for the computer, once for the player | The game asks Solemn's condition and gets 0 both times; no prompt appears. Control: the same Solemn negates an ordinary computer summon (its user pays half, 8000 to 4000) | convergence.s: monster_arrived; game 0x0803F7A4 | - | BUG-1, high | No. Prototype: works |
| 1.2 | Horn of Heaven can answer the summon | **FAIL** | Duel from a prepared field, buttons; player holds Horn with a monster to Tribute | Condition is 0, no prompt | as above; game 0x0803F8DC | Earlier computer runs were no evidence: it had nothing to Tribute | BUG-1, high | No. Prototype: condition is 1 and Horn activates; the Tribute choice was not played through |
| 1.3 | Convergence Summon is actually negated | **BLOCKED** | - | Cannot be reached in 0.10.0 because of BUG-1 | as above | Prototype: Solemn 8000 to 4000, Emperor to the Graveyard, no 500 damage | BUG-1 | No |
| 1.4 | Materials stay in the Graveyard after negation | **BLOCKED** | - | Cannot be reached in 0.10.0 | as above | Prototype: both materials stay there | BUG-1 | No |
| 1.5 | Turn's summon stays used after negation | **BLOCKED** | - | Cannot be reached in 0.10.0 | as above | Prototype: mark stays set | BUG-1 | No |
| 1.6 | Second attempt after a negated summon | **BLOCKED** | - | Cannot be reached in 0.10.0 | as above | Not played in the prototype either; only the mark was read there | BUG-1 | No |
| 1.7 | Torrential Tribute can be used in response | **PASS** | Duel from a prepared field, buttons; player as opponent, real prompt answered | Prompt appears, trap resolves | convergence.s: monster_arrived | The computer may decline to use it | None | - |
| 1.8 | Monster is destroyed correctly by it | **PASS** | Same duel | Emperor leaves the field and is in the Graveyard | game code | The 500 damage still happens in 0.10.0 | None | - |
| 1.9 | Turn's summon stays used after destruction | **PASS** | Same duel, mark read | Mark stays set | convergence.s: monster_arrived, this_turn | - | None | Was a bug before release, fixed in 0.10.0 |
| 1.10 | Bottomless Trap Hole in response | **FAIL** | Duel from a prepared field, buttons; both sides | As opponent the player is never offered it. With another monster in your first Monster Zone the condition looked at that monster instead of the Emperor | convergence.s: monster_arrived (r1 = 0 before QUEUE_TRIGGER); game 0x08041788 | - | BUG-2, high | No. Prototype: Emperor removed from play, no damage |
| 1.11 | Ring of Destruction against the Emperor | **PASS** | Duel from a prepared field, buttons; computer uses it | Emperor destroyed, LP reduced, turn's summon stays used | game code | - | None | - |
| 1.12 | Ring of Destruction used by the player | **NOT TESTED** | Prompt answered, target choice not completed | Prompt appeared and Ring activated | game code | Test stopped before the target was chosen | None | - |
| 1.13 | Response windows: no freeze or softlock | **PASS** | All duels of this section | Every duel ran on; the shipped build skips windows (BUG-1, BUG-2) but does not hang | convergence.s: run, monster_arrived | Only the cards named here | None | - |

## 2. Material selection

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 2.1 | Correct materials | **PASS** | Duel, buttons | 2 FIRE accepted, summon, opponent 8000 to 7500 | convergence.s: materials_match | - | None | - |
| 2.2 | Wrong Attribute | **PASS** | Duel from a prepared field, buttons | FIRE + WATER and WATER + WATER: "The Attributes do not match" | convergence.s: materials_match | - | None | - |
| 2.3 | Attribute changed by Scroll of Bewitchment | **NOT TESTED** | Code read only | The check asks for the current Attribute, not the printed one | convergence.s: materials_match (MONSTER_NOW) | - | None | - |
| 2.4 | Face-down monster | **PASS** | Duel from a prepared field, buttons | Not accepted | convergence.s: may_be_tributed | - | None | - |
| 2.5 | Opponent's monster | **PASS** | Duel from a prepared field, buttons | The cursor cannot reach it | convergence.s: choose | - | None | - |
| 2.6 | Too few | **PASS** | Duel from a prepared field, buttons | With one chosen there is no question; START, SELECT, L, R do nothing | convergence.s: choose, count_chosen | - | None | - |
| 2.7 | Too many | **PASS** | Duel from a prepared field, buttons | Question comes after the 2nd; a 3rd cannot be added | convergence.s: choose | - | None | - |
| 2.8 | Incorrect combination | **PASS** | Duel from a prepared field, buttons | Refused, then a correct one works in the same turn | convergence.s: materials_match | - | None | - |
| 2.9 | B cancels | **PASS** | Duel from a prepared field, buttons | Back out, nothing used | convergence.s: choose | Once the list of monsters is open, B does not close it (as with Polymerization) | None | - |
| 2.10 | NO at the question | **PASS** | Duel from a prepared field, buttons | Back to choosing; YES afterwards works | convergence.s: answered | - | BUG-3, low (see below) | - |
| 2.11 | Invalid attempts do not use the turn's summon | **PASS** | Duel from a prepared field, buttons, mark read | Mark stays 0 | convergence.s: materials_match | - | None | - |
| 2.12 | Invalid attempts send nothing to the Graveyard | **PASS** | Duel from a prepared field, buttons | Field and Graveyard unchanged | convergence.s: materials_match | - | None | - |
| 2.13 | Full Monster Zone | **PASS** | Duel from a prepared field, buttons | 5 monsters: 2 Tributed, Emperor takes a free zone, 4 remain | convergence.s: summon | - | None | - |
| 2.14 | Selection and check are atomic | **PASS** | Duel from a prepared field, buttons and code read | Everything is checked before the first Tribute; refused attempts change nothing | convergence.s: materials_match, summon | - | None | - |

## 3. Material patterns (letters as in the checklist)

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 3.1 | A: two of the same | **PASS** | WATER+WATER recipe | Accepted | convergence.s: materials_match | Test-only recipe | None | - |
| 3.2 | A: wrong combinations | **PASS** | as above | FIRE+FIRE and WATER+FIRE refused | convergence.s: materials_match | Test-only recipe | None | - |
| 3.3 | B: two different | **PASS** | LIGHT+DARK recipe | Accepted, either order | convergence.s: materials_match | Test-only recipe | None | - |
| 3.4 | B: wrong combinations | **PASS** | as above | LIGHT+LIGHT, DARK+DARK, LIGHT+FIRE refused | convergence.s: materials_match | Test-only recipe | None | - |
| 3.5 | C: three of the same | **PASS** | FIRE x3 recipe | Accepted | convergence.s: materials_match | Test-only recipe | None | - |
| 3.6 | C: wrong combinations | **PASS** | as above | FIRE x2 not enough; FIRE+FIRE+WATER refused | convergence.s: materials_match | Test-only recipe | None | - |
| 3.7 | D: three different | **PASS** | FIRE+WATER+WIND recipe | Accepted, any order | convergence.s: materials_match | Test-only recipe | None | - |
| 3.8 | D: wrong combinations | **PASS** | as above | FFW, FWE, FWF refused | convergence.s: materials_match | Test-only recipe | None | - |
| 3.9 | Correct number is required | **PASS** | All recipes | The question comes only at exactly 2 or 3 | convergence.s: count_chosen | - | None | - |
| 3.10 | The chosen monsters are the ones sent | **PASS** | Duel from a prepared field, buttons, several FIRE monsters on the field | Exactly the chosen ones are in the Graveyard | convergence.s: summon | - | None | - |

## 4. Once per turn

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 4.1 | First summon succeeds | **PASS** | Duel, buttons | Works | convergence.s: run | - | None | - |
| 4.2 | Second one in the same turn | **PASS** | Duel from a prepared field, buttons | Refused with a message, nothing changes | convergence.s: this_turn | - | None | - |
| 4.3 | Opponent's use is separate | **PASS** | Duel, opponent's mark set | Does not block the player | convergence.s: this_turn | - | None | - |
| 4.4 | Available again next turn | **PASS** | Duel, turns played | Works | convergence.s: this_turn | - | None | - |
| 4.5 | Failed attempts do not use it | **PASS** | Duel from a prepared field, buttons | A correct one works afterwards | convergence.s: materials_match | - | None | - |
| 4.6 | Success uses it | **PASS** | Mark read | Set when the monster lands | convergence.s: monster_arrived | - | None | - |
| 4.7 | Stays used if the monster is destroyed at once | **PASS** | Torrential Tribute, Ring of Destruction | Mark stays; a second attempt is refused | convergence.s: monster_arrived | - | None | - |
| 4.8 | Save and reload after use | **PASS** | Save state, program restarted, loaded | Second one still refused | convergence.s: P_USED | Save state, not the in-game save (that does not store a running duel) | None | - |
| 4.9 | Save and reload before use | **PASS** | as above | Summon works after loading | convergence.s: P_USED | as above | None | - |
| 4.10 | Independent and persistent | **PASS** | Both players summon in one duel | Both marks right | convergence.s: P_USED | Player 2's summon was started through memory, not buttons | None | - |

## 5. Existing cards

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 5.1 | Abyssal Collector as a material | **PASS** | Duel from a prepared field, buttons | Tributed normally; gains nothing for itself or its partner | collector effect; convergence.s: summon | Documented ruling: it is no longer on the field | None | - |
| 5.2 | Collector beside the materials: +300 | **PASS** | Duel from a prepared field, buttons | 8000 to 8300 | collector effect | - | None | - |
| 5.3 | Collector gains nothing for itself | **PASS** | Duel from a prepared field, buttons, also two Collectors | No gain | collector effect | - | None | - |
| 5.4 | Collector once per turn with several materials | **PASS** | 2 and 3 materials | +300 once | collector effect | The 3-material run used a test-only recipe | None | - |
| 5.5 | Guardian of the Last Light as a material | **PASS** | Duel from a prepared field, buttons | Tributed normally | guardian effect | Test-only recipe (LIGHT) | None | - |
| 5.6 | Guardian is not triggered by the Tribute | **PASS** | Duel from a prepared field, buttons, as material and beside | Silent | guardian effect | - | None | - |
| 5.7 | Banisher of the Light | **PASS** | Duel from a prepared field, buttons | Materials are removed from play, summon works | game 0x0802B628 | - | None | - |
| 5.8 | Mask of Restrict | **PASS** | Duel from a prepared field, buttons | Refused before choosing, nothing used | convergence.s: start | - | None | - |
| 5.9 | Other cards that prevent it | **PASS** | Jowgen the Spiritualist; The Last Warrior from Another Planet | Refused, nothing used | convergence.s: start | These stop Special Summons; no other Tribute lock was looked for | None | - |
| 5.10 | Convergence Monster as a material | **PASS** | Duel from a prepared field, buttons | Works, goes to the Graveyard | convergence.s: may_be_tributed | - | None | - |

## 6. Fusion Summoning

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 6.1 | Polymerization | **PASS** | Duel, buttons | Flame Swordsman as before; the Emperor cannot be made with it | game; convergence.s: list_* | - | None | - |
| 6.2 | Fusion Gate | **PASS** | Duel from a prepared field, buttons | Flame Swordsman as before; the Emperor is not in the list | game | - | None | - |
| 6.3 | Recipes still work | **PASS** | Recipe tables compared, Flame Swordsman made | 58 of 59 two-monster and 4 of 4 three-monster recipes identical | make_patch.py | The missing one is Charubin's, whose card was replaced. The others were compared, not each played | None | - |
| 6.4 | Fusion Deck without Convergence Monsters | **PASS** | Duel from a prepared field, buttons | Opens its list at once as before | convergence.s: fusion_deck_pressed | - | None | - |
| 6.5 | Cyber-Stein | **PASS** | Duel from a prepared field, buttons | Works; Emperor not listed. Only the Emperor there: cannot be used | convergence.s: cyber_stein_allowed, list_any_level | - | None | - |
| 6.6 | Metamorphosis | **PASS** | Duel from a prepared field, buttons | as above | convergence.s: list_same_level | - | None | - |
| 6.7 | Summoner of Illusions | **PASS** | Duel from a prepared field, buttons | Not offered with only the Emperor there | convergence.s: list_any_level | A successful use beside other Fusion Monsters was not played | None | - |
| 6.8 | No interference between the two systems | **PASS** | All of the above; older duels replayed | Every logged step of the older duels is the same | all hooks | Older duels: before release, same patch | None | - |

## 7. Saving and stability

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 7.1 | Save before opening the menu | **PASS** | Save state, restart, load | Summon works | convergence.s: fusion_deck_pressed | - | None | - |
| 7.2 | Save after the summon | **PASS** | Save state, restart, load | Field, LP and mark right | convergence.s: P_USED | Also passed: saving in the middle of choosing | None | - |
| 7.3 | State after reloading | **PASS** | Memory and screen compared | Right | - | Save states of an older patch version do not load | None | - |
| 7.4 | New duel resets everything | **PASS** | Both marks set, new duel started | Both 0 | game clears the player data | - | None | - |
| 7.5 | Several summons over several turns | **PASS** | Turns 1, 3, 5, 7 | 8000 to 6000; marks and Graveyard right each time | convergence.s: run | - | None | - |
| 7.6 | Several Convergence Monsters available | **PASS** | 4 copies in the Fusion Deck | List and summon right | convergence.s: list_any_level | Copies of one card only | None | - |
| 7.7 | Two different Convergence Monsters available | **NOT TESTED** | - | Only one exists so far | convergence.s: find_monster | To be done with the Sovereigns | None | - |
| 7.8 | No freeze while choosing | **PASS** | All duels | None seen | convergence.s: choose | - | None | - |
| 7.9 | No freeze after responses | **PASS** | All duels of section 1 | None seen | convergence.s: monster_arrived | - | None | - |
| 7.10 | Zones and Graveyard right after repeated use | **PASS** | as "several summons" | Right | convergence.s: summon | - | None | - |
| 7.11 | Long duel | **PASS** | Two continuations of a real duel, buttons only | To turn 30 and turn 26 with the Emperor on the field; no freeze | - | The scripted player only passed its turns for most of it | None | - |
| 7.12 | Emperor attacks and is attacked normally | **PASS** | Duel, buttons | 2600 against Marie (1700): 900 damage. On a later turn it attacks a face-down Kiseitai, whose own effect then equips it | game code | - | None | - |
| 7.13 | Duel ends when the 500 damage wins it | **PASS** | Opponent set to 500 LP; compared with Sparks | "You Win" and the pack screen, as with Sparks | convergence.s: resolve_damage | - | None | - |

## 8. Computer opponent and two players

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 8.1 | Computer tries no invalid Convergence Summon | **PASS** | Emperor in its Fusion Deck, Polymerization in hand, 2 FIRE | Plays on; never uses it | convergence.s: fusion_deck_pressed | By design the computer never Convergence Summons | None | - |
| 8.2 | Computer plays normally against the Emperor | **PASS** | The two long duels | Draws, sets, equips, attacks, up to turn 30 | - | - | None | - |
| 8.3 | Both players in the same duel | **PASS** | Both in the same turn | Each deals 500; both marks right | convergence.s: run | Player 2's was started through memory | None | - |
| 8.4 | Link duels | **BLOCKED** | Build files read | The engine has a link option, but it is off by default and this app does not turn it on | gbarecomp cmake/GbaNetplay.cmake | - | None | - |
| 8.5 | Both allowances independent | **PASS** | Duels above | Right | convergence.s: this_turn | - | None | - |

## 9. Android phone

| # | Test | Status | How | Observed | Code | Limits | Bug, severity | Fixed and retested |
|---|---|---|---|---|---|---|---|---|
| 9.1 | Install the latest APK | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | Checked here only: signature, alignment, and that the packed patch is the tested one | app/ | Needs to be done on your phone | None | - |
| 9.2 | Menu navigation | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.3 | Selection controls | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.4 | Markers on chosen monsters | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.5 | Artwork and enlarged view | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.6 | Summon presentation and LP change | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.7 | A complete full duel | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.8 | Save and reload | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |
| 9.9 | Speed in longer duels | **BLOCKED** | No phone is attached here; the arm64 APK cannot run on this machine | - | app/ | Needs to be done on your phone | None | - |

## Bugs

### BUG-1, high: summon negation cannot be used
`monster_arrived` puts the 500 damage in the queue before the opponent may answer the summon. The opponent then answers the damage effect instead of the summon, and Solemn Judgment and Horn of Heaven do not accept that. The game's own Byser Shock is built the same way.

### BUG-2, high: Bottomless Trap Hole looks at the wrong monster
The queue entry is made with its parameters set to 0, which means "your first Monster Zone". Bottomless Trap Hole reads the summoned monster from there. The player can never use it against the computer's side, and in the other direction it can judge the wrong monster.

### BUG-3, low: possible endless message
Found by reading `answered`. If the materials stopped being valid between the last choice and YES, the message would repeat for ever. Nothing in the game can change them in that moment, and it was never seen.

### Proposed fix for BUG-1 and BUG-2 (needs approval)
Let the opponent answer the summon first, and queue the effect only if the monster is still face-up on the field. A prototype does this and passed the runs named above. **It changes a rule:** the 500 damage no longer happens when the Emperor is removed in response, for example by Torrential Tribute.

After the fix, sections 1, 4, 5 and 7 have to be run again on the released build.

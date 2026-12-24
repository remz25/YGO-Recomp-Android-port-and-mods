# Convergence Championship: feasibility report

Investigation and plan only. No ROM, source, card, opponent, pack or save data was changed for it.

**How to read it**

* **[Seen]** ran in a scratch copy of the game (0.12.0 build, European ROM).
* **[Read]** read from the ROM's code or data, not run.
* **[Assumed]** a judgement that still needs proof.
* ROM addresses are `0x08xxxxxx`; "save +0x…" is an offset in the saved game (RAM copy at `0x02010010`). "State" is the game's main structure at `0x03000040`.
* The ratings are the ones asked for: Already Supported, Reusable With Changes, Custom Development Required, Unknown, Needs Further Research.

## 1. Executive Summary

**The championship can be built.** The game has no tournament, league or bracket, but the hard parts (opponents, decks, AI, duels, results, packs) exist and can be called.

| Feature | Rating | Main reason |
|---|---|---|
| Reuse the 28 duelists and their decks | **Already Supported** | All 28 started directly on a new save, whatever was unlocked [Seen] |
| Start a tournament duel | **Reusable With Changes** | The duel sequence accepts any opponent number [Seen]; it needs a new caller |
| Detect win, loss and draw | **Already Supported** | The game stores all three in one place [Seen] |
| Keep tournament duels out of the normal records | **Reusable With Changes** | One call to redirect, `0x08034146` [Read] |
| Different decks for the tournament | **Reusable With Changes** | One deck routine, `0x08074818`; it can check a tournament flag first [Read] |
| Groups, fixtures, points, standings | **Custom Development Required** | Nothing like it exists |
| Results of the other participants | **Custom Development Required** | The game has no computer against computer duels |
| Semi-finals and final | **Custom Development Required** | Small, once the league works |
| Save tournament progress | **Custom Development Required** | Free save space exists and survives a normal save [Seen] |
| Award an existing pack | **Reusable With Changes** | The pack screen is one routine, but the player normally chooses the pack |
| Menu entry | **Reusable With Changes** | The Options screen appears to have two empty rows [Seen]; its code is not decoded |
| Group, standings, bracket and result screens | **Custom Development Required** | Text and picture routines are reusable, the screens are not there |

**Biggest risks:** counting a tournament win as a campaign win (it unlocks opponents and packs), giving a reward twice, and leaving a losing duel by resetting. Section 9 gives an answer for each.

**Recommendation:** first build a plain, text-only version for one group of duelists, then the knockout, then rewards and nicer screens.

## 2. Existing Game Tournament Infrastructure

### ROM and recomp

* The app runs the original game code through gbarecomp's interpreter. Our changes are a patch file applied to the user's own ROM, plus native C++ in `android/native/`.
* Our added ROM code and data end at `0x00C603E4`. About 3.8 MB up to `0x01000000` is inside the patcher's free range. Space for code and pictures is not a limit.
* `android/cards/make_patch.py` already assembles and places our own systems, so the tournament can be added the same way.

### Is there a hidden tournament?

**No.** The English text has no tournament, league, championship, bracket or standings strings. The source file names left in the ROM list deck editing, duel, packs, main menu, options, title and trade only. No code for one was found [Read]. A completely unnamed, unused routine cannot be ruled out.

### The nearest existing thing

| System | What it does | Useful here? |
|---|---|---|
| Ghouls entry (number 29) | Opens a special opponent after wins in a row against the right opponents. The game checks the last results with `0x08089FB8` | As an example only. It is several normal duels, not one stored event |
| Random opponent (number 30) | The "?" in the list; picks an available opponent | Not needed |
| Record of each opponent | Total, wins, losses, draws | Good model for a standings row |
| Link Duel | One duel between two consoles | No |

Numbers 29 and 30 have no deck of their own and must never be used as participants [Read].

### How a duel runs

The main loop calls the function stored at State+0x250. The campaign puts `0x0802F318` there, which runs these steps (number at State+0x46BB, table `0x08C42C18`):

| Step | Function | Does |
|---|---|---|
| 0 | `0x0802F138` | Opponent selection (`0x08089BAC`) |
| 1 | `0x0802F18C` | Builds the opponent's deck, `0x08074818(number)` |
| 2 | `0x08034178` | The duel |
| 3 | `0x0802F1E8` | If won: pack reward, `0x0807D4DC` |
| 4 | `0x0802F214` | Checks whether the ending should play |

`0x08082ED0(function)` switches to another screen. It saves the game first.

**[Seen]** Starting at step 1 with a chosen number skips the selection screen and goes straight into the duel.

### How results are recorded

1. The duel result is in the top two bits of `0x0201E782`: 1 win, 2 loss, 3 draw.
2. `0x08034124` copies it to the top two bits of State+0x46B0. Bits 1-5 hold the opponent.
3. `0x0808A0A0(opponent, result)` adds it to the record at save +0x1412 + 4 x number, and to a list of the last 17 duels at save +0x1492.
4. The game saves.

**[Seen]** A forced win, loss and draw against Yugi gave `01 01 00 00`, `01 00 01 00` and `01 00 00 01` (total, wins, losses, draws). After a loss or draw the game went back to the main menu; after a win it went to the packs. The results were forced by setting Life Points to 0 in memory, not by playing the duel out.

### Progression

Opponents and packs are not unlocked by stored flags. They are **worked out from the win records** each time: opponents by `0x0808A350`, the stage by `0x0808A10C`, packs by `0x0807BE18`. So any tournament win that reaches the records changes the campaign.

## 3. Existing Duelist and Deck Database

All 28 can be called directly by number and do not depend on progress [Seen]. The unlock column applies only to the campaign list.

| No. | Name | Own cards in ROM | Deck (main+fusion) | Average ATK | Duel tier | AI guess factor | Campaign unlock | Started directly |
|---|---|---|---|---|---|---|---|---|
| 1 | Tea | `0xC47C88`, 24 cards | 40+2 | 913 | 0 | x0.75 | start | yes |
| 2 | Tristan | `0xC47CB8`, 7 cards | 40+0 | 1044 | 0 | x0.88 | start | yes |
| 3 | Bakura | `0xC47CC6`, 18 cards | 40+0 | 1140 | 0 | x1.00 | start | yes |
| 4 | Trusdale | `0xC47CEA`, 33 cards | 40+0 | 933 | 0 | x1.12 | start | yes |
| 5 | Yugi | `0xC47D2C`, 26 cards | 40+0 | 1191 | 0 | x1.25 | start | yes |
| 6 | Rex | `0xC47D60`, 17 cards | 40+1 | 1376 | 1 | x1.38 | 5 stage 1 opponents beaten 3x + half of pack 1-5 | yes |
| 7 | Roba | `0xC47D82`, 16 cards | 40+0 | 1304 | 1 | x1.50 | 5 stage 1 opponents beaten 3x + half of pack 1-5 | yes |
| 8 | Weevil | `0xC47DA2`, 31 cards | 40+0 | 1190 | 1 | x1.62 | 5 stage 1 opponents beaten 3x + half of pack 1-5 | yes |
| 9 | Bonz | `0xC47DE0`, 29 cards | 40+0 | 1548 | 1 | x1.75 | 5 stage 1 opponents beaten 3x + half of pack 1-5 | yes |
| 10 | Mako | `0xC47E1A`, 26 cards | 40+0 | 1607 | 1 | x1.88 | 5 stage 1 opponents beaten 3x + half of pack 1-5 | yes |
| 11 | Mai | `0xC47E4E`, 34 cards | 40+0 | 1881 | 2 | x2.00 | 5 stage 2 opponents beaten 5x + a certain card | yes |
| 12 | Keith | `0xC47E92`, 33 cards | 40+0 | 2032 | 2 | x2.12 | 5 stage 2 opponents beaten 5x + a certain card | yes |
| 13 | Joey | `0xC47ED4`, 43 cards | 41+2 | 1825 | 2 | x2.25 | 5 stage 2 opponents beaten 5x + a certain card | yes |
| 14 | Pegasus | `0xC47F2A`, 41 cards | 40+1 | 1414 | 2 | x2.38 | 5 stage 2 opponents beaten 5x + a certain card | yes |
| 15 | Arkana | `0xC47F7C`, 30 cards | 40+0 | 1927 | 3 | x2.50 | 1 win against Marik | yes |
| 16 | Rare Hunter | `0xC47FB8`, 45 cards | 45+0 | 564 | 3 | x2.62 | 1 win against Marik | yes |
| 17 | Umbra & Lumis | `0xC48012`, 34 cards | 40+0 | 1720 | 3 | x2.75 | 1 win against Marik | yes |
| 18 | Strings | `0xC48056`, 26 cards | 40+0 | 1764 | 3 | x2.88 | 1 win against Marik | yes |
| 19 | Odion | `0xC4808A`, 47 cards | 47+0 | 1288 | 3 | x3.00 | 1 win against Marik | yes |
| 20 | Ishizu | `0xC480E8`, 37 cards | 40+1 | 1446 | 4 | x3.12 | own conditions | yes |
| 21 | Marik | `0xC48132`, 45 cards | 44+0 | 1226 | 4 | x3.25 | own conditions | yes |
| 22 | Kaiba | `0xC4818C`, 46 cards | 44+2 | 2035 | 4 | x3.38 | own conditions | yes |
| 23 | Shadi | `0xC481E8`, 37 cards | 40+0 | 1718 | 4 | x3.50 | own conditions | yes |
| 24 | Simon | `0xC48232`, 44 cards | 44+0 | 1152 | 5 | x3.62 | 4 special opponents beaten 15x | yes |
| 25 | Yami Bakura | `0xC4828A`, 42 cards | 42+0 | 1558 | 5 | x3.75 | 4 special opponents beaten 15x | yes |
| 26 | Yami Marik | `0xC482DE`, 44 cards | 44+0 | 739 | 5 | x3.88 | 4 special opponents beaten 15x | yes |
| 27 | Duel Computer | `0xC48336`, 46 cards | 44+2 | 1904 | 5 | x4.00 | 4 special opponents beaten 15x | yes |
| 28 | Yami Yugi | `0xC48392`, 45 cards | 45+0 | 2228 | 5 | x4.12 | 4 special opponents beaten 15x | yes |

* **Average ATK** is for the monsters in the 0.12.0 deck. It does not measure strength alone: Rare Hunter and Simon play Exodia, Yami Marik copies your deck's style ("Mirrored Deck").
* **Deck: fixed.** The own cards come first; the rest, up to 40, is taken from three shared lists (`0x00C47C64`, `0x00C47C70`, `0x00C47C7C`) by a formula using the opponent number. No random choice was found in the deck builder [Read].
* **Duel tier** is set by `0x08031BA0` at `0x0201E73C`. At least the duel mat depends on it (blue in an early opponent's duel, black and gold for Yami Yugi) [Seen]. Other uses: Needs Further Research.
* **AI guess factor** is (number + 5) / 8. The AI multiplies the value of your face-down monster by it, at `0x08072FE2` [Read]. More uses may exist.
* **AI goes by opponent number, not by deck.** A changed deck with the same number keeps the same AI behaviour where it uses the number.
* The table at `0x08C50C8C` holds the five bars on the selection screen. The code found reading it belongs to that screen, so it is display data, not AI.

**Reuse without new records:** Already Supported. A participant is just a number from 1 to 28. Names, portraits (`0x08C507A8`) and themes come with it. 

**Tournament-only decks:** Reusable With Changes. A small check at the start of `0x08074818` can use our own list while a tournament flag is set, and the original list otherwise. The normal decks stay as they are.

**Selection:** any 7 different numbers can be drawn with the game's random routine `0x08085420`.

Suggested pools, for discussion only. They use the game's own tiers, and each has at least the seven needed:

| Championship tier | Opponents | Available |
|---|---|---|
| Bronze | 1-10 | 10 |
| Silver | 6-19 | 14 |
| Gold | 15-28 | 14 |

## 4. League Stage Feasibility

**Rating: Custom Development Required, low difficulty.**

Two groups of four give 6 matches per group, 12 in all, over 3 rounds:

| Round | Matches in each group (places A-D) |
|---|---|
| 1 | A-B, C-D |
| 2 | A-C, B-D |
| 3 | A-D, B-C |

The player plays 3. The game must decide the other **9**.

* **Points:** win 3, draw 1, loss 0. This is a few lines of code.
* **Other results:** a weighted random draw. Each duelist gets a strength value written by us, because average ATK alone misjudges Exodia and lock decks. Results should be decided once per round and saved at once, so that restarting cannot change them.
* **Real computer against computer duels:** not recommended. The duel is built for a person as player 1. Whether the AI could also play that side was not examined.
* **Ties:** four duelists with three matches each will often be level. The brief gives no rule. Suggested order: points, result between the tied two, number of wins, then a saved random draw. There is no "goal difference" in the records; Life Points left could be stored for the player's duels but would be invented for the others.

## 5. Knockout Stage Feasibility

**Rating: Custom Development Required, low difficulty.**

* Semi-final 1: winner of group A against second of group B. Semi-final 2: winner of B against second of A.
* The winners meet in the final. One simulated result is needed at most per round.
* **The player plays at most 5 duels** (3 league, 2 knockout).
* **A draw cannot decide a knockout match.** Draws are real in this game [Seen]. Suggested: play the match again. For simulated matches, leave out the draw.
* **Player eliminated:** the tournament ends for them. Suggested: decide the remaining matches at once and show the champion.

## 6. Tournament Save Data and State

### What exists

* The game keeps its save in RAM at `0x02010010`, **5,296 bytes** (0x14B0), with a checksum at +0x14AE and a signature at +0x14A6.
* `0x08085534` writes all of it to the start of the save memory. At start-up the game reads back the same 5,296 bytes (`0x08083274`) [Read].
* The save file is 32 KB. The rest, from +0x14B0 to +0x7FFF, was empty in the test save, and no code using it was found.

**[Seen]** A 16-byte marker placed at +0x2000 of a save file was still there after the game loaded, finished a duel, saved and closed.

### Recommended storage

A separate block at +0x2000 and a second copy at +0x2100, each with its own signature, version, counter and checksum. The older copy is used if the newer one is damaged. **Do not use gaps inside the 5,296 bytes:** they belong to card counts, decks and records.

| Data | Size |
|---|---|
| Signature, version, counter, checksum | 12 |
| Active flag, tier, stage, round, match in progress | 5 |
| 8 participants (group = position) | 8 |
| 12 league results, 2 bits each | 3 |
| Knockout participants and results | 8 |
| Random state for simulated matches | 4 |
| Reward state and tiers completed | 4 |
| **Total** | **44**, plus spare up to 128 |

Standings (wins, losses, draws, points) are **calculated from the results**, not stored. They then cannot disagree. Fixtures come from the table in section 4 and need no storage.

### Working memory

`0x02032000-0x0203FFFF` stayed untouched in checks of the main menu, campaign, link and options screens and a short piece of a duel [Seen], and no fixed address in it was found [Read]. The trade/deck screens do overwrite `0x02024700-0x0202FF37`, so that area is not safe. Rating of the higher area: **Needs Further Research** (deck editing, packs, ending and a full duel not checked). The design avoids the question by reloading the block from save memory on every tournament screen.

### Save and load

| Case | Expected behaviour |
|---|---|
| Close the app, or save in game | Progress kept [Seen for the marker] |
| Older save from the current version | Loads as before; no signature means no tournament |
| New game | The original reset clears only the first 5,296 bytes. The tournament block must be cleared too |
| App save states | They hold the whole machine, so an old one also brings back old tournament progress. They already stop loading after a patch update |
| Going back to an older app version | The block is ignored |

## 7. Pack Reward Feasibility

**Rating: Reusable With Changes.**

* There are 24 packs, numbered 1-24. Packs 1-5 are open from the start, 6-19 need 10 wins and at least 50% against one opponent, 20-24 need 20 wins and 80% against one of the last five.
* `0x0807BE18` lists the open packs, `0x0807C398` receives the chosen pack's number, and the pack screen shows five cards, adds them to the collection (at most 50 each) and saves.
* A won campaign duel goes to this screen, where the player picks a pack.

| Reward idea | Rating | How |
|---|---|---|
| Free choice from the open packs after the tournament | Reusable With Changes | Run `0x0807D4DC` once, unchanged |
| A certain existing pack | Reusable With Changes | Fill the pack list with that one number. The number is simply passed on [Read]; not tried |
| A pack that is still locked | Reusable With Changes | Same method, without unlocking it for the campaign. **Changes the pace of the game; your decision** |
| Permanently unlock a pack by tournament | Custom Development Required | Needs a stored flag, checked in `0x0807BE18` |

No new packs and no changed pack contents are needed.

**Preventing double rewards:** store a reward state: none, owed, given. Set "owed" together with the final's result. The cards are saved by the pack screen itself, at `0x0807D014`; "given" must be written **in that same step**, not when the screen closes. Two separate writes can never be fully safe against a power cut. If one must fail, it should be the harmless way round, and a counter stored next to the cards would close the gap (Needs Further Research).

## 8. Menu and UI Feasibility

### Entry

* The main menu has 4 fixed rows. Its table is at `0x088F7300` (8 bytes per row: screen function, picture) and the cursor code assumes four, as do the text and layout. A fifth row is possible but touches several places.
* The Options screen shows only Card Trade and Language Selection, with two empty-looking rows [Seen]. It opens through `0x08088240` and then runs as `0x080881E0`. **Suggested for the first version.**
* Other choice: hold a button while choosing Campaign. Easy, but hard to discover.

### Screens

| Screen | Rating | Basis |
|---|---|---|
| Tier choice | Reusable With Changes | List style of the menus |
| Groups and standings | Custom Development Required | Text routine `0x080828C8`, small portraits from the campaign list |
| Match schedule | Custom Development Required | Text list |
| Bracket | Custom Development Required | Portraits and a new background picture |
| Before the match | Reusable With Changes | The campaign's opponent screen (portrait, name, theme) |
| Result | Custom Development Required | Text, fades `0x08083794` / `0x08083AFC` |
| Reward | Reusable With Changes | Existing pack screen |

* **Screen size:** 240 x 160 pixels. A group table with four rows and name, W, D, L, points fits. Both groups fit only with short names or two pages.
* **Languages:** the game has six. New text would need all six, or English first.
* **Alternative:** draw the screens in the app's native code, over the game. Better looking and simpler to write, but it would exist only in the Android app, needs its own touch and button handling, and has to be kept in step with the game's state. Suggested only if the in-game screens turn out too limited.

## 9. Technical Risks

| Risk | Level | Answer |
|---|---|---|
| Tournament wins unlock campaign opponents and packs, or break the Ghouls streak | High | Replace the call at `0x08034146`: while the flag is set, write to the tournament block and skip `0x0808A0A0` |
| A pack after every tournament win | High | Check the flag at step 3 (`0x0802F1E8`) and go to the tournament screen |
| Tournament win starts the ending check | Medium | Leaving at step 3 also skips step 4 |
| Resetting during a losing duel to try again | High | Save "match in progress" before the duel. On return, count a loss or replay, as you decide. Soft reset saves too (`0x08082ED0`) |
| Same reward twice | High | Section 7 |
| Tournament flag left on during a normal campaign duel | High | Clear it when starting the campaign. Accept a result only if opponent and match number fit |
| Wrong opponent number | Medium | Allow 1-28 only |
| Damaged save block | Medium | Two copies with checksum; a bad block means "no tournament", never a crash |
| AI plays an altered deck badly | Medium | Start with the original decks. Play-test each changed deck |
| The player's active deck is not legal | Medium | Use the check the menu uses, `0x08085758` (its exact rule is not decoded) |
| Deck edits between matches | Low | Allowed unless you want one locked deck |
| Graphics memory too small for bracket and portraits | Medium | Needs Further Research; test one screen early |
| Records count to 255 only | None | Tournament results are stored separately |

### Conflicts with Convergence Summoning

**None found.** Checked against `cards/make_patch.py` and `research/convergence.md`:

* None of our current changes lies in the selection, result, save, deck-building, menu or pack routines named here.
* Convergence keeps its marks in the players' duel data and the Summon record. `0x08031BA0` clears all of that before each duel, so nothing carries over from match to match.
* The tournament would act before and after a duel only.
* The black and crimson frame and card pictures are loaded by card, not by game mode.
* Still to test: a Convergence Summon inside a tournament duel, and the last attack of a match made by a Convergence Monster.

Computer opponents do not use Convergence today. Letting them do so would be a separate project.

## 10. Recommended Implementation Architecture

```
Menu entry
   |
Tournament screen (own function at State+0x250)
   |  reads the save block, shows groups or bracket
   |  saves "match in progress"
   v
Existing duel sequence, started at step 1 with opponent 1-28
   |-- hook A  0x08074818  deck: own list only if the flag is set (later)
   |-- hook B  0x08034146  result: into the tournament block, not the records
   |-- hook C  0x0802F1E8  after the duel: back to the tournament screen
   v
Tournament screen: decide other matches, update, save
   |
   +-- after the final: existing pack screen, once
```

* **One new file**, `android/cards/systems/tournament.s`, plus a `championship.toml` with pools, strengths and rewards, built by `make_patch.py` like our other systems.
* **Three hooks**, each doing nothing while no tournament match is running.
* **Rules kept apart from screens**, so groups, points and brackets can be tested thousands of times without playing.
* **Switchable** from the patcher, so the game without it stays identical.

## 11. Development Phases

Each phase ends with a playable test version and a normal campaign check.

| Phase | Priority from the brief | Content | Done when |
|---|---|---|---|
| 1 | Reuse duelists and decks | Pools and strengths in `championship.toml`, draw of 7 opponents | 10,000 draws without a repeat or a number outside 1-28 |
| 2 | Start duels safely | Entry in Options, own screen function, direct start, return after the duel | All 28 start and return; campaign unchanged |
| 3 | Record results | Hooks B and C, save block with two copies, match in progress | Win, loss, draw, reset and damaged save all behave; campaign records identical before and after |
| 4 | Standings | Fixtures, simulated matches, points, ties; plain text table | Every possible group outcome gives a correct order |
| 5 | Knockout | Semi-finals, final, replay after a draw, elimination | Whole tournaments won and lost at each stage |
| 6 | Existing packs | Reward state, pack screen once | No double or missing reward when closed at any step |
| 7 | Interface | Portraits, bracket, six languages, optional main menu row | Checked on the phone |
| Later | - | Tournament decks (hook A), more tiers | Each deck play-tested |

Phases 2 and 3 carry the technical risk. If they work, the rest is mostly ordinary work. **Smallest useful version: phases 1-5**, with text screens and no reward.

## 12. Questions and Unknowns

### Your decisions

1. **Reset during a match:** loss, or play it again? Suggested: loss.
2. **Ties in the group:** is the order in section 4 right?
3. **Draw in a knockout match:** play again?
4. **Reward:** free choice from the open packs, or a fixed pack per tier? May it be a pack that is still locked?
5. **Reward for whom:** champion only, or also the finalist? Once per tier, or every time?
6. **Tiers:** are three right, and what opens the next one?
7. **Entry:** Options first, main menu later?
8. **Deck:** may it be changed between matches?
9. **Campaign:** tournament duels would not count there at all. Agreed?

### Technical unknowns

| Open point | Rating | How to answer |
|---|---|---|
| Options screen code and how to add a row | Needs Further Research | Decode `0x08088240` and `0x080881E0` at the start of phase 2 |
| Other uses of the duel tier and opponent number in the AI | Needs Further Research | Follow the remaining readers of `0x0201E73C` and State+0x46B0 |
| High RAM during deck editing, packs, ending and full duels | Needs Further Research | Repeat the pattern check there; only needed if that RAM is used |
| Fixed pack through the existing screen | Needs Further Research | Try with a one-entry list |
| Graphics memory for eight portraits | Unknown | One test screen in phase 4 |
| Behaviour on the phone | Unknown | All checks here ran on a desktop build |

### Checks made for this report

| Check | Result |
|---|---|
| All 28 opponents started directly on a new save | PASS: duel step reached, 8000 Life Points each, 40-47 cards |
| Forced win, loss, draw against Yugi recorded | PASS |
| Return after the duel | Loss and draw: main menu. Win: pack screen |
| Marker in unused save space after an in-game save | PASS, two runs |
| Memory pattern above `0x02032000` | Untouched in the parts visited |
| A duel played to its natural end in tournament mode | NOT TESTED |
| Pack screen with a fixed pack | NOT TESTED |
| Phone | NOT TESTED |

## 13. The Ghoul, special Championship challenger

Investigation and plan only. Nothing of this is built, and no ROM or game data was changed for it.
**The Ghoul is Rare Hunter (number 16)**, as decided. Everything marked [Read] was found in the code,
not tried out.

**Result: it can be built.** The aura is the easy part: one place in the game works out every
monster's ATK and DEF. The main work is a deck of its own and the rule for the final.

### Overview

| Question | Rating |
|---|---|
| Name, portrait and duel of Rare Hunter | **Already Supported** |
| Rare Hunter's present deck | **Custom Development Required**: does not suit the aura |
| Deck for the tournament only | **Reusable With Changes** |
| AI with a deck of strong monsters | **Reusable With Changes** |
| AI with the Exodia deck | **Unknown / Needs Further Research** |
| Aura of +500 ATK / +300 DEF, own side only | **Custom Development Required**, low difficulty |
| A field boost of the game to reuse | **Reusable With Changes**: the calculation, not a Field Spell |
| Ending the aura with the duel | **Already Supported** by the way it would be built |
| Aura with Field Spells and Convergence | **Reusable With Changes**, to be tested |
| Other field picture | **Reusable With Changes**; a new picture of our own: **Unknown** |
| 50% appearance | **Custom Development Required**, low difficulty |
| Challenger in the final | **Custom Development Required**, medium difficulty |

### Who the Ghouls are in this game

| Number | Duelist | Deck | Average ATK |
|---|---|---|---|
| 15 | Arkana | Dark Magician and removal | 1927 |
| **16** | **Rare Hunter** | **Exodia: 3 of each limb, searchers, card draw** | **564** |
| 17 | Umbra & Lumis | Masks, Summoned Skull | 1720 |
| 18 | Strings | Summoned Skull, Vorse Raider | 1764 |
| 19 | Odion | Traps | 1288 |
| 21 | Marik | Removal and disruption | 1226 |
| 26 | Yami Marik | Disruption, Gravity Bind | 739 |
| 29 | "Ghouls" | none | - |

Number 29 is only an entry of the campaign list that leads to a special opponent. It has no deck
and must not be used as a participant.

**No existing Ghoul has a field or a power boost of their own.** Nothing in the ATK and DEF calculation
asks who the opponent is [Read].

### The aura

* Every ATK and DEF value goes through one routine, `0x0801CAB4`, which calls the calculation at
  `0x0801A8E0`. It has no other caller [Read]. Battle and display use it, and so does the
  AI: about 20 of the places that ask for ATK or DEF lie in its code (`0x08071DCC`-`0x08078CB4`) [Read].
  An addition behind it would count everywhere at once, and the AI would know about it.
* The routine gets the player number and the zone. So the bonus can be limited to one side, and to
  face-up monsters.
* **Nothing has to be switched on or off.** The addition would ask each time: is this a tournament
  duel, is the opponent The Ghoul, is it their side? After the duel the answer is no. Nothing is written
  to card data or to duel memory, so nothing can be left over, also after a crash.
* **Field Spells and equips** are already in the value when the bonus is added, so they add up.
  A card that halves or swaps ATK and DEF would act before the bonus.
* **Convergence:** the Sovereigns' own bonus lies inside the same calculation, so both would count.
  Search cards with an ATK limit look at the card, not at this value.
* **A stolen monster** gets the bonus while The Ghoul controls it and loses it when it returns.
  Your own monsters get it too if The Ghoul takes them.

**Balance:** +500 is a lot. Vorse Raider would have 2400, which beats every monster of Level 5 and 6 after our
rebalance (limit 2400) or ties with it. Suggested: start with +300/+300 or keep +500 with a deck of
weaker monsters, and decide after play tests.

### The deck

With the present deck the aura does almost nothing: Exodia's limbs have 200 ATK and are never meant
to fight. A tournament deck is needed. The same mechanism as for the other tournament decks (hook
at `0x08074818`) can hold it; the campaign deck stays.

Suggested theme: stolen rare cards. Vorse Raider, Slate Warrior, Spear Dragon, Summoned Skull, Change of
Heart, Snatch Steal, Mirror Force, Ring of Destruction. Arkana, Umbra & Lumis and Strings already play
these, so the AI is known to handle them. Exodia as a second way to win could stay as a small extra, but
whether the AI plays for it on purpose is unknown.

### The field

The playing mat depends on the duel tier, `0x0201E73C`, set once before each duel. Another existing
mat could be chosen for The Ghoul without touching the rules: only two places read the tier,
`0x0801F3F0` and `0x0805AE44` [Read]. The second is not decoded yet. A mat of our own needs graphics work and is not examined.

### Appearing in the tournament

The Ghoul's part has to be **decided once, at the draw, and saved**. Never at the final: then
restarting could change it.

| Case | What happens |
|---|---|
| Not in this tournament | Number 16 is left out of the draw. Today it comes up in about 1 of 3 tournaments, as one of nine in the medium band |
| One of the seven | Normal places, matches and knockout. The aura applies in every duel against you |
| Special challenger | The seven are drawn without number 16. If you reach the final, The Ghoul takes the other finalist's place |

**How the final stays sound:** groups and semi-finals are played and saved as usual. Only when the
final is set up does the saved entry replace the other finalist, who is then shown as "defeated by
The Ghoul". One duelist can never be in twice, because the challenger case leaves number 16
out of the draw. If you are knocked out before the final, The Ghoul does not appear.

This needs one more byte in the tournament's save block. Phases 3-6 will keep it free.

### Still open

1. If The Ghoul is one of the seven but **in the other group**: a normal participant (suggested), or always
   the final's opponent?
2. **How to split the 50%:** suggested 25% participant, 25% challenger.
3. **Aura strength**, see above.
4. Technical: what the second reader of the duel tier does; play test of the deck.

### Suggested steps, after phase 6

1. Saved part of The Ghoul in the draw, tested with 10,000 draws.
2. Tournament deck.
3. Aura, tested against Field Spells, equips, stolen monsters and Convergence.
4. Challenger in the final.
5. Mat and texts.

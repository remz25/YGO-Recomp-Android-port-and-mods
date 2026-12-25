# Fast forward and the buttons of an emulator

For a controller: the Steam Deck, or a pad on the phone. State: 0.21.0. Code: `native/emulator_keys.cpp`.

| Button | What it does |
|---|---|
| R2 held | fast forward (keyboard: 2 or Tab) |
| Y | fast forward on / off |
| L2 held | rewind, a second at a time, up to 20 s (Steam Deck only; keyboard: 1) |
| View (Select) + R1 | saves a state, slot 1 |
| View (Select) + L1 | loads it |
| L3 or R3, or Select + Start | the menu |

A, B, L1, R1, D-pad or left stick, Start and Select are the console's. A corner shows the speed that is really reached, "Rewind", "State saved" and so on.
On the phone without a pad: menu, *Assist Tools*, *Fast-forward*. More slots and the speed (2x-10x, kept for the next start) are there too.

## How it works

- Fast forward, rewind and states are the engine's *Assist Tools*, switched on in `configure()`. Fast forward draws only every 2nd to 10th frame and has no sound.
- While it runs, the game also takes two steps in each frame that has time for it (`native/game_speed.cpp`), so the speed can be up to twice the number chosen. In practice the processor is the limit.
- Whether it runs, and how fast, is seen from the frames between two drawn pictures. That also gives the number to keep: the engine does not store it.
- Y holds down the engine's key "2" in SDL's table of keys: SDL has no call for that.
- While View is down the game sees neither it nor L1 and R1. Select reaches the game when View is let go alone, for 5 frames. View + Start opens the menu as before.
- States and rewinding bring back the save memory of that moment too, tournaments and encounters included. States of an older version of the app do not load after the card patch changed.

## Speed

The Deck app was built with the engine's development settings until 0.20.0. Now: release profile, link-time optimisation and code for the Deck's processor. Without a window, in the build container (Xeon 2.3 GHz):

| Build | Title screen, frames per second |
|---|---|
| 0.20.0 | 129 |
| release profile alone | 129 |
| 0.21.0 | 206 |

The machine's state after 1500 frames is the same in both builds. A profile-guided build brought 5 % more, not worth its need for a ROM while building. PCs need a processor with AVX2.

## Tests

In the container with a virtual controller, picture drawn by the processor.

| Test | Result |
|---|---|
| R2, Y on and off, the corner's sign; in menus and in a duel | PASS, 2.5x there with the simulated graphics card as the limit |
| L2 back through a duel's beginning | PASS |
| View + R1, View + L1 | PASS |
| View alone is Select; the game does not see L1 and R1 with it | PASS: in the deck editor Select changes the deck once, when View is let go, and not after saving. L1 and R1: same code, not seen separately |
| Y while the menu is open does nothing | PASS |
| Chosen speed is there at the next start | PASS |
| Real Steam Deck; a pad on a phone; Fast-forward in the phone's menu | NOT TESTED |

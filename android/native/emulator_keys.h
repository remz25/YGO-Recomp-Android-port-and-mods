#pragma once

namespace gbarecomp { struct RunOptions; class HostOverlay; }

// The controls GBA emulators have beside the console's own buttons, for controllers (Steam Deck, or a pad on a phone):
//   R2 held        fast forward                     (the engine's)
//   Y              fast forward on / off
//   L2 held        rewind                           (the engine's; Steam Deck only)
//   View + R1/L1   save / load a state, slot 1      (View alone is Select, when it is let go)
// research/emulator-controls.md
namespace emulator_keys {

void configure(gbarecomp::RunOptions& opts, bool rewind);

// Before every instruction, and with every drawn picture.
void on_instruction();
void draw(gbarecomp::HostOverlay* overlay);

// True while the game runs fast.
bool fast();

}  // namespace emulator_keys

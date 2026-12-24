#pragma once

namespace gbarecomp { struct RunOptions; }

// Speeds up the duel, menus and text without touching the music: some frames
// run the game's main loop twice, while sound stays on the normal clock.
namespace game_speed {

// Adds the "Game speed" setting to the in-game menu and loads the saved choice.
void configure(gbarecomp::RunOptions& opts);

// Called before every guest instruction, to know when each frame began.
void on_instruction();

// Called while the game waits for the next frame, with r2 = its VBlank flag.
// True when the game may take an extra step now instead of waiting.
bool on_frame_wait();

}  // namespace game_speed

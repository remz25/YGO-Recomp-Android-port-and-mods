#pragma once

// Speeds up the duel, menus and text without touching the music: some frames
// run the game's main loop twice, while sound stays on the normal clock.
namespace game_speed {

// The "Game speed" setting.
inline constexpr const char* kNames[] = {"Original", "1.25x", "1.5x", "2x"};
int choice();
void set_choice(int value);

// Steps the game took so far, for measuring; while it runs fast, every frame that can takes two.
unsigned long long steps();

// Called before every guest instruction, to know when each frame began.
void on_instruction();

// Called while the game waits for the next frame, with r2 = its VBlank flag.
// True when the game may take an extra step now instead of waiting.
bool on_frame_wait();

}  // namespace game_speed

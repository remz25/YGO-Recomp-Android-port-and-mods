#pragma once

// Themes from Worldwide Edition in duels against Yugi, Kaiba, Bakura and the Shadow Encounters' bosses, in place of the game's own
// duel music. They come from music/boss-music.wctmusic, which the player makes from their own ROM (music/make_boss_music.py);
// without that file nothing changes. research/boss-music.md
namespace boss_music {

// Addresses are the European ROM's (BYWP); other releases stay as they are.
void enable_for_europe();

// The "Boss music" setting: 0 the themes, 1 the game's own.
int choice();
void set_choice(int value);

// Before every instruction; works once per emulated frame, also when no picture is drawn.
void on_instruction();

}  // namespace boss_music

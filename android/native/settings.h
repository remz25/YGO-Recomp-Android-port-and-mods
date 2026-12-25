#pragma once

namespace gbarecomp { struct RunOptions; }

// The "Game" section of the in-game menu: game speed, duel effects and card pictures.
namespace settings {

// Adds the settings to the menu and loads the saved choices.
void configure(gbarecomp::RunOptions& opts);

// Adds "Quit game", for systems where the engine's own menu has none. After configure().
void add_quit(gbarecomp::RunOptions& opts, void (*quit)());

}  // namespace settings

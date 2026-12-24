#pragma once
#include <cstdint>

namespace gbarecomp { class HostOverlay; }

namespace card_effects {

// Addresses are the European ROM's (BYWP); other releases stay unanimated.
void enable_for_europe();

// Called before every guest instruction. Starts a card's animation when its
// effect routine is entered, and holds the duel until the strike has landed.
void on_instruction(std::uint32_t pc);

// Draws the running animation over the game picture.
void draw(gbarecomp::HostOverlay* overlay);

}  // namespace card_effects

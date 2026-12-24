#pragma once
#include <cstdint>

namespace gbarecomp { class HostOverlay; }

// Effects for what happens in every duel: summons, attacks, destruction, Life
// Points. They are drawn over the game while it shows the same event itself,
// so the duel never waits for them.
namespace duel_effects {

enum Level { kFull = 0, kShort = 1, kOff = 2 };

// Addresses are the European ROM's (BYWP); other releases stay as they are.
void enable_for_europe();

// The "Duel effects" setting; it counts for the card animations too.
int level();
void set_level(int value);

// Called before every guest instruction.
void on_instruction(std::uint32_t pc);

void draw(gbarecomp::HostOverlay* overlay);

}  // namespace duel_effects

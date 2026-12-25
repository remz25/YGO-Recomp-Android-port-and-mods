#pragma once

#include <cstdint>

// Shows each card's own picture in the small cards of a duel. The game draws
// every face-up card on the field and in the hand with one blank face per kind.
// This hands it a copy of that face with the picture filled in, so cursors,
// menus and the game's own animations keep working on top.
namespace card_art {

void enable_for_europe();

// 0 the picture fills the card, 1 a small picture in the game's own frame.
int picture_size();
void set_picture_size(int choice);

void at_hook(std::uint32_t pc);

// Called before every guest instruction.
inline void on_instruction(std::uint32_t pc) {
    switch (pc) {
        case 0x0807BC10u: case 0x0807BC64u: case 0x0807AB50u:
        case 0x08083F0Cu: case 0x08084610u: case 0x080831DCu: at_hook(pc);
    }
}

}  // namespace card_art

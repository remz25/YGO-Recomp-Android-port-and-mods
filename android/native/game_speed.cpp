#include "game_speed.h"

#include "emulator_keys.h"

#include "runtime_arm.h"

#include <cstdint>

extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" void bus_write_u16(std::uint32_t, std::uint16_t);
extern "C" unsigned long long g_runtime_vblank_starts;

namespace game_speed {
namespace {

constexpr int kPercent[] = {100, 125, 150, 200};
constexpr int kDefault = 1;
constexpr unsigned long long kFrameCycles = 280896;

int chosen = kDefault;
unsigned long long frame = 0, frame_start = 0;
int credit = 0;                 // percent of an extra step owed
unsigned long long taken = 0;
bool settled = false;           // this frame's extra step was decided

}  // namespace

unsigned long long steps() { return taken; }
int choice() { return chosen; }
void set_choice(int value) { chosen = value; }

void on_instruction() {
    if (frame == g_runtime_vblank_starts) return;
    frame = g_runtime_vblank_starts;
    frame_start = g_runtime_cycles;
    ++taken;
    settled = false;
}

bool on_frame_wait() {
    const std::uint32_t flag = g_cpu.R[2];
    if (settled || bus_read_u16(flag) & 1u) return false;      // decided, or already waking up
    settled = true;
    credit = credit >= 100 ? 100 : credit + (emulator_keys::fast() ? 200 : kPercent[chosen]) - 100;
    // A step that ran past half the frame would push the next one over the
    // VBlank and lose the time again, so the extra step waits for a lighter frame.
    if (credit < 100 || g_runtime_cycles - frame_start > kFrameCycles / 2) return false;
    credit -= 100;
    ++taken;
    bus_write_u16(flag, bus_read_u16(flag) | 1u);
    return true;
}

}  // namespace game_speed

#include "game_speed.h"

#include "recomp_runtime_ui.h"
#include "runtime.h"
#include "runtime_arm.h"

#include <cstring>
#include <fstream>
#include <iterator>

extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" void bus_write_u16(std::uint32_t, std::uint16_t);
extern "C" unsigned long long g_runtime_vblank_starts;

namespace game_speed {
namespace {

constexpr char kKey[] = "wct2004.game_speed";
constexpr char kFile[] = "game_speed.txt";      // in the app's private folder
const char* const kNames[] = {"Original", "1.25x", "1.5x", "2x"};
constexpr int kPercent[] = {100, 125, 150, 200};
constexpr int kDefault = 1;
constexpr int kChoices = static_cast<int>(std::size(kPercent));
constexpr unsigned long long kFrameCycles = 280896;

int choice = kDefault;
unsigned long long frame = 0, frame_start = 0;
int credit = 0;                 // percent of an extra step owed
bool settled = false;           // this frame's extra step was decided

const RecompRuntimeUiItem kItem = [] {
    RecompRuntimeUiItem item{};
    item.key = kKey;
    item.section = "Game";
    item.label = "Game speed";
    item.description = "How fast duels, menus and text move. Music keeps its normal speed.";
    item.type = RECOMP_RUNTIME_UI_CHOICE;
    item.maximum = kChoices - 1;
    item.step = 1;
    item.choices = kNames;
    item.choice_count = kChoices;
    return item;
}();

int get(const char* key, int* value) {
    if (std::strcmp(key, kKey)) return 0;
    *value = choice;
    return 1;
}

int set(const char* key, int value) {
    if (std::strcmp(key, kKey) || value < 0 || value >= kChoices) return 0;
    choice = value;
    std::ofstream(kFile) << value << '\n';
    return 1;
}

}  // namespace

void configure(gbarecomp::RunOptions& opts) {
    int saved = 0;
    if (std::ifstream(kFile) >> saved && saved >= 0 && saved < kChoices) choice = saved;
    opts.ui_extra_items = &kItem;
    opts.ui_extra_item_count = 1;
    opts.ui_get = get;
    opts.ui_set = set;
}

void on_instruction() {
    if (frame == g_runtime_vblank_starts) return;
    frame = g_runtime_vblank_starts;
    frame_start = g_runtime_cycles;
    settled = false;
}

bool on_frame_wait() {
    const std::uint32_t flag = g_cpu.R[2];
    if (settled || bus_read_u16(flag) & 1u) return false;      // decided, or already waking up
    settled = true;
    credit = credit >= 100 ? 100 : credit + kPercent[choice] - 100;
    // A step that ran past half the frame would push the next one over the
    // VBlank and lose the time again, so the extra step waits for a lighter frame.
    if (credit < 100 || g_runtime_cycles - frame_start > kFrameCycles / 2) return false;
    credit -= 100;
    bus_write_u16(flag, bus_read_u16(flag) | 1u);
    return true;
}

}  // namespace game_speed

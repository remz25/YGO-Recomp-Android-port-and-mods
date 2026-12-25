#include "emulator_keys.h"

#include "game_speed.h"
#include "gba_bus.h"
#include "host_overlay.h"
#include "runtime.h"
#include "runtime_arm.h"
#include "runtime_bus_bridge.h"

#include <SDL.h>

#include <algorithm>
#include <atomic>
#include <cstdio>
#include <filesystem>
#include <fstream>

extern "C" unsigned long long g_runtime_vblank_starts;

namespace emulator_keys {
namespace {

constexpr char kSpeedFile[] = "fast_forward.txt", kState[] = "roms/wct2004.state1";      // where the engine puts slot 1
constexpr std::uint16_t kSelect = 1u << 2, kR = 1u << 8, kL = 1u << 9;
constexpr int kSelectFrames = 5;

bool started = false;
std::atomic<bool> latched{false}, view{false};
bool view_used = false;
std::atomic<int> select_frames{0};              // View was let go alone: the game now gets Select this long
std::atomic<std::uint32_t> drawn_at{0};         // no pictures of ours: the menu is open, and the buttons are its own

enum class Asked { Nothing, Save, Load };
std::atomic<Asked> asked{Asked::Nothing};
Uint32 asked_at = 0;
std::filesystem::file_time_type state_before{};
unsigned long long epoch_before = 0;

const char* message = nullptr;
Uint32 message_until = 0;
void say(const char* text) { message = text, message_until = SDL_GetTicks() + 1500; }

std::filesystem::file_time_type state_time() {
    std::error_code ec;
    const auto t = std::filesystem::last_write_time(kState, ec);
    return ec ? std::filesystem::file_time_type::min() : t;
}

void press(Asked what) {                        // the engine's own keys for slot 1: Shift+F1 saves, F1 loads
    if (asked != Asked::Nothing) return;
    state_before = state_time(), epoch_before = g_runtime_state_epoch, asked_at = SDL_GetTicks();
    if (what == Asked::Load && state_before == std::filesystem::file_time_type::min()) return say("No saved state yet");
    SDL_Event key{};
    key.type = SDL_KEYDOWN;
    key.key.state = SDL_PRESSED;
    key.key.keysym = {SDL_SCANCODE_F1, SDLK_F1, static_cast<Uint16>(what == Asked::Save ? KMOD_LSHIFT : KMOD_NONE), 0};
    SDL_PushEvent(&key);
    asked = what;
}

int SDLCALL on_event(void*, SDL_Event* event) {
    if (event->type != SDL_CONTROLLERBUTTONDOWN && event->type != SDL_CONTROLLERBUTTONUP) return 1;
    const int button = event->cbutton.button;
    const bool down = event->type == SDL_CONTROLLERBUTTONDOWN, menu = SDL_GetTicks() - drawn_at > 500;
    if (button == SDL_CONTROLLER_BUTTON_BACK) {
        if (down) view = true, view_used = menu;
        else if (view.exchange(false) && !view_used && !menu) select_frames = kSelectFrames;
        return 1;
    }
    if (!down || menu) return 1;
    if (view) {
        view_used = true;
        if (button == SDL_CONTROLLER_BUTTON_RIGHTSHOULDER) press(Asked::Save);
        if (button == SDL_CONTROLLER_BUTTON_LEFTSHOULDER) press(Asked::Load);
    } else if (button == SDL_CONTROLLER_BUTTON_Y) latched = !latched;
    return 1;
}

// What each picture tells: while the engine runs fast it draws only every 2nd to 10th frame.
int stride = 1, same = 0, saved_speed = 0;
unsigned long long frame_drawn = 0, epoch_drawn = 0;
bool running_fast = false;
unsigned long long steps_then = 0;
Uint32 measured_at = 0;
int speed = 0;                                  // tenths of the console's
Uint32 rewound_at = 0;

void watch_speed() {
    const unsigned long long frame = g_runtime_vblank_starts, passed = frame - frame_drawn;
    frame_drawn = frame;
    const Uint32 now = SDL_GetTicks();
    if (epoch_drawn != g_runtime_state_epoch) {                 // another moment was loaded
        epoch_drawn = g_runtime_state_epoch, same = 0;
        if (asked == Asked::Nothing) rewound_at = now;
        return;
    }
    if (passed < 1 || passed > 10) { same = 0; return; }
    same = static_cast<int>(passed) == stride ? same + 1 : 0;
    stride = static_cast<int>(passed);
    if (same < 3) return;
    const bool before = running_fast;
    running_fast = stride > 1;
    if (!running_fast) return;
    if (!before) steps_then = game_speed::steps(), measured_at = now, speed = 0;
    if (now - measured_at >= 500) {
        speed = static_cast<int>((game_speed::steps() - steps_then) * 10000 / ((now - measured_at) * 597 / 10));
        steps_then = game_speed::steps(), measured_at = now;
    }
    if (same == 30 && stride != saved_speed) std::ofstream(kSpeedFile) << (saved_speed = stride) << '\n';
}

void watch_state() {
    const Asked what = asked;
    if (what == Asked::Nothing) return;
    if (what == Asked::Save ? state_time() != state_before : g_runtime_state_epoch != epoch_before) {
        say(what == Asked::Save ? "State saved" : "State loaded");
        asked = Asked::Nothing;
    } else if (SDL_GetTicks() - asked_at > 1500) {
        say(what == Asked::Save ? "Could not save" : "This state does not fit this version");
        asked = Asked::Nothing;
    }
}

}  // namespace

bool fast() { return running_fast; }

void configure(gbarecomp::RunOptions& opts, bool rewind) {
    opts.expose_assist_tools = true;
    std::ifstream(kSpeedFile) >> saved_speed;
    if (saved_speed < 2 || saved_speed > 10) saved_speed = rewind ? 6 : 4;
    opts.assist_fast_forward_multiplier_default = static_cast<std::uint8_t>(saved_speed);
    opts.diagnostic_replay_default = false;                     // a recording of the buttons would miss what is changed here
    if (rewind) opts.rewind_history_seconds = 20;
}

void on_instruction() {
    static unsigned long long frame = 0;
    if (!view && !select_frames) return;
    gba::GbaBus* bus = gbarecomp::active_bus();
    if (!bus) return;
    const std::uint16_t host = bus->io().host_keyinput();       // 0: pressed
    std::uint16_t keys = host;
    if (view) keys |= kSelect | kR | kL;
    else {
        keys &= static_cast<std::uint16_t>(~kSelect);
        if (frame != g_runtime_vblank_starts) {
            frame = g_runtime_vblank_starts;
            if (!--select_frames) keys |= kSelect;
        }
    }
    if (keys != host) bus->io().set_keyinput(keys);
}

void draw(gbarecomp::HostOverlay* overlay) {
    if (!started) started = true, SDL_AddEventWatch(on_event, nullptr);
    const Uint32 now = SDL_GetTicks();
    drawn_at = now;
    // SDL has no call to hold a key. The engine asks SDL's table of keys for "2", its key for fast forward.
    static bool held = false;
    if (latched != held) held = latched, const_cast<Uint8*>(SDL_GetKeyboardState(nullptr))[SDL_SCANCODE_2] = held;
    watch_speed();
    watch_state();

    if (!overlay->text_supported()) return;
    using namespace gbarecomp;
    const auto space = OverlaySpace::Drawable;
    const float size = std::max(18.0f, overlay->drawable_height() / 32.0f), right = overlay->drawable_width() - size;
    char text[48] = "";
    if (now - rewound_at < 600 && rewound_at) std::snprintf(text, sizeof text, "<< Rewind");
    else if (running_fast) std::snprintf(text, sizeof text, speed ? ">> %d.%dx" : ">>", speed / 10, speed % 10);
    else if (message && now < message_until) std::snprintf(text, sizeof text, "%s", message);
    if (!*text) return;
    const float width = overlay->text_width(text, size, space);
    overlay->fill_rect(right - width - size * 0.5f, size * 0.5f, width + size, size * 1.5f, size * 0.3f, {0, 0, 0, 170}, space);
    overlay->text(right, size * 0.7f, size, {255, 233, 168, 255}, text, OverlayAlign::Right, space);
}

}  // namespace emulator_keys

#include "card_art.h"
#include "card_effects.h"
#include "duel_effects.h"
#include "game_entry.h"
#include "game_speed.h"
#include "mod_runtime.h"
#include "runtime_arm.h"
#include "settings.h"
#include "sha1.h"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <string_view>
#include <vector>

namespace {

// Interpret all cartridge and RAM code. BIOS addresses must go through the
// engine's dispatcher: it owns the built-in BIOS (IRQ entry/return, SWIs), and
// interpreting them without a BIOS image runs empty memory and nests IRQs
// until the stack overflows.
//
// The game waits for each frame in a five-instruction loop, which is most of
// what it executes. Generated code would tell the engine about such loops; here
// the hook does. The engine skips ahead only while it can prove nothing changes.
constexpr std::uint8_t kFrameWaitLoop[] = {   // ldrh r1,[r2]; mov r0,r3; and r0,r1; cmp r0,#0; beq
    0x11, 0x88, 0x18, 0x1C, 0x08, 0x40, 0x00, 0x28, 0xFA, 0xD0};
std::uint32_t frame_wait_pc = 0;

int interpret_guest_code(std::uint32_t pc, int) {
    game_speed::on_instruction();
    if (pc == frame_wait_pc && pc) {
        if (!game_speed::on_frame_wait()) runtime_idle_backedge(pc);
    }
    card_effects::on_instruction(pc);
    duel_effects::on_instruction(pc);
    card_art::on_instruction(pc);
    return pc >= 0x4000u;
}

struct Release { const char* sha1; const char* code; const char* region; };
constexpr Release kReleases[] = {
    {"3a7fceffa1405640fe4606e006d272d1af542f2b", "BYWE", "USA"},
    {"97a2e7cf6613538216dc807ae5ed92eaa4b9d7a8", "BYWP", "Europe"},
};
constexpr char kRomPath[] = "roms/wct2004.gba";   // where the setup screen puts it
constexpr char kPatchDir[] = "mods/card-patches";

const Release* find_release(const std::uint8_t* data, std::size_t size) {
    const std::string sha1 = gba::sha1(data, size).hex();
    for (const auto& release : kReleases)
        if (sha1 == release.sha1) return &release;
    return nullptr;
}

std::vector<std::uint8_t> read_file(const std::filesystem::path& path) {
    std::ifstream in(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
}

// The engine checks one SHA-1; name the one of the release the player picked.
// An unknown ROM keeps the config's SHA-1 and is refused by that check.
int select_release(std::vector<std::string>& args, gbarecomp::RunOptions& opts, bool) {
    std::string path = kRomPath;
    for (std::size_t i = 1; i + 1 < args.size(); ++i)
        if (args[i] == "--rom") path = args[i + 1];
    const auto rom = read_file(path);
    if (const Release* release = find_release(rom.data(), rom.size())) {
        const auto loop = std::search(rom.begin(), rom.end(), std::begin(kFrameWaitLoop), std::end(kFrameWaitLoop));
        if (loop != rom.end()) frame_wait_pc = 0x08000000u + static_cast<std::uint32_t>(loop - rom.begin());
        if (std::string_view(release->code) == "BYWP") {
            card_effects::enable_for_europe();
            duel_effects::enable_for_europe();
            card_art::enable_for_europe();
        }
        opts.builtin_rom_sha1 = release->sha1;
        opts.launcher_region = release->region;
        args.insert(args.end(), {"--rom-sha1", release->sha1});
    }
    return -1;
}

// Card offsets differ between releases, so patches live in one folder each:
// mods/card-patches/<game code>. Applies every .ips there (sorted by name) to the in-memory ROM.
// The player's ROM file is never written. Patches may not overlap each other.
gbarecomp::ModRomDataResult apply_card_patches(std::uint8_t* data, std::size_t size,
                                               const char** error) {
    using Result = gbarecomp::ModRomDataResult;
    namespace fs = std::filesystem;
    const Release* release = find_release(data, size);
    if (!release) return Result::Unchanged;
    std::vector<fs::path> files;
    std::error_code ec;
    for (fs::directory_iterator it(fs::path(kPatchDir) / release->code, ec), end; !ec && it != end; it.increment(ec))
        if (it->path().extension() == ".ips") files.push_back(it->path());
    if (files.empty()) return Result::Unchanged;
    std::sort(files.begin(), files.end());

    std::vector<std::vector<std::uint8_t>> patches;
    for (const auto& file : files) {
        patches.push_back(read_file(file));
        std::fprintf(stderr, "[wct2004] card patch: %s\n", file.filename().string().c_str());
    }
    const std::vector<std::uint8_t> before(data, data + size);
    if (!gbarecomp::apply_mod_ips(data, size, patches, release->sha1, nullptr, error))
        return Result::Failed;
    return std::equal(before.begin(), before.end(), data) ? Result::Unchanged : Result::Prepared;
}

void draw_effects(gbarecomp::HostOverlay* overlay) {
    duel_effects::draw(overlay);
    card_effects::draw(overlay);
}

void configure(gbarecomp::RunOptions& opts, bool mobile) {
    g_runtime_force_interp_hook = interpret_guest_code;
    opts.bios_free_supported = true;
    opts.builtin_game_name = "Yu-Gi-Oh! WCT 2004";
    opts.builtin_rom_sha1 = kReleases[0].sha1;
    opts.mod_game_id = "ygo-wct2004";
    opts.prepare_mod_rom_data = apply_card_patches;
    opts.host_overlay = draw_effects;
    settings::configure(opts);
    if (mobile) {
        opts.resume_suspend_state_on_launch = true;
        // Crash guard: after a crash, a forced stop or an empty battery the next launch goes on
        // where the last snapshot was taken. "Quit game" clears it. The Championship relies on this
        // to tell a technical failure from a duel that was left (research/convergence-championship.md).
        opts.autosave_interval_seconds = 30;
        opts.ui_touch_friendly = true;
        opts.touch_pad_default = 1;
        opts.launcher_native_save_managed_externally = true;
    }
}

}  // namespace

namespace gbarecomp {
GameEntry game_entry() { return {configure, select_release}; }
}

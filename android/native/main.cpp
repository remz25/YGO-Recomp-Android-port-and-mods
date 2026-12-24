#include "game_entry.h"
#include "mod_runtime.h"
#include "runtime_arm.h"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

namespace {

// Interpret all cartridge and RAM code. BIOS addresses must go through the
// engine's dispatcher: it owns the built-in BIOS (IRQ entry/return, SWIs), and
// interpreting them without a BIOS image runs empty memory and nests IRQs
// until the stack overflows.
int interpret_guest_code(std::uint32_t pc, int) { return pc >= 0x4000u; }

constexpr char kRomSha1[] = "3a7fceffa1405640fe4606e006d272d1af542f2b";
constexpr char kPatchDir[] = "mods/card-patches";

// Applies every mods/card-patches/*.ips (sorted by name) to the in-memory ROM.
// The player's ROM file is never written. Patches may not overlap each other.
gbarecomp::ModRomDataResult apply_card_patches(std::uint8_t* data, std::size_t size,
                                               const char** error) {
    using Result = gbarecomp::ModRomDataResult;
    namespace fs = std::filesystem;
    std::vector<fs::path> files;
    std::error_code ec;
    for (fs::directory_iterator it(kPatchDir, ec), end; !ec && it != end; it.increment(ec))
        if (it->path().extension() == ".ips") files.push_back(it->path());
    if (files.empty()) return Result::Unchanged;
    std::sort(files.begin(), files.end());

    std::vector<std::vector<std::uint8_t>> patches;
    for (const auto& file : files) {
        std::ifstream in(file, std::ios::binary);
        patches.emplace_back(std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>());
        std::fprintf(stderr, "[wct2004] card patch: %s\n", file.filename().string().c_str());
    }
    const std::vector<std::uint8_t> before(data, data + size);
#ifdef WCT_TEST_ROM_SHA1
    const char* sha1 = WCT_TEST_ROM_SHA1;
#else
    const char* sha1 = kRomSha1;
#endif
    if (!gbarecomp::apply_mod_ips(data, size, patches, sha1, nullptr, error))
        return Result::Failed;
    return std::equal(before.begin(), before.end(), data) ? Result::Unchanged : Result::Prepared;
}

void configure(gbarecomp::RunOptions& opts, bool mobile) {
    g_runtime_force_interp_hook = interpret_guest_code;
    opts.bios_free_supported = true;
    opts.builtin_game_name = "Yu-Gi-Oh! WCT 2004";
#ifdef WCT_TEST_ROM_SHA1
    opts.builtin_rom_sha1 = WCT_TEST_ROM_SHA1;
#else
    opts.builtin_rom_sha1 = kRomSha1;
#endif
    opts.mod_game_id = "ygo-wct2004-us";
    opts.launcher_region = "USA";
    opts.prepare_mod_rom_data = apply_card_patches;
    if (mobile) {
        opts.resume_suspend_state_on_launch = true;
        opts.ui_touch_friendly = true;
        opts.touch_pad_default = 1;
        opts.launcher_native_save_managed_externally = true;
    }
}

}  // namespace

namespace gbarecomp {
GameEntry game_entry() { return {configure, nullptr}; }
}

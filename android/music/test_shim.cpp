// For music/test_boss_music.py: native/boss_music.cpp and the engine's own mixer, on another emulator's memory.
#include "../native/boss_music.cpp"

namespace { std::uint8_t* inner; }
extern "C" {
unsigned long long g_runtime_vblank_starts = 0;
std::uint8_t bus_read_u8(std::uint32_t at) { return inner[at & 0x7FFF]; }
std::uint16_t bus_read_u16(std::uint32_t at) { return static_cast<std::uint16_t>(bus_read_u8(at) | bus_read_u8(at + 1) << 8); }
std::uint32_t bus_read_u32(std::uint32_t at) { return bus_read_u16(at) | static_cast<std::uint32_t>(bus_read_u16(at + 2)) << 16; }
void bus_write_u8(std::uint32_t at, std::uint8_t v) { inner[at & 0x7FFF] = v; }

void shim_start(std::uint8_t* inner_ram) { inner = inner_ram; boss_music::enable_for_europe(); }
void shim_frame() { ++g_runtime_vblank_starts; boss_music::on_instruction(); }
void shim_setting(int v) { boss_music::set_choice(v); }
int shim_theme() { return boss_music::playing; }
int shim_theme_of(int opponent, int boss) { return boss_music::theme_of(opponent, boss); }
void shim_mix(std::int16_t* pcm, std::size_t frames) { gba_mod_audio_mix_stereo_at_rate(pcm, frames, 32768); }
void shim_snapshot_loaded() { gba_mod_audio_on_savestate_load(); }
}

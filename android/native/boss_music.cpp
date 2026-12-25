#include "boss_music.h"

#include "mod_audio.h"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <vector>

extern "C" std::uint8_t bus_read_u8(std::uint32_t);
extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" std::uint32_t bus_read_u32(std::uint32_t);
extern "C" void bus_write_u8(std::uint32_t, std::uint8_t);
extern "C" unsigned long long g_runtime_vblank_starts;

// The engine hands out its one audio stream only between these two, meant for plugins of mod packages. The game's own host code needs
// it without a package: clips, the other way, can neither be faded nor read piece by piece.
namespace gbarecomp::mod_audio_engine_private {
void begin_stream_activation();
void end_stream_activation();
}  // namespace gbarecomp::mod_audio_engine_private

namespace boss_music {
namespace {

constexpr char kFile[] = "music/boss-music.wctmusic";

// The game's sound driver: flags (0x80 a song plays), its number, the music's volume 0-16 and the volume it moves to.
constexpr std::uint32_t kFlags = 0x030056ACu, kSong = 0x030056B2u, kVolume = 0x030056C1u, kVolumeGoal = 0x030056C3u;
constexpr int kFirstDuelSong = 1, kLastDuelSong = 6;            // the table at 0x08C42DFC, by opponent
constexpr std::uint32_t kOpponent = 0x030046F0u, kMode = 0x03000290u;
constexpr std::uint32_t kEncounters = 0x08DA0000u, kEncountersEnd = 0x08DA8000u;   // code of the Shadow Encounters and the Duelist Cup

enum Theme { kNone = -1, kYugi, kKaiba, kBakura, kThemes };

Theme theme_of(int opponent, bool boss_duel) {
    switch (opponent) {
    case 5: case 28: return kYugi;                              // Yugi, Yami Yugi
    case 22: return kKaiba;
    case 3: case 25: return kBakura;                            // Bakura, Yami Bakura
    }
    if (!boss_duel) return kNone;
    switch (opponent) {
    case 10: case 11: case 13: return kYugi;                    // Mako, Mai, Joey
    case 14: case 20: return kKaiba;                            // Pegasus, Ishizu
    case 8: case 16: case 26: return kBakura;                   // Weevil, Rare Hunter, Yami Marik
    }
    return kNone;
}

// ---- the file: "WCTM", version 1, 3, CRC-32 of all that follows; for each theme offset and samples; IMA ADPCM, 32768 Hz ----

std::vector<std::uint8_t> file;
struct Track { std::uint32_t at, samples; };
std::array<Track, kThemes> tracks{};

std::uint32_t word(std::size_t at) {
    return file[at] | file[at + 1] << 8 | file[at + 2] << 16 | static_cast<std::uint32_t>(file[at + 3]) << 24;
}

bool load() {
    if (!file.empty()) return true;
    std::ifstream in(kFile, std::ios::binary);
    if (!in) return false;
    file.assign(std::istreambuf_iterator<char>(in), {});
    bool good = file.size() > 16 + 8 * kThemes && word(0) == 0x4D544357u && word(4) == 1 && word(8) == kThemes;
    if (good) {
        std::uint32_t crc = ~0u;
        for (std::size_t i = 16; i < file.size(); ++i) {
            crc ^= file[i];
            for (int k = 0; k < 8; ++k) crc = crc >> 1 ^ (crc & 1 ? 0xEDB88320u : 0);
        }
        good = ~crc == word(12);
    }
    for (std::size_t i = 0; good && i < kThemes; ++i) {
        tracks[i] = {word(16 + 8 * i), word(20 + 8 * i)};
        good = tracks[i].samples > 32768 && tracks[i].at + (static_cast<std::uint64_t>(tracks[i].samples) + 1) / 2 <= file.size();
    }
    std::fprintf(stderr, "[wct2004] boss music: %s\n", good ? "ready" : "the file is damaged");
    if (!good) file.clear();
    return good;
}

// ---- playing ----

constexpr int kSteps[] = {
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209,
    230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749,
    3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385,
    24623, 27086, 29794, 32767};

constexpr int kFull = 1 << 15;
constexpr int kGainPercent = 70;                                // about as loud as the game's own duel music

int setting = 0;
bool enabled = false;
GBAModAudioStream stream = GBA_MOD_AUDIO_STREAM_INVALID;
Theme playing = kNone;
std::uint32_t position = 0;
int value = 0, before = 0, index = 40;                          // decoder; `before`: the sample before, for the step from 32768 to 65536 Hz
bool between = false;
int volume = kFull, fade = 0;                                   // fade: taken off the volume with every sample

void next_sample() {
    const Track& t = tracks[playing];
    if (position == t.samples) position = 0;
    if (!position) value = 0, index = 40;
    const int code = file[t.at + position / 2] >> (position & 1 ? 4 : 0) & 15, step = kSteps[index];
    const int change = (step >> 3) + (code & 4 ? step : 0) + (code & 2 ? step >> 1 : 0) + (code & 1 ? step >> 2 : 0);
    before = value;
    value = std::clamp(code & 8 ? value - change : value + change, -32768, 32767);
    index = std::clamp(index + (code & 4 ? 2 * (code & 3) + 2 : -1), 0, 88);
    ++position;
}

std::size_t read(void*, std::int16_t* out, std::size_t frames) {
    for (std::size_t i = 0; i < frames; ++i) {
        if (playing == kNone || volume <= 0) {
            playing = kNone;
            return i;
        }
        if (!between) next_sample();
        const int sample = between ? value : (before + value) / 2;
        between = !between;
        out[i] = static_cast<std::int16_t>(static_cast<std::int64_t>(sample) * volume / kFull);
        volume -= fade;
    }
    return frames;
}

void keep_playing() {                                           // a loaded snapshot stops the stream: then it goes on with the next frame
    if (!gba_mod_audio_stream_set_enabled(stream, 1)) {
        gbarecomp::mod_audio_engine_private::begin_stream_activation();
        stream = gba_mod_audio_stream_register_s16_mono(read, nullptr);
        gbarecomp::mod_audio_engine_private::end_stream_activation();
        gba_mod_audio_stream_set_enabled(stream, 1);
    }
    gba_mod_audio_stream_play(stream, kGainPercent);
}

void fade_out(float seconds) {
    fade = std::max(fade, static_cast<int>(kFull / (seconds * GBA_MOD_AUDIO_SAMPLE_RATE)) + 1);
}

void frame();

}  // namespace

void on_instruction() {
    static unsigned long long seen = 0;
    if (!enabled || seen == g_runtime_vblank_starts) return;
    seen = g_runtime_vblank_starts;
    frame();
}

void enable_for_europe() { enabled = true; }
int choice() { return setting; }
void set_choice(int value) { setting = value; }

namespace {

void frame() {
    const bool on = bus_read_u8(kFlags) & 0x80;
    const int song = static_cast<std::int16_t>(bus_read_u16(kSong));
    Theme theme = kNone;
    if (on && song >= kFirstDuelSong && song <= kLastDuelSong) {
        const std::uint32_t mode = bus_read_u32(kMode);
        theme = theme_of(bus_read_u8(kOpponent) >> 1 & 31, mode >= kEncounters && mode < kEncountersEnd);
    }
    static Theme last = kNone;
    static bool ready = false;
    if (theme != last) ready = theme != kNone && !setting && load();
    last = theme;
    if (theme != kNone && !setting && ready) {
        const bool ends = !bus_read_u8(kVolumeGoal);            // the game fades its music out
        bus_write_u8(kVolume, 0);                               // only the music: the driver plays effects at a volume of their own
        if (!ends && (playing != theme || fade)) {
            playing = theme;
            position = 0, between = false, volume = kFull, fade = 0;
        } else if (ends) fade_out(1.0f);
    } else if (playing != kNone) fade_out(on ? 0.25f : 1.0f);    // the next song has begun, or silence
    if (playing != kNone) keep_playing();
}

}  // namespace

}  // namespace boss_music

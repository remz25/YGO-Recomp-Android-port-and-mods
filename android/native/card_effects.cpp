#include "card_effects.h"

#include "host_overlay.h"
#include "mod_audio.h"
#include "runtime_arm.h"

#include <algorithm>
#include <cmath>
#include <vector>

extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" std::uint8_t bus_read_u8(std::uint32_t);
extern "C" unsigned long long g_runtime_vblank_starts;

namespace card_effects {
namespace {

using gbarecomp::HostOverlay;
using gbarecomp::OverlayColor;
using gbarecomp::OverlayPoint;
constexpr auto kView = gbarecomp::OverlaySpace::View;

// Effect routine: r0 = effect {u16 card; u8 bit0 = player; ...; u8 at 4, bit 2 = negated}.
// It is called once a frame until it stops returning 0x80.
constexpr std::uint32_t kRaigeki = 0x08042CB0u;
constexpr std::uint32_t kCallAgain = 0x80u;
constexpr std::uint32_t kMonsterZones = 0x0201BFD0u, kPlayerSize = 0x13C4u, kZoneSize = 0x98u;

constexpr int kHold = 46;          // frames the duel waits
constexpr int kLength = 66;        // frames drawn; the tail covers the game's explosion
constexpr int kStrike = 8;         // first bolt
constexpr int kStagger = 4;        // between bolts
constexpr unsigned long long kSameCard = 120;   // calls closer together belong to one activation

bool enabled = false;
unsigned long long started = 0, last_call = 0;
bool running = false, called = false;
int target_player = 0;
std::vector<float> targets;        // x of each monster struck

int age() { return static_cast<int>(g_runtime_vblank_starts - started); }

float noise(std::uint32_t seed) {   // repeatable, -1..1
    seed = (seed ^ 61u) ^ (seed >> 16); seed *= 9u; seed ^= seed >> 4;
    seed *= 0x27D4EB2Du; seed ^= seed >> 15;
    return static_cast<float>(seed & 0xFFFFu) / 32767.5f - 1.0f;
}

void play_thunder() {
    static GBAModAudioClip clip = GBA_MOD_AUDIO_CLIP_INVALID;
    if (clip != GBA_MOD_AUDIO_CLIP_INVALID && gba_mod_audio_set_enabled(clip, 1) &&
        gba_mod_audio_play(clip, 100, 0)) return;
    constexpr int kRate = GBA_MOD_AUDIO_SAMPLE_RATE;
    std::vector<std::int16_t> pcm(kRate * 5 / 4);
    float low = 0, mid = 0;
    for (std::size_t i = 0; i < pcm.size(); ++i) {
        const float t = static_cast<float>(i) / kRate - kStrike / 60.0f;
        if (t < 0) continue;
        const float white = noise(static_cast<std::uint32_t>(i) + 77u);
        low += (white - low) * 0.012f;
        mid += (white - mid) * 0.16f;
        const float crack = white * std::exp(-t * 26.0f) * 0.55f + mid * std::exp(-t * 9.0f) * 0.75f;
        const float rumble = low * 5.0f * std::exp(-t * 2.9f) * (0.8f + 0.2f * std::sin(t * 47.0f));
        const float end = std::min(1.0f, static_cast<float>(pcm.size() - i) / (kRate / 10.0f));
        pcm[i] = static_cast<std::int16_t>(std::clamp((crack + rumble) * end, -1.0f, 1.0f) * 15000.0f);
    }
    clip = gba_mod_audio_register_pcm_s16_mono(pcm.data(), static_cast<std::uint32_t>(pcm.size()), kRate);
    if (clip != GBA_MOD_AUDIO_CLIP_INVALID && gba_mod_audio_set_enabled(clip, 1)) gba_mod_audio_play(clip, 100, 0);
}

void start(std::uint32_t effect) {
    target_player = 1 - (bus_read_u8(effect + 2) & 1);
    targets.clear();
    for (int zone = 0; zone < 5; ++zone) {
        const auto card = bus_read_u16(kMonsterZones + target_player * kPlayerSize + zone * kZoneSize);
        // Zones run left to right for you and right to left for the opponent.
        if (card & 0x7FFF) targets.push_back(target_player ? 184.0f - 32.0f * zone : 56.0f + 32.0f * zone);
    }
    std::sort(targets.begin(), targets.end());
    running = !targets.empty();
    started = g_runtime_vblank_starts;
    if (running) play_thunder();
}

void bolt(HostOverlay& o, float x0, float y0, float x1, float y1, float width, float alpha, std::uint32_t seed) {
    constexpr int kPoints = 10;
    OverlayPoint p[kPoints];
    const float sway = std::hypot(x1 - x0, y1 - y0) * 0.09f;
    for (int i = 0; i < kPoints; ++i) {
        const float t = static_cast<float>(i) / (kPoints - 1);
        const float off = (i == 0 || i == kPoints - 1) ? 0.0f : noise(seed + i * 31u) * sway;
        p[i] = {x0 + (x1 - x0) * t + off, y0 + (y1 - y0) * t};
    }
    const auto a = [alpha](float v) { return static_cast<std::uint8_t>(std::clamp(v * alpha, 0.0f, 255.0f)); };
    o.polyline(p, kPoints, width * 5.0f, {90, 110, 255, a(45)}, kView);
    o.polyline(p, kPoints, width * 2.6f, {140, 180, 255, a(110)}, kView);
    o.polyline(p, kPoints, width, {255, 255, 255, a(255)}, kView);
    if (width < 1.5f) return;
    for (int i : {3, 5, 7}) {
        const float side = noise(seed + i * 57u);
        bolt(o, p[i].x, p[i].y, p[i].x + side * 26.0f, p[i].y + 9.0f + std::abs(side) * 9.0f, width * 0.42f, alpha * 0.8f, seed + i * 101u);
    }
}

void draw_raigeki(HostOverlay& o) {
    const int t = age();
    const float w = static_cast<float>(o.view_width()), h = static_cast<float>(o.view_height());
    const float left = (w - 240.0f) / 2.0f;     // the GBA picture is centred in a wider view
    const float ground = target_player ? 47.0f : 111.0f;
    const auto wash = [&](OverlayColor c) { if (c.a) o.fill_rect(0, 0, w, h, 0, c, kView); };

    const float dark = std::clamp(std::min(t / 6.0f, (kLength - t) / 16.0f), 0.0f, 1.0f);
    wash({8, 6, 40, static_cast<std::uint8_t>(150 * dark)});
    // One flash for the whole strike: repeated full-screen flashes can trigger seizures.
    const float flash = t < kStrike ? 0.0f : std::exp(-(t - kStrike) / 5.0f);
    wash({225, 232, 255, static_cast<std::uint8_t>(175 * flash)});

    for (std::size_t i = 0; i < targets.size(); ++i) {
        const int hit = t - kStrike - static_cast<int>(i) * kStagger;
        if (hit < 0) continue;
        const float x = left + targets[i];
        const float fade = std::clamp((kHold - kStrike - i * kStagger + 4.0f - hit) / 10.0f, 0.0f, 1.0f);
        const auto seed = static_cast<std::uint32_t>(started * 7 + i * 1009 + hit / 3 * 13);
        if (fade > 0) {
            const float glow = 11.0f + 2.0f * noise(seed);
            o.fill_circle(x, ground, glow * 1.7f, {80, 110, 255, static_cast<std::uint8_t>(50 * fade)}, kView);
            o.fill_circle(x, ground, glow, {170, 200, 255, static_cast<std::uint8_t>(110 * fade)}, kView);
            o.fill_circle(x, ground, glow * 0.5f, {255, 255, 255, static_cast<std::uint8_t>(210 * fade)}, kView);
            bolt(o, x + noise(seed / 13u + 5u) * 22.0f, -4.0f, x, ground, 2.2f, fade, seed);
        }
        const float ring = hit / 18.0f;
        if (ring < 1) o.stroke_circle(x, ground, 6.0f + 26.0f * ring, 1.6f, {200, 220, 255, static_cast<std::uint8_t>(200 * (1 - ring))}, kView);
        const float s = hit / 30.0f;
        for (int k = 0; s < 1 && k < 9; ++k) {     // sparks
            const float vx = noise(k * 17u + i * 5u + 3u) * 34.0f, vy = -26.0f - 16.0f * std::abs(noise(k * 29u + 11u));
            o.fill_circle(x + vx * s, ground + vy * s + 62.0f * s * s, 1.3f * (1 - s) + 0.3f, {255, 240, 170, static_cast<std::uint8_t>(255 * (1 - s))}, kView);
        }
    }
}

}  // namespace

void enable_for_europe() { enabled = true; }

void on_instruction(std::uint32_t pc) {
    if (pc != kRaigeki || !enabled) return;
    const std::uint32_t effect = g_cpu.R[0];
    if (bus_read_u8(effect + 4) & 4) return;
    const auto now = g_runtime_vblank_starts;
    // The routine is called again after each monster it destroys. An earlier
    // time than the last call means a save state was loaded.
    const bool same = called && now >= last_call && now - last_call < kSameCard;
    called = true;
    last_call = now;
    if (!same) start(effect);
    if (running && age() < kHold) {     // skip the routine, ask to be called next frame
        g_cpu.R[0] = kCallAgain;
        g_cpu.R[15] = g_cpu.R[14] & ~1u;
    }
}

void draw(HostOverlay* overlay) {
    if (!running) return;
    const int t = age();
    if (t < 0 || t >= kLength) { running = false; return; }
    draw_raigeki(*overlay);
}

}  // namespace card_effects

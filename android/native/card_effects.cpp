#include "card_effects.h"

#include "host_overlay.h"
#include "mod_audio.h"
#include "runtime_arm.h"

#include <algorithm>
#include <cmath>
#include <iterator>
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
// It is called once a step until it stops returning 0x80.
constexpr std::uint32_t kCallAgain = 0x80u;
constexpr std::uint32_t kMonsterZones = 0x0201BFD0u, kPlayerSize = 0x13C4u, kZoneSize = 0x98u;
constexpr float kRow[2] = {111.0f, 47.0f};      // screen y of your and the opponent's monsters
constexpr float kPi = 3.14159265f;
constexpr unsigned long long kSameCard = 120;   // calls closer together belong to one activation

struct Animation {
    std::uint32_t routine;
    int strike;                     // frame of the main hit; sounds are timed to it
    int hold;                       // frames the duel waits
    int length;                     // frames drawn; the tail covers the game's own effect
    void (*draw)(HostOverlay&, int frame);
    float (*sound)(float seconds, std::uint32_t sample);    // -1..1, seconds from the strike
    float sound_seconds;
    GBAModAudioClip clip;
};

struct Target { float x, y; int player; };

bool enabled = false;
unsigned long long started = 0, last_call = 0;
Animation* running = nullptr;      // being drawn
Animation* active = nullptr;       // whose routine was called last
int caster = 0;
std::vector<Target> monsters;

int age() { return static_cast<int>(g_runtime_vblank_starts - started); }

float noise(std::uint32_t seed) {   // repeatable, -1..1
    seed = (seed ^ 61u) ^ (seed >> 16); seed *= 9u; seed ^= seed >> 4;
    seed *= 0x27D4EB2Du; seed ^= seed >> 15;
    return static_cast<float>(seed & 0xFFFFu) / 32767.5f - 1.0f;
}

std::uint8_t alpha(float v) { return static_cast<std::uint8_t>(std::clamp(v, 0.0f, 255.0f)); }
float unit(float v) { return std::clamp(v, 0.0f, 1.0f); }
float ease(float v) { v = unit(v); return v * v * (3.0f - 2.0f * v); }

// One-pole filters for the sound generators; reset when a clip is built.
float low = 0, mid = 0;

float thunder(float t, std::uint32_t sample) {
    if (t < 0) return 0;
    const float white = noise(sample + 77u);
    low += (white - low) * 0.012f;
    mid += (white - mid) * 0.16f;
    return white * std::exp(-t * 26.0f) * 0.55f + mid * std::exp(-t * 9.0f) * 0.75f +
           low * 5.0f * std::exp(-t * 2.9f) * (0.8f + 0.2f * std::sin(t * 47.0f));
}

// A drone that sinks while the hole grows, then a deep thud as it collapses.
float black_hole(float t, std::uint32_t sample) {
    low += (noise(sample + 9u) - low) * 0.02f;
    if (t < 0) {
        const float u = t + 0.9f, swell = unit(u / 0.7f);
        const float phase = 2 * kPi * (150.0f * u - 55.0f * u * u);
        return swell * (0.38f * std::sin(phase) + 0.2f * std::sin(phase * 1.51f) + low * 2.4f);
    }
    return std::exp(-t * 5.0f) * (0.9f * std::sin(2 * kPi * (34.0f * t + 5.0f * (1 - std::exp(-t * 14.0f)))) + low * 2.0f);
}

float wind(float t, std::uint32_t sample) {
    const float white = noise(sample + 31u);
    const float whistle = 0.035f + 0.03f * std::sin(t * 9.0f) + 0.02f * std::sin(t * 23.0f);
    low += (white - low) * whistle;
    mid += (low - mid) * 0.01f;
    return (low - mid) * 2.6f * ease((t + 0.35f) / 0.45f) * (1 - ease((t - 0.35f) / 0.6f));
}

float chime(float t, std::uint32_t) {
    constexpr float kNotes[] = {523.25f, 659.26f, 783.99f, 1046.5f, 1318.5f};
    float v = 0;
    for (int i = 0; i < 5; ++i) {
        const float u = t + 0.42f - i * 0.105f;
        if (u < 0) continue;
        const float f = 2 * kPi * kNotes[i] * u;
        v += std::min(1.0f, u * 200.0f) * std::exp(-u * 3.2f) *
             (0.20f * std::sin(f) + 0.07f * std::sin(f * 2.01f) + 0.04f * std::sin(f * 3.98f) * std::exp(-u * 6.0f));
    }
    return v;
}

void play_sound(Animation& a) {
    const auto play = [&a] {
        return a.clip != GBA_MOD_AUDIO_CLIP_INVALID && gba_mod_audio_set_enabled(a.clip, 1) &&
               gba_mod_audio_play(a.clip, 100, 0);
    };
    if (play()) return;
    constexpr float kRate = GBA_MOD_AUDIO_SAMPLE_RATE;
    std::vector<std::int16_t> pcm(static_cast<std::size_t>(kRate * a.sound_seconds));
    low = mid = 0;
    for (std::size_t i = 0; i < pcm.size(); ++i) {
        const float v = a.sound(static_cast<float>(i) / kRate - a.strike / 60.0f, static_cast<std::uint32_t>(i));
        const float end = std::min(1.0f, static_cast<float>(pcm.size() - i) / (kRate / 10.0f));
        pcm[i] = static_cast<std::int16_t>(std::clamp(v * end, -1.0f, 1.0f) * 15000.0f);
    }
    a.clip = gba_mod_audio_register_pcm_s16_mono(pcm.data(), static_cast<std::uint32_t>(pcm.size()), GBA_MOD_AUDIO_SAMPLE_RATE);
    play();
}

void start(Animation& a, std::uint32_t effect) {
    caster = bus_read_u8(effect + 2) & 1;
    monsters.clear();
    for (int player = 0; player < 2; ++player)
        for (int zone = 0; zone < 5; ++zone) {
            const auto card = bus_read_u16(kMonsterZones + player * kPlayerSize + zone * kZoneSize);
            // Zones run left to right for you and right to left for the opponent.
            if (card & 0x7FFF) monsters.push_back({player ? 184.0f - 32.0f * zone : 56.0f + 32.0f * zone, kRow[player], player});
        }
    std::sort(monsters.begin(), monsters.end(), [](const Target& l, const Target& r) { return l.x < r.x; });
    running = &a;
    started = g_runtime_vblank_starts;
    play_sound(a);
}

// The GBA picture is centred when the view is wider than 240 pixels.
float left_edge(const HostOverlay& o) { return (static_cast<float>(o.view_width()) - 240.0f) / 2.0f; }

void wash(HostOverlay& o, OverlayColor c) {
    if (c.a) o.fill_rect(0, 0, static_cast<float>(o.view_width()), static_cast<float>(o.view_height()), 0, c, kView);
}

// Darkens the field for `length` frames, fading in and out.
void dim(HostOverlay& o, int t, int length, OverlayColor c) {
    c.a = alpha(c.a * unit(std::min(t / 6.0f, (length - t) / 16.0f)));
    wash(o, c);
}

void ellipse(HostOverlay& o, float cx, float cy, float rx, float ry, float from, float turns, float width, OverlayColor c) {
    constexpr int kPoints = 25;
    OverlayPoint p[kPoints];
    for (int i = 0; i < kPoints; ++i) {
        const float a = 2 * kPi * (from + turns * i / (kPoints - 1));
        p[i] = {cx + std::cos(a) * rx, cy + std::sin(a) * ry};
    }
    o.polyline(p, kPoints, width, c, kView);
}

void bolt(HostOverlay& o, float x0, float y0, float x1, float y1, float width, float strength, std::uint32_t seed) {
    constexpr int kPoints = 10;
    OverlayPoint p[kPoints];
    const float sway = std::hypot(x1 - x0, y1 - y0) * 0.09f;
    for (int i = 0; i < kPoints; ++i) {
        const float t = static_cast<float>(i) / (kPoints - 1);
        const float off = (i == 0 || i == kPoints - 1) ? 0.0f : noise(seed + i * 31u) * sway;
        p[i] = {x0 + (x1 - x0) * t + off, y0 + (y1 - y0) * t};
    }
    const auto a = [strength](float v) { return alpha(v * strength); };
    o.polyline(p, kPoints, width * 5.0f, {90, 110, 255, a(45)}, kView);
    o.polyline(p, kPoints, width * 2.6f, {140, 180, 255, a(110)}, kView);
    o.polyline(p, kPoints, width, {255, 255, 255, a(255)}, kView);
    if (width < 1.5f) return;
    for (int i : {3, 5, 7}) {
        const float side = noise(seed + i * 57u);
        bolt(o, p[i].x, p[i].y, p[i].x + side * 26.0f, p[i].y + 9.0f + std::abs(side) * 9.0f, width * 0.42f, strength * 0.8f, seed + i * 101u);
    }
}

constexpr int kRaigekiStrike = 8, kRaigekiHold = 46, kRaigekiLength = 66;

void draw_raigeki(HostOverlay& o, int t) {
    constexpr int kStagger = 4;     // frames between bolts
    const float left = left_edge(o);
    dim(o, t, kRaigekiLength, {8, 6, 40, 150});
    // One flash for the whole strike: repeated full-screen flashes can trigger seizures.
    if (t >= kRaigekiStrike) wash(o, {225, 232, 255, alpha(175 * std::exp(-(t - kRaigekiStrike) / 5.0f))});

    int i = -1;
    for (const Target& m : monsters) {
        if (m.player == caster) continue;
        ++i;
        const int hit = t - kRaigekiStrike - i * kStagger;
        if (hit < 0) continue;
        const float x = left + m.x;
        const float fade = unit((kRaigekiHold - kRaigekiStrike - i * kStagger + 4.0f - hit) / 10.0f);
        const auto seed = static_cast<std::uint32_t>(started * 7 + i * 1009 + hit / 3 * 13);
        if (fade > 0) {
            const float glow = 11.0f + 2.0f * noise(seed);
            o.fill_circle(x, m.y, glow * 1.7f, {80, 110, 255, alpha(50 * fade)}, kView);
            o.fill_circle(x, m.y, glow, {170, 200, 255, alpha(110 * fade)}, kView);
            o.fill_circle(x, m.y, glow * 0.5f, {255, 255, 255, alpha(210 * fade)}, kView);
            bolt(o, x + noise(seed / 13u + 5u) * 22.0f, -4.0f, x, m.y, 2.2f, fade, seed);
        }
        const float ring = hit / 18.0f;
        if (ring < 1) o.stroke_circle(x, m.y, 6.0f + 26.0f * ring, 1.6f, {200, 220, 255, alpha(200 * (1 - ring))}, kView);
        const float s = hit / 30.0f;
        for (int k = 0; s < 1 && k < 9; ++k) {     // sparks
            const float vx = noise(k * 17u + i * 5u + 3u) * 34.0f, vy = -26.0f - 16.0f * std::abs(noise(k * 29u + 11u));
            o.fill_circle(x + vx * s, m.y + vy * s + 62.0f * s * s, 1.3f * (1 - s) + 0.3f, {255, 240, 170, alpha(255 * (1 - s))}, kView);
        }
    }
}

constexpr int kHoleStrike = 54, kHoleHold = 60, kHoleLength = 80;

void draw_dark_hole(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120.0f, cy = 79.0f;
    dim(o, t, kHoleLength, {14, 2, 30, 185});
    // Grows, wobbles, then falls in on itself.
    const float size = ease(t / 26.0f) * (1 - ease((t - 44.0f) / (kHoleStrike - 44.0f)));
    const float r = 27.0f * size * (1 + 0.04f * std::sin(t * 0.7f));
    const float spin = t * 0.021f + t * t * 0.00022f;

    if (size > 0.02f) {
        for (int k = 5; k >= 1; --k) o.fill_circle(cx, cy, r * (1 + k * 0.28f), {110, 40, 200, alpha(26 * size)}, kView);
        for (int arm = 0; arm < 7; ++arm) {
            constexpr int kPoints = 20;
            OverlayPoint p[kPoints];
            for (int i = 0; i < kPoints; ++i) {
                const float u = static_cast<float>(i) / (kPoints - 1);
                const float a = 2 * kPi * (arm / 7.0f + spin + 0.42f * u);
                const float d = r * (3.1f - 2.05f * u);
                p[i] = {cx + std::cos(a) * d * 1.25f, cy + std::sin(a) * d * 0.8f};
            }
            const bool warm = arm % 3 == 0;
            const OverlayColor c = warm ? OverlayColor{255, 150, 210, 255} : OverlayColor{150, 110, 255, 255};
            o.polyline(p, kPoints, 5.0f * size, {c.r, c.g, c.b, alpha(45 * size)}, kView);
            o.polyline(p + 5, kPoints - 5, 1.6f, {c.r, c.g, c.b, alpha(190 * size)}, kView);
        }
        // Shards torn off every monster on the field.
        for (const Target& m : monsters)
            for (int k = 0; k < 6; ++k) {
                const float u = (t - 8 - k * 5) / 24.0f;
                if (u <= 0 || u >= 1) continue;
                const float x0 = left_edge(o) + m.x + noise(k * 13u + 1u) * 10.0f - cx, y0 = m.y + noise(k * 7u + 2u) * 12.0f - cy;
                const auto at = [&](float v) {
                    const float turn = 2.4f * v * v, d = 1 - v * v;
                    return OverlayPoint{cx + (x0 * std::cos(turn) - y0 * std::sin(turn)) * d, cy + (x0 * std::sin(turn) + y0 * std::cos(turn)) * d};
                };
                const OverlayPoint a = at(u), b = at(std::max(0.0f, u - 0.09f));
                o.line(a.x, a.y, b.x, b.y, 2.2f * (1 - u) + 0.6f, {230, 210, 255, alpha(230 * std::min(1.0f, u * 5))}, kView);
            }
        o.fill_circle(cx, cy, r + 1.5f, {255, 235, 255, alpha(230 * size)}, kView);
        o.fill_circle(cx, cy, r, {4, 0, 10, 255}, kView);
        ellipse(o, cx, cy, r * 0.82f, r * 0.82f, spin * 1.7f, 0.3f, 1.0f, {120, 70, 200, alpha(160 * size)});
        ellipse(o, cx, cy, r * 0.6f, r * 0.6f, spin * 2.3f + 0.5f, 0.35f, 0.8f, {90, 50, 170, alpha(140 * size)});
    }
    const int hit = t - kHoleStrike;
    if (hit >= 0) {
        const float u = hit / 24.0f, fade = unit(1 - u);
        wash(o, {190, 150, 255, alpha(110 * std::exp(-hit / 5.0f))});
        o.fill_circle(cx, cy, 9.0f * std::exp(-hit / 4.0f), {255, 255, 255, 255}, kView);
        ellipse(o, cx, cy, 150.0f * ease(u), 96.0f * ease(u), 0, 1, 5.0f * fade + 0.5f, {200, 160, 255, alpha(200 * fade)});
        ellipse(o, cx, cy, 105.0f * ease(u), 67.0f * ease(u), 0, 1, 2.0f, {255, 240, 255, alpha(200 * fade)});
    }
}

constexpr int kStormStrike = 28, kStormHold = 58, kStormLength = 76;

void draw_heavy_storm(HostOverlay& o, int t) {
    const float w = static_cast<float>(o.view_width()), left = left_edge(o);
    dim(o, t, kStormLength, {18, 34, 44, 150});
    const float strength = ease(t / 12.0f) * (1 - ease((t - 56.0f) / 18.0f));
    const auto wrap = [](float v, float span) { return v - span * std::floor(v / span); };

    for (std::uint32_t k = 0; k < 30; ++k) {        // gusts
        constexpr int kPoints = 9;
        const float depth = 0.5f + 0.5f * std::abs(noise(k * 3u + 1u));
        const float length = 40.0f + 50.0f * depth;
        const float head = wrap(noise(k + 90u) * 400.0f + t * 9.5f * depth, w + length) ;
        const float y = 80.0f + noise(k * 11u + 5u) * 84.0f;
        OverlayPoint p[kPoints];
        for (int i = 0; i < kPoints; ++i) {
            const float x = head - length * i / (kPoints - 1);
            p[i] = {x, y + std::sin(x * 0.045f + k) * 4.0f};
        }
        o.polyline(p, kPoints, 0.7f + depth, {215, 240, 245, alpha(120 * depth * strength)}, kView);
    }

    // The twister crosses the whole field, wide at the top.
    const float x = left - 50.0f + 340.0f * (t / static_cast<float>(kStormHold + 4));
    for (int k = 0; k < 17; ++k) {
        const float u = k / 16.0f;                  // 0 at the ground
        const float cy = 150.0f - 156.0f * u;
        const float cx = x + std::sin(t * 0.21f + u * 3.4f) * (3.0f + 9.0f * u);
        const float rx = 5.0f + 33.0f * std::pow(u, 1.35f), ry = 2.0f + 5.5f * u;
        const float turn = -t * 0.07f + k * 0.13f;
        ellipse(o, cx, cy, rx, ry, 0, 1, 8.0f, {150, 178, 188, alpha(48 * strength)});
        ellipse(o, cx, cy, rx, ry, turn, 0.55f, 2.6f, {205, 226, 232, alpha(150 * strength)});
        ellipse(o, cx, cy, rx * 0.9f, ry * 0.9f, turn + 0.5f, 0.3f, 1.3f, {255, 255, 255, alpha(200 * strength)});
    }

    for (std::uint32_t k = 0; k < 26; ++k) {        // torn cards and leaves
        const float speed = 6.0f + 3.0f * std::abs(noise(k + 7u));
        const float px = wrap(noise(k * 5u + 2u) * 300.0f + t * speed, w + 30.0f) - 15.0f;
        const float py = 80.0f + noise(k * 19u) * 74.0f + std::sin(t * 0.25f + k) * 9.0f;
        const float a = t * 0.33f + k, size = 2.2f + noise(k * 23u);
        const bool leaf = k % 3 != 0;
        const OverlayColor c = leaf ? OverlayColor{120, 190, 90, alpha(235 * strength)} : OverlayColor{235, 205, 140, alpha(235 * strength)};
        const float dx = std::cos(a) * size, dy = std::sin(a) * size * 0.7f;
        o.line(px - dx, py - dy, px + dx, py + dy, leaf ? 1.6f : 2.8f, c, kView);
    }
}

constexpr int kRebornStrike = 30, kRebornHold = 62, kRebornLength = 84;

void draw_ankh(HostOverlay& o, float cx, float cy, float width, OverlayColor c) {
    constexpr int kPoints = 31;
    OverlayPoint loop[kPoints];                     // a teardrop, point down
    for (int i = 0; i < kPoints; ++i) {
        const float a = 2 * kPi * i / (kPoints - 1);
        const float pinch = std::sin(a / 2);
        loop[i] = {cx + std::sin(a) * 13.5f * pinch, cy - 1.0f - 31.0f * pinch * pinch * (0.78f + 0.22f * pinch)};
    }
    o.polyline(loop, kPoints, width, c, kView);
    o.line(cx - 19.0f, cy, cx + 19.0f, cy, width, c, kView);
    o.line(cx, cy - 1.0f, cx, cy + 34.0f, width, c, kView);
    for (const OverlayPoint e : {OverlayPoint{cx - 19.0f, cy}, OverlayPoint{cx + 19.0f, cy}, OverlayPoint{cx, cy + 34.0f}})
        o.fill_circle(e.x, e.y, width * 0.72f, c, kView);
}

void draw_monster_reborn(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120.0f;
    const float show = ease(t / 18.0f) * (1 - ease((t - 62.0f) / 18.0f));
    const float cy = 90.0f - 12.0f * ease(t / 34.0f);
    const float bloom = t < kRebornStrike ? 0.0f : std::exp(-(t - kRebornStrike) / 12.0f);
    dim(o, t, kRebornLength, {4, 26, 34, 165});

    for (int k = 4; k >= 1; --k) {                  // pillar of light
        const float half = (4.0f + 7.0f * k) * ease((t - 4) / 22.0f);
        o.fill_rect(cx - half, 0, half * 2, static_cast<float>(o.view_height()), 0, {120, 255, 210, alpha(20 * show)}, kView);
    }
    for (int k = 0; k < 14; ++k) {                  // turning rays
        const float a = 2 * kPi * (k / 14.0f) + t * 0.018f;
        const float reach = (k % 2 ? 62.0f : 92.0f) * ease((t - 8) / 24.0f);
        const float x = std::cos(a), y = std::sin(a);
        o.line(cx + x * 20.0f, cy - 6 + y * 20.0f, cx + x * (20.0f + reach), cy - 6 + y * (20.0f + reach), k % 2 ? 2.5f : 4.0f,
               {190, 255, 220, alpha((k % 2 ? 40 : 60) * show)}, kView);
    }
    if (t >= kRebornStrike) {
        const float u = (t - kRebornStrike) / 34.0f;
        wash(o, {200, 255, 230, alpha(90 * bloom)});
        if (u < 1) {
            o.stroke_circle(cx, cy - 6, 24.0f + 100.0f * ease(u), 3.0f * (1 - u) + 0.6f, {200, 255, 225, alpha(200 * (1 - u))}, kView);
            o.stroke_circle(cx, cy - 6, 18.0f + 66.0f * ease(u), 1.4f, {255, 240, 170, alpha(200 * (1 - u))}, kView);
        }
    }
    draw_ankh(o, cx, cy, 15.0f, {70, 255, 190, alpha((34 + 40 * bloom) * show)});
    draw_ankh(o, cx, cy, 10.0f, {120, 90, 10, alpha(235 * show)});
    draw_ankh(o, cx, cy, 7.0f, {255, 205, 70, alpha(255 * show)});
    draw_ankh(o, cx - 0.8f, cy - 0.8f, 2.4f, {255, 250, 215, alpha((190 + 65 * bloom) * show)});
    for (std::uint32_t k = 0; k < 26; ++k) {        // motes rising from the graves
        const float u = (t - 4.0f - (k % 13) * 3.0f) / 40.0f;
        if (u <= 0 || u >= 1) continue;
        const float x = cx + noise(k * 13u + 3u) * 78.0f * (1 - 0.35f * u) + std::sin(u * 7 + k) * 3.0f;
        const float y = 150.0f - 125.0f * u, glow = std::sin(kPi * u) * show;
        o.fill_circle(x, y, 2.8f, {110, 255, 200, alpha(60 * glow)}, kView);
        o.fill_circle(x, y, 1.1f, {240, 255, 225, alpha(255 * glow)}, kView);
    }
}

Animation animations[] = {
    {0x08042CB0u, kRaigekiStrike, kRaigekiHold, kRaigekiLength, draw_raigeki, thunder, 1.25f, 0},
    {0x08042C14u, kHoleStrike, kHoleHold, kHoleLength, draw_dark_hole, black_hole, 1.8f, 0},
    {0x08047F44u, kStormStrike, kStormHold, kStormLength, draw_heavy_storm, wind, 1.45f, 0},
    {0x080464CCu, kRebornStrike, kRebornHold, kRebornLength, draw_monster_reborn, chime, 1.9f, 0},
};

}  // namespace

void enable_for_europe() { enabled = true; }

void on_instruction(std::uint32_t pc) {
    if (!enabled || pc < 0x08042C14u || pc > 0x08047F44u) return;
    const auto a = std::find_if(std::begin(animations), std::end(animations), [pc](const Animation& x) { return x.routine == pc; });
    if (a == std::end(animations)) return;
    const std::uint32_t effect = g_cpu.R[0];
    if (bus_read_u8(effect + 4) & 4) return;
    const auto now = g_runtime_vblank_starts;
    // A routine is called again after each monster it destroys. An earlier
    // time than the last call means a save state was loaded.
    const bool same = active == a && now >= last_call && now - last_call < kSameCard;
    active = a;
    last_call = now;
    if (!same) start(*a, effect);
    if (running == a && age() < a->hold) {      // skip the routine, ask to be called next step
        g_cpu.R[0] = kCallAgain;
        g_cpu.R[15] = g_cpu.R[14] & ~1u;
    }
}

void draw(HostOverlay* overlay) {
    if (!running) return;
    const int t = age();
    if (t < 0 || t >= running->length) { running = nullptr; return; }
    running->draw(*overlay, t);
}

}  // namespace card_effects

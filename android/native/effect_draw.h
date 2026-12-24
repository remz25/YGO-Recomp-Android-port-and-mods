#pragma once
// Building blocks for the effects drawn over the game. Positions are the GBA's 240x160 pixels.
#include "host_overlay.h"

#include <algorithm>
#include <cmath>
#include <cstdint>

extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" std::uint32_t bus_read_u32(std::uint32_t);
extern "C" std::uint8_t bus_read_u8(std::uint32_t);
extern "C" unsigned long long g_runtime_vblank_starts;

namespace effect_draw {

using gbarecomp::HostOverlay;
using gbarecomp::OverlayColor;
using gbarecomp::OverlayPoint;
constexpr auto kView = gbarecomp::OverlaySpace::View;
constexpr float kPi = 3.14159265f;

// The duel in memory: five Monster, five Spell & Trap Zones a player.
constexpr std::uint32_t kZones = 0x0201BFD0u, kPlayerSize = 0x13C4u, kZoneSize = 0x98u;
constexpr std::uint32_t kFieldScroll = 0x030046A4u;     // how far the duel field is moved up

struct Place { float x, y; };

inline std::uint16_t card_in(int player, int zone) {
    return bus_read_u16(kZones + player * kPlayerSize + zone * kZoneSize) & 0x7FFF;
}

inline float scrolled(float y) { return y - static_cast<float>(static_cast<std::int16_t>(bus_read_u16(kFieldScroll))); }

// Zones run left to right for you and right to left for the opponent; 5 to 9 are the Spell & Trap Zones.
inline Place zone_place(int player, int zone) {
    const float column = 32.0f * static_cast<float>(zone % 5);
    const float row = zone < 5 ? (player ? 127.0f : 191.0f) : (player ? 95.0f : 223.0f);
    return {player ? 184.0f - column : 56.0f + column, scrolled(row)};
}

inline float noise(std::uint32_t seed) {   // repeatable, -1..1
    seed = (seed ^ 61u) ^ (seed >> 16); seed *= 9u; seed ^= seed >> 4;
    seed *= 0x27D4EB2Du; seed ^= seed >> 15;
    return static_cast<float>(seed & 0xFFFFu) / 32767.5f - 1.0f;
}

inline std::uint8_t alpha(float v) { return static_cast<std::uint8_t>(std::clamp(v, 0.0f, 255.0f)); }
inline float unit(float v) { return std::clamp(v, 0.0f, 1.0f); }
inline float ease(float v) { v = unit(v); return v * v * (3.0f - 2.0f * v); }
inline OverlayColor with_alpha(OverlayColor c, float a) { c.a = alpha(a); return c; }

// The GBA picture is centred when the view is wider than 240 pixels.
inline float left_edge(const HostOverlay& o) { return (static_cast<float>(o.view_width()) - 240.0f) / 2.0f; }

inline void wash(HostOverlay& o, OverlayColor c) {
    if (c.a) o.fill_rect(0, 0, static_cast<float>(o.view_width()), static_cast<float>(o.view_height()), 0, c, kView);
}

// Darkens the field for `length` frames, fading in and out.
inline void dim(HostOverlay& o, int t, int length, OverlayColor c) {
    c.a = alpha(c.a * unit(std::min(t / 6.0f, (length - t) / 16.0f)));
    wash(o, c);
}

inline void ellipse(HostOverlay& o, float cx, float cy, float rx, float ry, float from, float turns, float width, OverlayColor c) {
    if (!c.a) return;
    constexpr int kPoints = 25;
    OverlayPoint p[kPoints];
    for (int i = 0; i < kPoints; ++i) {
        const float a = 2 * kPi * (from + turns * i / (kPoints - 1));
        p[i] = {cx + std::cos(a) * rx, cy + std::sin(a) * ry};
    }
    o.polyline(p, kPoints, width, c, kView);
}

inline void bolt(HostOverlay& o, float x0, float y0, float x1, float y1, float width, float strength, std::uint32_t seed,
                 OverlayColor glow = {140, 180, 255, 255}) {
    constexpr int kPoints = 10;
    OverlayPoint p[kPoints];
    const float sway = std::hypot(x1 - x0, y1 - y0) * 0.09f;
    for (int i = 0; i < kPoints; ++i) {
        const float t = static_cast<float>(i) / (kPoints - 1);
        const float off = (i == 0 || i == kPoints - 1) ? 0.0f : noise(seed + i * 31u) * sway;
        const float down = std::abs(y1 - y0) < std::abs(x1 - x0) ? off : 0.0f;     // sideways bolts jump up and down
        p[i] = {x0 + (x1 - x0) * t + (down == 0.0f ? off : 0.0f), y0 + (y1 - y0) * t + down};
    }
    o.polyline(p, kPoints, width * 5.0f, with_alpha(glow, 45 * strength), kView);
    o.polyline(p, kPoints, width * 2.6f, with_alpha(glow, 110 * strength), kView);
    o.polyline(p, kPoints, width, {255, 255, 255, alpha(255 * strength)}, kView);
    if (width < 1.5f) return;
    for (int i : {3, 5, 7}) {
        const float side = noise(seed + i * 57u);
        bolt(o, p[i].x, p[i].y, p[i].x + side * 26.0f, p[i].y + 9.0f + std::abs(side) * 9.0f, width * 0.42f, strength * 0.8f, seed + i * 101u, glow);
    }
}

// Sparks thrown out of a point; u runs from 0 to 1.
inline void sparks(HostOverlay& o, float x, float y, float u, int count, float reach, std::uint32_t seed, OverlayColor c) {
    if (u < 0 || u >= 1) return;
    for (int k = 0; k < count; ++k) {
        const float a = 2 * kPi * (k + 0.5f * noise(seed + k * 13u)) / count;
        const float d = reach * (0.6f + 0.4f * std::abs(noise(seed + k * 29u))) * (1 - (1 - u) * (1 - u));
        o.fill_circle(x + std::cos(a) * d, y + std::sin(a) * d + 10.0f * u * u, 1.6f * (1 - u) + 0.3f, with_alpha(c, 255 * (1 - u)), kView);
    }
}

}  // namespace effect_draw

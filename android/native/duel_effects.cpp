#include "duel_effects.h"

#include "effect_draw.h"
#include "runtime_arm.h"

#include <cstring>
#include <vector>

namespace duel_effects {
namespace {

using namespace effect_draw;

// The duel shows its events with display commands: four halfwords (number and player, then values).
// This routine runs the current one, once a step until it is over.
constexpr std::uint32_t kRunCommand = 0x080311F4u, kCommand = 0x0201AD80u, kCommandStage = 0x0201B58Au;
constexpr std::uint32_t kStats = 0x08663A00u, kOpponent = 0x030046F0u;
constexpr std::uint32_t kMode = 0x03000290u, kCampaign = 0x0802F319u;
enum Command : std::uint16_t {
    kDuelOver = 0x04, kDamageShown = 0x19, kAttack = 0x1B, kDirectAttack = 0x1C, kGain = 0x26, kLose = 0x27,
    kPhaseFirst = 0x39, kPhaseLast = 0x3E, kMonsterShown = 0x4C, kDestroy = 0x56, kTribute = 0x70,
    kFusionMaterial = 0x82, kPlayFromHand = 0x90,
};

struct Words { std::uint16_t w[4]; };
struct Card { int attack, kind, type, level, attribute; };     // kind: 1 effect, 2 Fusion, 3 Ritual

struct Effect {
    void (*draw)(HostOverlay&, const Effect&, float t);
    float length;
    bool with_command;              // ends with its command (the player may cut that short)
    int player, zone;               // the opponent is 1
    int card;
    float start;
    Place from[3];                  // where the materials lay
    int from_count;
    std::uint32_t seed;
};

bool enabled = false;
int chosen = kFull;
std::vector<Effect> effects;
Words current{};
float clock = 0;                    // steps of the running command, frames between commands
unsigned long long last_step = 0, last_draw = 0;
bool stepped = false;               // a command moved the clock since the last picture
int shown_card[2][10] = {};
unsigned long long shown_since[2][10] = {};
std::vector<Place> materials;       // of the summon to come
int tributes = 0;
bool from_hand = false;

Card card_data(int card) {
    const std::uint32_t s = bus_read_u32(kStats + 4 * card);
    return {static_cast<int>(s >> 9 & 511) * 10, static_cast<int>(s >> 18 & 3), static_cast<int>(s >> 20 & 31),
            static_cast<int>(s >> 25 & 15), static_cast<int>(s >> 29)};
}

OverlayColor attribute_color(int attribute) {
    constexpr OverlayColor kColors[] = {{235, 235, 255, 255}, {255, 236, 140, 255}, {190, 100, 255, 255}, {90, 170, 255, 255},
                                        {255, 120, 50, 255}, {225, 165, 85, 255}, {120, 240, 140, 255}, {235, 235, 255, 255}};
    return kColors[attribute & 7];
}

// ---- summons ----

constexpr float kLeft = 72, kRight = 166, kTop = 7, kBottom = 144;     // the large card; nothing is drawn over it

bool beside_card(OverlayPoint p, float left) {
    return (p.x < left + kLeft || p.x > left + kRight || p.y < kTop) && p.y < kBottom;
}

// Draws only the parts of a curve that do not cross the large card or the line of text below.
void curve_beside_card(HostOverlay& o, const OverlayPoint* p, int count, float width, OverlayColor c) {
    const float left = left_edge(o);
    for (int i = 0; i < count;) {
        while (i < count && !beside_card(p[i], left)) ++i;
        const int first = i;
        while (i < count && beside_card(p[i], left)) ++i;
        if (i - first > 1) o.polyline(p + first, i - first, width, c, kView);
    }
}

void ring_beside_card(HostOverlay& o, float cx, float cy, float rx, float ry, float turn, float turns, float width, OverlayColor c) {
    constexpr int kPoints = 65;
    OverlayPoint p[kPoints];
    for (int i = 0; i < kPoints; ++i) {
        const float a = 2 * kPi * (turn + turns * i / (kPoints - 1));
        p[i] = {cx + std::cos(a) * rx, cy + std::sin(a) * ry};
    }
    curve_beside_card(o, p, kPoints, width, c);
}

// How strongly the effects beside the large card show: it slides in, stays and leaves.
float card_glow(float t) { return ease((t - 34) / 14) * (1 - ease((t - 172) / 16)); }

// Darkens the field beside the large card, so that the light around it shows.
void shade_beside_card(HostOverlay& o, float show) {
    const float left = left_edge(o), right = static_cast<float>(o.view_width());
    const OverlayColor c{6, 4, 26, alpha(135 * show)};
    if (!c.a) return;
    o.fill_rect(0, 0, left + kLeft, kBottom, 0, c, kView);
    o.fill_rect(left + kRight, 0, right - left - kRight, kBottom, 0, c, kView);
    o.fill_rect(left + kLeft, 0, kRight - kLeft, kTop, 0, c, kView);
}

void motes_beside_card(HostOverlay& o, float t, float show, int count, OverlayColor c, std::uint32_t seed) {
    const float left = left_edge(o);
    for (int k = 0; k < count; ++k) {
        const float speed = 0.5f + 0.3f * std::abs(noise(seed + k * 7u));
        const float x = k % 2 ? left + kRight + 3 + 30 * std::abs(noise(seed + k * 3u)) : left + kLeft - 3 - 30 * std::abs(noise(seed + k * 3u));
        const float run = t * speed + 150 * std::abs(noise(seed + k * 11u));
        const float y = 140 - std::fmod(run, 134.0f), fade = std::sin(kPi * std::fmod(run, 134.0f) / 134.0f);
        o.fill_circle(x + 2 * std::sin(run * 0.1f), y, 2.4f, with_alpha(c, 60 * show * fade), kView);
        o.fill_circle(x + 2 * std::sin(run * 0.1f), y, 1.0f, {255, 255, 255, alpha(230 * show * fade)}, kView);
    }
}

void flames_beside_card(HostOverlay& o, float t, float show, OverlayColor c) {
    const float left = left_edge(o);
    for (int k = 0; k < 22; ++k) {
        const bool right = k % 2;
        const float y = kBottom - 4 - 6.3f * k, base = right ? left + kRight : left + kLeft;
        const float reach = (9 + 8 * std::abs(noise(k * 5u + static_cast<std::uint32_t>(t / 4)))) * show;
        const float tip = base + (right ? reach : -reach), lift = 9 + 5 * noise(k * 17u + static_cast<std::uint32_t>(t / 4));
        const OverlayPoint p[] = {{base, y}, {base + (tip - base) * 0.7f, y - lift * 0.45f}, {tip, y - lift}};
        o.polyline(p, 3, 5.0f, with_alpha(c, 90 * show), kView);
        o.polyline(p, 3, 1.8f, {255, 235, 170, alpha(190 * show)}, kView);
    }
}

void lightning_beside_card(HostOverlay& o, float t, float show, OverlayColor c) {
    const float left = left_edge(o);
    for (int k = 0; k < 4; ++k) {
        const auto seed = static_cast<std::uint32_t>(t / 5) * 37u + k * 71u;
        const float y = 18 + 32.0f * k + 12 * noise(seed), side = 26 + 22 * std::abs(noise(seed + 3u));
        const float strength = show * (0.45f + 0.55f * std::abs(noise(seed + 9u)));
        if (k % 2) bolt(o, left + kRight, y, left + kRight + side, y + 14 * noise(seed + 5u), 1.6f, strength, seed, c);
        else bolt(o, left + kLeft, y, left + kLeft - side, y + 14 * noise(seed + 5u), 1.6f, strength, seed, c);
    }
}

void star_circle_beside_card(HostOverlay& o, float t, float show, OverlayColor c, int corners, int step) {
    const float cx = left_edge(o) + 119, cy = 75, turn = t * 0.0016f;
    ring_beside_card(o, cx, cy, 70, 66, 0, 1, 5.0f, with_alpha(c, 50 * show));
    ring_beside_card(o, cx, cy, 70, 66, 0, 1, 1.6f, with_alpha(c, 230 * show));
    ring_beside_card(o, cx, cy, 80, 75, 0, 1, 1.0f, with_alpha(c, 190 * show));
    for (int k = 0; k < corners; ++k) {
        const float a = 2 * kPi * (turn + static_cast<float>(k) / corners), b = 2 * kPi * (turn + static_cast<float>(k + step) / corners);
        constexpr int kPoints = 24;
        OverlayPoint p[kPoints];
        for (int i = 0; i < kPoints; ++i) {
            const float u = static_cast<float>(i) / (kPoints - 1);
            p[i] = {cx + 70 * (std::cos(a) * (1 - u) + std::cos(b) * u), cy + 66 * (std::sin(a) * (1 - u) + std::sin(b) * u)};
        }
        curve_beside_card(o, p, kPoints, 1.2f, with_alpha(c, 200 * show));
    }
    for (int k = 0; k < 24; ++k) {      // signs between the two rings
        const float a = 2 * kPi * (k / 24.0f - turn * 1.6f), up = k % 3 ? 3.0f : 1.4f;
        const OverlayPoint p[] = {{cx + std::cos(a) * (75 - up), cy + std::sin(a) * (70.5f - up)}, {cx + std::cos(a) * (75 + up), cy + std::sin(a) * (70.5f + up)}};
        curve_beside_card(o, p, 2, 1.4f, {255, 255, 255, alpha(200 * show)});
    }
}

void eyes_beside_card(HostOverlay& o, float t, float show) {
    const float left = left_edge(o);
    for (int k = 0; k < 8; ++k) {
        const float x = k % 2 ? left + 187 + 26 * (k % 4 == 3) : left + 50 - 26 * (k % 4 == 2), y = 28 + 14.0f * k;
        const float blink = std::fmod(t + 23.0f * k, 70.0f), open = ease((t - 36 - 7 * k) / 12) * (blink < 6 ? std::abs(blink - 3) / 3 : 1.0f);
        ellipse(o, x, y, 8, 4.6f * open, 0, 1, 3.0f, {60, 0, 90, alpha(170 * show)});
        ellipse(o, x, y, 8, 4.6f * open, 0, 1, 1.2f, {255, 215, 90, alpha(240 * show)});
        if (open > 0.4f) {
            o.fill_circle(x, y, 3.0f * open, {200, 40, 60, alpha(230 * show)}, kView);
            o.fill_circle(x, y, 1.3f * open, {20, 0, 20, alpha(255 * show)}, kView);
        }
    }
}

void rays_beside_card(HostOverlay& o, float t, float show, OverlayColor c) {
    const float cx = left_edge(o) + 119, cy = 75;
    for (int k = 0; k < 28; ++k) {
        const float a = 2 * kPi * k / 28 + t * 0.006f, x = std::cos(a), y = std::sin(a);
        const float reach = (k % 2 ? 92.0f : 116.0f) + 5 * std::sin(t * 0.11f + k);
        OverlayPoint p[12];
        for (int i = 0; i < 12; ++i) { const float d = 46 + (reach - 46) * i / 11; p[i] = {cx + x * d, cy + y * d}; }
        curve_beside_card(o, p, 12, k % 2 ? 1.4f : 3.0f, with_alpha(c, (k % 2 ? 130 : 75) * show));
    }
}

bool has_signature(int card) {
    switch (card) { case 1: case 22: case 35: case 82: case 213: case 369: case 676: case 683: case 689: case 690: case 693: case 707: case 710: case 974: return true; }
    return false;
}

// Strong monsters get light beside their card; some have a look of their own.
void signature(HostOverlay& o, int card, const Card& c, float t, float show) {
    if (!has_signature(card) && (c.level < 7 || c.attack < 2500)) return;
    shade_beside_card(o, show);
    switch (card) {
    case 1: case 369: case 710: lightning_beside_card(o, t, show, {90, 170, 255, 255}); return;                      // Blue-Eyes
    case 22: case 689: case 213: lightning_beside_card(o, t, show, {190, 80, 255, 255}); return;                    // Summoned Skull
    case 35: case 974: case 707: star_circle_beside_card(o, t, show, {215, 110, 255, 255}, 6, 2); return;           // Dark Magician
    case 683: star_circle_beside_card(o, t, show, {90, 120, 255, 255}, 7, 3); return;                               // Magician of Black Chaos
    case 82: case 676: flames_beside_card(o, t, show, {255, 60, 30, 255}); return;                                  // Red-Eyes, Meteor B. Dragon
    case 690: case 693: eyes_beside_card(o, t, show); return;                                                       // Relinquished
    default:
        rays_beside_card(o, t, show, attribute_color(c.attribute));
    }
}

void zone_ring(HostOverlay& o, Place p, float t, float length, float reach, OverlayColor c) {
    const float u = t / length;
    if (u < 0 || u >= 1) return;
    ellipse(o, p.x, p.y, 8 + reach * ease(u), 8 + reach * 0.8f * ease(u), 0, 1, 4.5f * (1 - u) + 0.6f, with_alpha(c, 110 * (1 - u)));
    ellipse(o, p.x, p.y, 8 + reach * ease(u), 8 + reach * 0.8f * ease(u), 0, 1, 1.5f, {255, 255, 255, alpha(230 * (1 - u))});
}

Place on_screen(const HostOverlay& o, int player, int zone) {
    Place p = zone_place(player, zone);
    p.x += left_edge(o);
    return p;
}

void draw_normal_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const OverlayColor c = attribute_color(card_data(e.card).attribute);
    if (t < 30) {
        zone_ring(o, p, t, 26, 22, c);
        for (int k = 0; k < 8; ++k) {               // dust
            const float u = t / 24, side = k % 2 ? 1.0f : -1.0f, y = 11 - 3.0f * (k / 2);
            if (u < 1) o.fill_circle(p.x + side * (12 + 13 * ease(u)), p.y + y - 4 * u, 2.6f + 2 * u, {225, 215, 195, alpha(120 * (1 - u))}, kView);
        }
    }
    signature(o, e.card, card_data(e.card), t, card_glow(t));
}

void draw_tribute_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const Card data = card_data(e.card);
    const OverlayColor c = attribute_color(data.attribute);
    if (t < 34) {
        const float show = std::sin(kPi * unit(t / 34));
        for (int k = 3; k >= 1; --k)                // pillar of light
            o.fill_rect(p.x - 4.0f * k, 0, 8.0f * k, p.y + 14, 0, with_alpha(k == 1 ? OverlayColor{255, 255, 255, 255} : c, 55 * show), kView);
        zone_ring(o, p, t, 24, 26, c);
        zone_ring(o, p, t - 9, 24, 34, c);
    }
    const float show = card_glow(t);
    signature(o, e.card, data, t, show);
    motes_beside_card(o, t, show, 18, c, e.seed);
}

void draw_special_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    if (t < 34) {                                   // a rift that opens and closes
        const float open = std::sin(kPi * unit(t / 34));
        ellipse(o, p.x, p.y, 13 * open, 24, 0, 1, 6.0f, {60, 200, 255, alpha(80 * open)});
        ellipse(o, p.x, p.y, 13 * open, 24, 0, 1, 1.6f, {225, 250, 255, alpha(240 * open)});
        ellipse(o, p.x, p.y, 8 * open, 17, 0, 1, 1.0f, {120, 220, 255, alpha(200 * open)});
        sparks(o, p.x, p.y, (t - 14) / 20, 10, 24, e.seed, {190, 240, 255, 255});
    }
    const Card data = card_data(e.card);
    signature(o, e.card, data, t, card_glow(t));
}

void draw_ritual_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const OverlayColor violet{170, 90, 255, 255};
    if (t < 36) {
        const float show = std::sin(kPi * unit(t / 36)), r = 23 * ease(t / 12);
        ellipse(o, p.x, p.y, r, r * 0.8f, 0, 1, 5.0f, with_alpha(violet, 80 * show));
        ellipse(o, p.x, p.y, r, r * 0.8f, 0, 1, 1.4f, {225, 195, 255, alpha(240 * show)});
        for (int k = 0; k < 6; ++k) {
            const float a = 2 * kPi * (k / 6.0f + t * 0.008f), b = a + 2 * kPi / 3;
            o.line(p.x + std::cos(a) * r, p.y + std::sin(a) * r * 0.8f, p.x + std::cos(b) * r, p.y + std::sin(b) * r * 0.8f, 1.0f, with_alpha(violet, 220 * show), kView);
        }
    }
    const float show = card_glow(t);
    shade_beside_card(o, show);
    if (e.card == 690) { eyes_beside_card(o, t, show); return; }
    star_circle_beside_card(o, t, show, violet, 6, 2);
    for (int k = 0; k < 8; ++k) {                   // candles
        const float x = left_edge(o) + (k % 2 ? 226 : 14) + (k / 2 % 2 ? 0.0f : (k % 2 ? -14.0f : 14.0f)), y = 40 + 14.0f * k;
        const float flicker = 1 + 0.2f * noise(k * 19u + static_cast<std::uint32_t>(t / 3));
        o.fill_rect(x - 1.5f, y, 3, 8, 0, {235, 225, 205, alpha(230 * show)}, kView);
        o.fill_circle(x, y - 3, 5.5f * flicker, {255, 150, 40, alpha(60 * show)}, kView);
        o.fill_circle(x, y - 3, 2.0f * flicker, {255, 225, 120, alpha(245 * show)}, kView);
    }
}

void draw_fusion_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const OverlayColor two[] = {{70, 150, 255, 255}, {255, 140, 50, 255}};
    constexpr int kPoints = 40;
    OverlayPoint line[kPoints];
    if (t < 36) {
        const float show = std::sin(kPi * unit(t / 36)), size = 30 * (1 - 0.8f * ease(t / 30));
        for (int s = 0; s < 2; ++s) {
            for (int i = 0; i < kPoints; ++i) {
                const float u = static_cast<float>(i) / (kPoints - 1), a = 2 * kPi * (0.5f * s + 1.3f * u + t * 0.03f);
                line[i] = {p.x + std::cos(a) * size * u, p.y + std::sin(a) * size * u * 0.85f};
            }
            o.polyline(line, kPoints, 4.0f, with_alpha(two[s], 90 * show), kView);
            o.polyline(line, kPoints, 1.6f, with_alpha(two[s], 255 * show), kView);
        }
        if (t > 24) o.fill_circle(p.x, p.y, 13 * std::exp(-(t - 24) / 5), {255, 255, 255, 220}, kView);
    }
    const float show = card_glow(t), cx = left_edge(o) + 119, cy = 75;
    shade_beside_card(o, show);
    for (int s = 0; s < 6; ++s) {                   // two colours turning around the card
        for (int i = 0; i < kPoints; ++i) {
            const float u = static_cast<float>(i) / (kPoints - 1), a = 2 * kPi * (s / 6.0f + 0.4f * u + t * 0.004f), r = 50 + 70 * u;
            line[i] = {cx + std::cos(a) * r, cy + std::sin(a) * r * 0.9f};
        }
        curve_beside_card(o, line, kPoints, 5.0f, with_alpha(two[s % 2], 70 * show));
        curve_beside_card(o, line, kPoints, 1.5f, with_alpha(two[s % 2], 220 * show));
    }
}

void draw_convergence_summon(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const OverlayColor element = attribute_color(card_data(e.card).attribute), crimson{225, 30, 60, 255};
    const float left = left_edge(o);
    if (t < 38) {
        for (int k = 0; k < e.from_count; ++k) {    // a beam from each material
            const float x = left + e.from[k].x, y = scrolled(e.from[k].y), head = ease(t / 14), tail = ease((t - 12) / 14);
            const float x0 = x + (p.x - x) * tail, y0 = y + (p.y - y) * tail, x1 = x + (p.x - x) * head, y1 = y + (p.y - y) * head;
            if (tail >= 1) continue;
            o.line(x0, y0, x1, y1, 8.0f, with_alpha(element, 90), kView);
            o.line(x0, y0, x1, y1, 4.0f, {12, 0, 6, 235}, kView);
            o.line(x0, y0, x1, y1, 1.4f, with_alpha(crimson, 255), kView);
        }
        const float burst = t - 16;
        if (burst > 0) {
            o.fill_circle(p.x, p.y, 17 * std::exp(-burst / 7), {10, 0, 4, 235}, kView);
            o.stroke_circle(p.x, p.y, 17 * std::exp(-burst / 7), 1.6f, with_alpha(crimson, 255), kView);
            zone_ring(o, p, burst, 20, 34, crimson);
            sparks(o, p.x, p.y, burst / 22, 14, 34, e.seed, element);
        }
    }
    const float show = card_glow(t), cx = left + 119, cy = 75;
    shade_beside_card(o, show);
    for (int k = 0; k < 26; ++k) {                  // black spikes with crimson edges
        const float a = 2 * kPi * (k + 0.3f * noise(k * 7u)) / 26, x = std::cos(a), y = std::sin(a);
        const float reach = 84 + 16 * noise(k * 13u) + 6 * std::sin(t * 0.13f + k * 1.7f);
        OverlayPoint line[12];
        for (int i = 0; i < 12; ++i) { const float d = 46 + (reach - 46) * i / 11; line[i] = {cx + x * d, cy + y * d}; }
        curve_beside_card(o, line, 12, 6.0f, with_alpha(crimson, 120 * show));
        curve_beside_card(o, line, 12, 3.2f, {14, 0, 8, alpha(240 * show)});
    }
    motes_beside_card(o, t, show, 14, element, e.seed);
}

// A monster given up for a summon: it turns into light.
void draw_material(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const OverlayColor c = attribute_color(card_data(e.card).attribute);
    const float u = t / e.length;
    o.fill_rect(p.x - 10, p.y - 13, 20, 26, 0, {255, 255, 255, alpha(150 * std::sin(kPi * unit(u * 1.8f)))}, kView);
    for (int k = 0; k < 14; ++k) {
        const float v = u * 1.5f - 0.035f * k;
        if (v <= 0 || v >= 1) continue;
        const float x = p.x + 10 * noise(e.seed + k * 5u) + 5 * std::sin(v * 7 + k), y = p.y + 12 * noise(e.seed + k * 9u) - 34 * v * v;
        o.fill_circle(x, y, 3.0f * (1 - 0.5f * v), with_alpha(c, 110 * (1 - v)), kView);
        o.fill_circle(x, y, 1.3f, {255, 255, 255, alpha(255 * (1 - v))}, kView);
    }
}

// ---- battle ----

void impact(HostOverlay& o, Place p, float t, OverlayColor c, std::uint32_t seed) {
    const float u = t / 16;
    if (u < 0 || u >= 1) return;
    for (int k = 0; k < 9; ++k) {
        const float a = 2 * kPi * (k + 0.35f * noise(seed + k * 3u)) / 9, r0 = 5 + 16 * ease(u), r1 = r0 + 13 * (1 - u);
        o.line(p.x + std::cos(a) * r0, p.y + std::sin(a) * r0, p.x + std::cos(a) * r1, p.y + std::sin(a) * r1, 2.2f * (1 - u) + 0.5f, with_alpha(c, 255 * (1 - u)), kView);
    }
    o.fill_circle(p.x, p.y, 12 * (1 - ease(u)), {255, 255, 255, alpha(235 * (1 - u))}, kView);
}

// The trail follows the game's flying sword.
void trail(HostOverlay& o, Place a, Place b, float t, float length, OverlayColor c) {
    const float head = ease(t / length), tail = ease((t - length * 0.55f) / length);
    if (t < 0 || tail >= 1) return;
    for (int k = 0; k < 3; ++k) {
        const float from = tail + (head - tail) * k * 0.3f, side = 1.0f;
        o.line(a.x + (b.x - a.x) * from, a.y + (b.y - a.y) * from, a.x + (b.x - a.x) * head, a.y + (b.y - a.y) * head,
               (6.5f - 2.4f * k) * side, k == 2 ? OverlayColor{255, 255, 255, 230} : with_alpha(c, 70 + 50 * k), kView);
    }
}

Place life_points(const HostOverlay& o, int player) {
    return {left_edge(o) + (player ? 178.0f : 64.0f), scrolled(player ? 157.0f : 172.0f)};
}

void draw_attack(HostOverlay& o, const Effect& e, float t) {
    const Place a = on_screen(o, e.player, e.zone), b = on_screen(o, 1 - e.player, e.from_count);
    const OverlayColor c = attribute_color(card_data(e.card).attribute);
    trail(o, a, b, t - 15, 11, c);
    impact(o, b, t - 25, c, e.seed);
}

void draw_direct_attack(HostOverlay& o, const Effect& e, float t) {
    const Place a = on_screen(o, e.player, e.zone), b = life_points(o, 1 - e.player);
    const OverlayColor c = attribute_color(card_data(e.card).attribute);
    trail(o, a, b, t - 34, 11, c);
    impact(o, b, t - 44, c, e.seed);
    if (e.player && t > 44) {                       // you are hit: the edges glow
        const float show = std::exp(-(t - 44) / 7), w = static_cast<float>(o.view_width()), h = static_cast<float>(o.view_height());
        for (int k = 1; k <= 4; ++k) o.stroke_rect(0, 0, w, h, 0, 7.0f * k, {230, 30, 40, alpha(42 * show)}, kView);
    }
}

// On the page that compares the two monsters: a cut through the one that is destroyed.
void draw_defeated(HostOverlay& o, const Effect& e, float t) {
    const float cx = left_edge(o) + (e.player ? 180.0f : 60.0f), u = (t - 16) / 16;     // the cards have faded in
    if (u < 0 || u >= 1) return;
    const float head = ease(u * 2), tail = ease(u * 2 - 0.8f);
    const auto at = [&](float v) { return OverlayPoint{cx + 50 - 100 * v, 14 + 126 * v}; };
    const OverlayPoint a = at(tail), b = at(head);
    o.line(a.x, a.y, b.x, b.y, 9.0f * (1 - u), {120, 190, 255, alpha(130 * (1 - u))}, kView);
    o.line(a.x, a.y, b.x, b.y, 3.0f * (1 - u) + 0.6f, {255, 255, 255, 255}, kView);
    sparks(o, cx, 77, (t - 21) / 14, 14, 46, e.seed, {255, 235, 170, 255});
}

void draw_destroyed(HostOverlay& o, const Effect& e, float t) {
    const Place p = on_screen(o, e.player, e.zone);
    const float u = t / e.length;
    const OverlayColor paper = e.zone < 5 ? OverlayColor{200, 150, 60, 255} : OverlayColor{60, 170, 130, 255};
    ellipse(o, p.x, p.y, 9 + 17 * ease(u * 1.5f), 9 + 17 * ease(u * 1.5f), 0, 1, 1.6f, {255, 220, 150, alpha(230 * (1 - unit(u * 1.5f)))});
    for (int k = 0; k < 12; ++k) {                  // pieces of the card
        const float x0 = (k % 3 - 1) * 7.0f, y0 = (k / 3 - 1.5f) * 6.5f;
        const float vx = x0 * 2.1f + 9 * noise(e.seed + k * 5u), vy = y0 * 1.3f - 13 + 7 * noise(e.seed + k * 7u);
        const float x = p.x + x0 + vx * u, y = p.y + y0 + vy * u + 34 * u * u, a = 9 * u * noise(e.seed + k * 11u), s = 2.6f * (1 - 0.4f * u);
        o.line(x - std::cos(a) * s, y - std::sin(a) * s, x + std::cos(a) * s, y + std::sin(a) * s, s * 1.7f, with_alpha(k % 4 ? paper : OverlayColor{45, 30, 60, 255}, 255 * (1 - u * u)), kView);
    }
}

void draw_lose(HostOverlay& o, const Effect& e, float t) {
    const Place p = life_points(o, e.player);
    const float u = (t - 12) / (e.length - 12);     // the field fades in first after a battle
    if (u < 0) return;
    ellipse(o, p.x, p.y, 24 + 12 * ease(u), 8 + 9 * ease(u), 0, 1, 2.4f * (1 - u) + 0.5f, {255, 70, 60, alpha(220 * (1 - u))});
    sparks(o, p.x, p.y, u, 12, 30, e.seed, {255, 110, 80, 255});
}

void draw_gain(HostOverlay& o, const Effect& e, float t) {
    const Place p = life_points(o, e.player);
    const float u = (t - 12) / (e.length - 12);     // the field fades in first after a battle
    if (u < 0) return;
    ellipse(o, p.x, p.y, 24 + 6 * std::sin(kPi * u), 9 + 3 * std::sin(kPi * u), 0, 1, 1.8f, {110, 255, 150, alpha(200 * (1 - u))});
    for (int k = 0; k < 7; ++k) {
        const float v = u * 1.6f - 0.09f * k;
        if (v <= 0 || v >= 1) continue;
        const float x = p.x + 7.0f * (k * 3 % 7 - 3), y = p.y - 5 - 22 * v, s = 3.0f;
        const OverlayColor c{130, 255, 150, alpha(255 * (1 - v))};
        o.line(x - s, y, x + s, y, 1.8f, c, kView);
        o.line(x, y - s, x, y + s, 1.8f, c, kView);
    }
}

// ---- the end ----

// Important opponents: Pegasus, Marik, Seto Kaiba, Yami Marik, Yami Yugi; and the Championship's final,
// which its newer block in the save names (cards/systems/championship.s).
bool great_duel() {
    const int opponent = bus_read_u8(kOpponent) >> 1 & 31;
    if (opponent == 14 || opponent == 21 || opponent == 22 || opponent == 26 || opponent == 28) return true;
    if (bus_read_u32(kMode) == kCampaign) return false;
    const auto word = [](std::uint32_t at) {
        return static_cast<std::uint32_t>(bus_read_u8(at) | bus_read_u8(at + 1) << 8 | bus_read_u8(at + 2) << 16) | static_cast<std::uint32_t>(bus_read_u8(at + 3)) << 24;
    };
    std::uint32_t newest = 0, stage = 0;
    for (const std::uint32_t block : {0x0E002000u, 0x0E002100u})
        if (word(block) == 0x48435643u && word(block + 8) >= newest) newest = word(block + 8), stage = bus_read_u8(block + 7);
    return stage == 4;
}

void draw_victory(HostOverlay& o, const Effect& e, float t) {
    const float w = static_cast<float>(o.view_width()), show = ease(t / 40) * (1 - ease((t - 250) / 36));
    constexpr OverlayColor kPaper[] = {{255, 215, 80, 255}, {255, 90, 90, 255}, {100, 180, 255, 255}, {130, 235, 130, 255}, {240, 240, 255, 255}};
    const bool great = e.from_count != 0;
    for (int k = 0; k < (great ? 44 : 22); ++k) {   // confetti, only gold after a great duel
        const float speed = 0.7f + 0.6f * std::abs(noise(k * 3u + 1u)), y = std::fmod(t * speed + 160 * std::abs(noise(k * 7u)), 150.0f) - 5;
        if (t * speed < y - 20) continue;
        const float x = w * 0.5f + w * 0.5f * noise(k * 11u + 5u) + 6 * std::sin(t * 0.06f + k), a = t * 0.12f + k;
        o.line(x - 2.6f * std::cos(a), y - 1.4f * std::sin(a), x + 2.6f * std::cos(a), y + 1.4f * std::sin(a), 2.8f, with_alpha(great ? kPaper[k % 3 ? 0 : 4] : kPaper[k % 5], 235 * show), kView);
    }
    if (!great) return;
    for (int k = 0; k < 6; ++k) {                   // fireworks at the sides
        const float u = (t - 50 - 30 * k) / 34, x = k % 2 ? w - left_edge(o) - 30 : left_edge(o) + 30;
        sparks(o, x + 14 * noise(k * 5u), 36 + 12 * noise(k * 9u), u, 18, 34, k * 77u, kPaper[k % 5]);
    }
}

void draw_defeat(HostOverlay& o, const Effect&, float t) {
    const float show = ease(t / 60) * (1 - ease((t - 250) / 36)), w = static_cast<float>(o.view_width()), h = static_cast<float>(o.view_height());
    for (int k = 1; k <= 5; ++k) o.stroke_rect(0, 0, w, h, 0, 12.0f * k, {10, 0, 25, alpha(48 * show)}, kView);
}

// ---- from the game's commands to the effects ----

void look_at_zones() {
    for (int player = 0; player < 2; ++player)
        for (int zone = 0; zone < 10; ++zone) {
            const int card = card_in(player, zone);
            if (!card || card == shown_card[player][zone]) continue;    // the last card stays known when it leaves
            shown_card[player][zone] = card;
            shown_since[player][zone] = g_runtime_vblank_starts;
        }
}

Effect& add(void (*draw)(HostOverlay&, const Effect&, float), float length, int player, int zone, int card) {
    if (effects.size() >= 12) effects.erase(effects.begin());
    effects.push_back({draw, length, false, player, zone, card, clock, {}, 0, static_cast<std::uint32_t>(g_runtime_vblank_starts * 7 + zone * 131)});
    return effects.back();
}

void show_monster(int card) {
    if (card < 1 || card > 2047) return;
    int player = -1, zone = 0;
    for (int p = 0; p < 2; ++p)
        for (int z = 0; z < 5; ++z)
            if (card_in(p, z) == card && (player < 0 || shown_since[p][z] > shown_since[player][zone])) player = p, zone = z;
    if (player < 0) return;
    const int kind = card_data(card).kind;
    auto draw = kind == 3 && !materials.empty() ? draw_ritual_summon
              : kind == 2 && tributes >= 2 ? draw_convergence_summon        // Metamorphosis tributes one
              : kind == 2 && !materials.empty() ? draw_fusion_summon
              : from_hand && tributes ? draw_tribute_summon
              : from_hand ? draw_normal_summon : draw_special_summon;
    Effect& e = add(draw, 200, player, zone, card);
    e.with_command = true;
    for (const Place& m : materials) if (e.from_count < 3) e.from[e.from_count++] = m;
    materials.clear(); tributes = 0; from_hand = false;
}

void start(const Words& c) {
    const int command = c.w[0] & 0x7FFF, player = c.w[0] >> 15, zone = c.w[1];
    if (command >= kPhaseFirst && command <= kPhaseLast) { materials.clear(); tributes = 0; from_hand = false; return; }
    switch (command) {
    case kMonsterShown: show_monster(c.w[1]); return;
    case kPlayFromHand: from_hand = true; return;
    case kTribute: case kFusionMaterial:
        if (zone > 4) return;
        add(draw_material, 40, player, zone, shown_card[player][zone]);
        materials.push_back({zone_place(player, zone).x, zone_place(player, zone).y + static_cast<std::int16_t>(bus_read_u16(kFieldScroll))});
        tributes += command == kTribute;
        return;
    case kDestroy:
        if (zone < 10) add(draw_destroyed, 26, player, zone, 0);
        return;
    case kAttack:
        if (zone < 5 && c.w[2] < 5) add(draw_attack, 54, player, zone, card_in(player, zone)).from_count = c.w[2];
        return;
    case kDirectAttack:
        if (zone < 5) add(draw_direct_attack, 64, player, zone, card_in(player, zone));
        return;
    case kDamageShown:                              // bit 1 of each player's byte: the monster is destroyed
        for (int p = 0; p < 2; ++p) if (c.w[3] >> 8 * p & 2) add(draw_defeated, 36, p, 0, 0);
        return;
    case kLose: add(draw_lose, 44, player, 0, 0); return;
    case kGain: add(draw_gain, 52, player, 0, 0); return;
    case kDuelOver:
        if (c.w[1] <= 1) add(c.w[1] ? draw_defeat : draw_victory, 286, 0, 0, 0).from_count = great_duel();     // not a draw
        return;
    }
}

void clear() { effects.clear(); materials.clear(); tributes = 0; from_hand = false; current = {}; }

}  // namespace

void enable_for_europe() { enabled = true; }
int level() { return chosen; }
void set_level(int value) { chosen = value; clear(); }

void on_instruction(std::uint32_t pc) {
    if (pc != kRunCommand || !enabled || chosen == kOff) return;
    const auto now = g_runtime_vblank_starts;
    if (now < last_step) clear();                   // a save state was loaded
    Words c;
    for (int i = 0; i < 4; ++i) c.w[i] = bus_read_u16(kCommand + 2 * i);
    Words key = c;
    if ((c.w[0] & 0x7FFF) == kLose || (c.w[0] & 0x7FFF) == kGain) key.w[1] = 0;     // counts down
    clock += 1;
    stepped = true;
    // The same command again starts at stage 0; a pause at a later stage is a picture being loaded.
    if (std::memcmp(&key, &current, sizeof key) || (now - last_step > 2 && !(bus_read_u8(kCommandStage) & 127))) {
        current = key;
        look_at_zones();
        start(c);
    }
    last_step = now;
}

void draw(HostOverlay* overlay) {
    if (!enabled || chosen == kOff) return;
    const auto now = g_runtime_vblank_starts;
    if (now != last_draw) {
        if (!stepped) clock += 1;
        stepped = false;
        last_draw = now;
    }
    if (effects.empty()) return;
    // Short: everything beside the large cards is left out, the rest passes more quickly.
    const float speed = chosen == kShort ? 1.6f : 1.0f;
    std::erase_if(effects, [&](const Effect& e) {
        const float t = (clock - e.start) * speed;
        return t >= e.length || (e.with_command && (now - last_step > 40 || (chosen == kShort && t > 38)));
    });
    for (const Effect& e : effects) e.draw(*overlay, e, (clock - e.start) * speed);
}

}  // namespace duel_effects

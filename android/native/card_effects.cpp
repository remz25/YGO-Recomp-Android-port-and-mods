#include "card_effects.h"

#include "duel_effects.h"
#include "effect_draw.h"
#include "mod_audio.h"
#include "runtime_arm.h"

#include <iterator>
#include <vector>

namespace card_effects {
namespace {

using namespace effect_draw;

// Effect routine: r0 = effect {u16 card; u8 bit0 = player; ...; u8 at 4, bit 2 = negated}.
// It is called once a step until it stops returning 0x80.
constexpr std::uint32_t kCallAgain = 0x80u;
constexpr unsigned long long kSameCard = 120;   // calls closer together belong to one activation

struct Animation {
    std::uint32_t routine;
    std::uint16_t card;             // the ROM's card id where cards share a routine, else 0
    int strike;                     // frame of the main hit; sounds are timed to it
    int hold;                       // frames the duel waits
    int length;                     // frames drawn; the tail covers the game's own effect
    void (*draw)(HostOverlay&, int frame);
    float (*sound)(float seconds, std::uint32_t sample);    // -1..1, seconds from the strike
    float sound_seconds;
    GBAModAudioClip clip;
};

struct Target { float x, y; int player; };
constexpr std::uint32_t kStep = 0x0201AA44u;        // of the effect being resolved, from 0x80 down
constexpr std::uint32_t kCardIds = 0x08099A64u;     // by card number

bool enabled = false;
unsigned long long started = 0, last_call = 0;
Animation* running = nullptr;      // being drawn
Animation* active = nullptr;       // whose routine was called last
int caster = 0;
std::vector<Target> monsters, spells;
Target target{};                    // the chosen card, or the monster that set off a Trap
bool has_target = false;

int age() {     // the short setting plays everything at double speed
    return static_cast<int>(g_runtime_vblank_starts - started) * (duel_effects::level() == duel_effects::kShort ? 2 : 1);
}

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
    const float whistle = std::max(0.004f, 0.035f + 0.03f * std::sin(t * 9.0f) + 0.02f * std::sin(t * 23.0f));    // below 0 the filter runs away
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

// Metal, glass, water, wings, gold: short sounds for the cards below. t = seconds from the strike.
float ring_out(float t, float f, float fade) { return t < 0 ? 0.0f : std::exp(-t * fade) * (std::sin(2 * kPi * f * t) + 0.5f * std::sin(2 * kPi * f * 2.76f * t) * std::exp(-t * fade) + 0.3f * std::sin(2 * kPi * f * 5.4f * t) * std::exp(-t * 2 * fade)); }

float mirror(float t, std::uint32_t sample) {
    const float rise = t < 0 && t > -0.45f ? 0.25f * (t + 0.45f) / 0.45f * std::sin(2 * kPi * (700 * t + 500 * t * t)) : 0.0f;
    return rise + 0.34f * ring_out(t, 1180, 5) + 0.26f * ring_out(t - 0.03f, 1570, 6) + (t > 0 ? 0.35f * noise(sample) * std::exp(-t * 14) : 0.0f);
}

float blades(float t, std::uint32_t sample) {
    float v = 0;
    for (int i = 0; i < 3; ++i) v += 0.24f * ring_out(t - 0.07f * i, 1900.0f + 260 * i, 9) + (t > 0.07f * i ? 0.3f * noise(sample + i) * std::exp(-(t - 0.07f * i) * 45) : 0.0f);
    return v;
}

float feathers(float t, std::uint32_t sample) {
    const float beat = 0.5f + 0.5f * std::sin(2 * kPi * 7.5f * (t + 0.4f));
    low += (noise(sample + 3u) - low) * (0.05f + 0.1f * beat);
    return low * 1.9f * beat * ease((t + 0.4f) / 0.15f) * (1 - ease((t - 0.3f) / 0.4f));
}

float wave(float t, std::uint32_t sample) {
    low += (noise(sample + 13u) - low) * 0.09f;
    mid += (low - mid) * 0.02f;
    return (low * 1.3f + mid * 2.2f) * ease((t + 0.55f) / 0.5f) * (1 - ease((t - 0.1f) / 0.9f));
}

float explosion(float t, std::uint32_t sample) {
    if (t < 0) {                    // the ring closes: three beeps
        const float u = std::fmod(t + 0.6f, 0.2f);
        return t > -0.6f && u < 0.06f ? 0.3f * std::sin(2 * kPi * 1320 * u) : 0.0f;
    }
    low += (noise(sample + 21u) - low) * 0.05f;
    return std::exp(-t * 4.0f) * (low * 3.2f + 0.7f * std::sin(2 * kPi * 48 * t) + 0.6f * noise(sample) * std::exp(-t * 18));
}

float gold(float t, std::uint32_t) {
    float v = 0;
    for (int i = 0; i < 6; ++i) v += 0.2f * ring_out(t - 0.055f * i, (i % 3 == 0 ? 1568.0f : i % 3 == 1 ? 1976.0f : 2349.0f) * (i > 2 ? 1.5f : 1.0f), 11);
    return v;
}

float heart(float t, std::uint32_t) {
    float v = 0;
    for (const float beat : {-0.42f, -0.25f, 0.12f, 0.29f}) { const float u = t - beat; if (u > 0) v += std::exp(-u * 16) * std::sin(2 * kPi * (62 * u + 2 * (1 - std::exp(-u * 40)))); }
    return 0.85f * v + (t > 0 ? 0.12f * std::exp(-t * 3) * std::sin(2 * kPi * 880 * t) * (1 + std::sin(2 * kPi * 6 * t)) : 0.0f);
}

float verdict(float t, std::uint32_t sample) {
    const float choir = ease((t + 0.55f) / 0.5f) * (1 - ease((t - 0.5f) / 0.7f));
    return 0.16f * choir * (std::sin(2 * kPi * 392 * t) + std::sin(2 * kPi * 493.9f * t) + std::sin(2 * kPi * 587.3f * t)) + 0.8f * thunder(t, sample);
}

float falling(float t, std::uint32_t sample) {
    low += (noise(sample + 41u) - low) * 0.06f;
    if (t < 0) return t > -0.4f ? 0.6f * low * 2 * (t + 0.4f) : 0.0f;
    return std::exp(-t * 3.2f) * 0.35f * std::sin(2 * kPi * (520 * t - 230 * t * t)) * (t < 1.0f) + low * 2.2f * std::exp(-t * 9);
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
    spells.clear();
    const auto at = [](int player, int zone) { const Place p = zone_place(player, zone); return Target{p.x, p.y, player}; };
    for (int player = 0; player < 2; ++player)
        for (int zone = 0; zone < 10; ++zone)
            if (card_in(player, zone)) (zone < 5 ? monsters : spells).push_back(at(player, zone));
    // The effect holds chosen cards from 0x0A on; before them stands what it answers to.
    const std::uint32_t place = (bus_read_u8(effect + 0x0A) & 7) ? effect + 0x0C : effect + 6;
    const int zone = bus_read_u8(place + 1);
    has_target = zone < 10 && card_in(bus_read_u8(place) & 1, zone);
    if (has_target) target = at(bus_read_u8(place) & 1, zone);
    std::sort(monsters.begin(), monsters.end(), [](const Target& l, const Target& r) { return l.x < r.x; });
    running = &a;
    started = g_runtime_vblank_starts;
    play_sound(a);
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

// Of the cards below, each works with what every duelist remembers from its picture.

float shown(int t, int length, float in, float out) { return ease(t / in) * (1 - ease((t - (length - out)) / out)); }

constexpr int kDusterStrike = 24, kDusterHold = 50, kDusterLength = 70;

void draw_feather(HostOverlay& o, float x, float y, float size, float turn, OverlayColor c) {
    const float dx = std::cos(turn), dy = std::sin(turn);
    constexpr int kPoints = 9;
    OverlayPoint spine[kPoints];
    for (int i = 0; i < kPoints; ++i) {
        const float u = 2.0f * i / (kPoints - 1) - 1, bend = 0.22f * u * u;
        spine[i] = {x + (dx * u - dy * bend) * size, y + (dy * u + dx * bend) * size};
    }
    o.polyline(spine, kPoints, size * 0.5f, with_alpha(c, c.a * 0.5f), kView);
    o.polyline(spine + 1, kPoints - 2, size * 0.34f, c, kView);
    o.polyline(spine, kPoints, size * 0.06f + 0.4f, {255, 255, 255, c.a}, kView);
}

void draw_feather_duster(HostOverlay& o, int t) {
    const float left = left_edge(o), show = shown(t, kDusterLength, 8, 14);
    dim(o, t, kDusterLength, {20, 6, 34, 130});
    const float sweep = ease((t - 6) / 40.0f), x = left - 40 + 320 * sweep;
    const float row = std::clamp(scrolled(caster ? 223.0f : 95.0f), 15.0f, 92.0f);
    for (int k = 0; k < 9; ++k) {                   // the duster itself
        const float turn = -1.9f + 0.17f * k + 0.18f * std::sin(t * 0.35f);
        draw_feather(o, x + std::cos(turn) * 24, row + 26 + std::sin(turn) * 24, 21, turn, k % 2 ? OverlayColor{255, 120, 190, alpha(235 * show)} : OverlayColor{190, 90, 255, alpha(235 * show)});
    }
    o.line(x, row + 24, x + 9, row + 52, 4.0f, {255, 205, 90, alpha(255 * show)}, kView);
    for (std::uint32_t k = 0; k < 26; ++k) {        // loose feathers
        const float u = (t - 8 - 1.3f * k) / 34.0f;
        if (u <= 0 || u >= 1) continue;
        const float fx = left - 20 + 280 * unit(0.04f * k) + 34 * u + 9 * std::sin(u * 9 + k), fy = row - 34 + 26 * noise(k * 7u) + 74 * u;
        draw_feather(o, fx, fy, 4.5f + noise(k * 3u), 2 * std::sin(u * 6 + k), k % 3 ? OverlayColor{255, 170, 215, alpha(230 * std::sin(kPi * u))} : OverlayColor{235, 220, 255, alpha(230 * std::sin(kPi * u))});
    }
    for (const Target& s : spells)
        if (s.player != caster) sparks(o, left + s.x, s.y, (x - left - s.x) / 90, 9, 20, 5, {255, 200, 235, 255});
}

constexpr int kMirrorStrike = 26, kMirrorHold = 54, kMirrorLength = 72;

void draw_mirror_force(HostOverlay& o, int t) {
    const float left = left_edge(o), show = shown(t, kMirrorLength, 10, 14);
    dim(o, t, kMirrorLength, {6, 14, 44, 145});
    // A curved wall of mirrors before the player who set the Trap.
    const float y = scrolled(caster ? 146.0f : 172.0f), away = caster ? 1.0f : -1.0f;
    for (int k = 0; k < 9; ++k) {
        const float grow = ease((t - 1.2f * std::abs(k - 4)) / 10.0f), x = left + 120 + 25.0f * (k - 4), bow = 0.55f * (k - 4) * (k - 4) * -away;
        const OverlayPoint a{x - 11.5f, y + bow - 13 * grow}, b{x + 11.5f, y + bow - 13 * grow}, c{x + 11.5f, y + bow + 13 * grow}, d{x - 11.5f, y + bow + 13 * grow};
        const float gleam = unit(1 - std::abs(t * 0.42f - 3.5f - k) / 1.6f);
        o.fill_rect(a.x, a.y, 23, 26 * grow, 0, {150, 210, 255, alpha((75 + 120 * gleam) * show)}, kView);
        o.line(a.x + 4, c.y - 3, a.x + 14, a.y + 3, 2.4f, {255, 255, 255, alpha((60 + 160 * gleam) * show)}, kView);
        const OverlayPoint frame[] = {a, b, c, d, a};
        o.polyline(frame, 5, 1.2f, {240, 250, 255, alpha(230 * show)}, kView);
    }
    const int hit = t - kMirrorStrike;
    if (hit < 0) {                                  // the attack flies in
        if (has_target) {
            const float u = ease(t / static_cast<float>(kMirrorStrike)), x = left + target.x + (120 - target.x) * u, fy = target.y + (y - target.y) * u;
            o.fill_circle(x, fy, 7, {255, 140, 70, alpha(110 * show)}, kView);
            o.fill_circle(x, fy, 3.5f, {255, 240, 190, alpha(255 * show)}, kView);
        }
        return;
    }
    const float light = unit(1 - hit / 34.0f);
    wash(o, {215, 235, 255, alpha(130 * std::exp(-hit / 5.0f))});
    for (int k = 0; k < 11; ++k) {                  // thrown back over the whole field
        const float x = left + 120 + 6.0f * (k - 5), end = left + 120 + 34.0f * (k - 5), far = ease(hit / 9.0f);
        o.line(x, y, x + (end - x) * far, y + away * 120 * far, 5.0f, {120, 190, 255, alpha(70 * light)}, kView);
        o.line(x, y, x + (end - x) * far, y + away * 120 * far, 1.6f, {255, 255, 255, alpha(240 * light)}, kView);
    }
    for (const Target& m : monsters)
        if (m.player != caster) sparks(o, left + m.x, m.y, (hit - 5) / 24.0f, 12, 24, 9, {200, 230, 255, 255});
}

constexpr int kPotStrike = 26, kPotHold = 50, kPotLength = 68;

void draw_pot_of_greed(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120, show = shown(t, kPotLength, 9, 13);
    dim(o, t, kPotLength, {4, 22, 12, 140});
    const float shake = t < kPotStrike ? 1.6f * std::sin(t * 1.9f) * unit(t / 12.0f) : 0.0f, cy = 88 + 10 * (1 - ease(t / 10.0f));
    const float x = cx + shake;
    const auto green = [&](int r, int g, int b) { return OverlayColor{static_cast<std::uint8_t>(r), static_cast<std::uint8_t>(g), static_cast<std::uint8_t>(b), alpha(255 * show)}; };
    if (t >= kPotStrike) {                          // two cards rise out of it
        const float up = ease((t - kPotStrike) / 16.0f);
        for (const float side : {-1.0f, 1.0f}) {
            const float px = x + side * 21 * up, py = cy - 26 - 34 * up;
            o.fill_rect(px - 9, py - 13, 18, 26, 0, {255, 225, 130, alpha(90 * show * up)}, kView);
            o.fill_rect(px - 8, py - 12, 16, 24, 0, {105, 60, 20, alpha(255 * show * up)}, kView);
            ellipse(o, px, py, 5, 8, 0, 1, 2.4f, {225, 150, 60, alpha(255 * show * up)});
            o.stroke_rect(px - 8, py - 12, 16, 24, 0, 1.2f, {250, 215, 120, alpha(255 * show * up)}, kView);
        }
        sparks(o, x, cy - 26, (t - kPotStrike) / 26.0f, 16, 42, 31, {255, 230, 120, 255});
    }
    o.fill_circle(x, cy, 30, green(10, 60, 36), kView);
    o.fill_circle(x, cy, 28, green(38, 150, 84), kView);
    o.fill_circle(x - 7, cy - 8, 15, green(84, 200, 124), kView);
    o.fill_rect(x - 19, cy - 33, 38, 9, 0, green(10, 60, 36), kView);
    o.fill_rect(x - 17, cy - 31, 34, 5, 0, green(84, 200, 124), kView);
    for (const float side : {-1.0f, 1.0f}) {        // eyes and the red gem between them
        o.fill_circle(x + side * 11, cy - 6, 6.5f, green(250, 245, 225), kView);
        o.fill_circle(x + side * 9, cy - 5, 2.6f, green(20, 10, 10), kView);
        o.line(x + side * 19, cy - 16, x + side * 5, cy - 11, 2.6f, green(10, 60, 36), kView);
    }
    o.fill_circle(x, cy - 15, 3.6f, green(230, 50, 60), kView);
    o.fill_rect(x - 20, cy + 4, 40, 17, 6, green(215, 45, 55), kView);     // a wide grin with red lips
    o.fill_rect(x - 17, cy + 7, 34, 11, 0, green(60, 8, 18), kView);
    for (int k = 0; k < 6; ++k) o.fill_rect(x - 16.0f + 5.6f * k, cy + 8, 4.6f, 9, 0, green(255, 250, 230), kView);
    o.line(x - 17, cy + 12.5f, x + 17, cy + 12.5f, 1.0f, green(60, 8, 18), kView);
}

constexpr int kSwordsStrike = 22, kSwordsHold = 54, kSwordsLength = 74;

void draw_sword(HostOverlay& o, float x, float tip, float size, float show) {
    const auto a = [show](float v) { return alpha(v * show); };
    o.line(x, tip - 34 * size, x, tip - 2, 9 * size, {255, 240, 150, a(80)}, kView);
    o.line(x, tip - 34 * size, x, tip - 4 * size, 4.6f * size, {250, 250, 235, a(255)}, kView);
    o.line(x, tip - 6 * size, x, tip, 2.0f * size, {250, 250, 235, a(255)}, kView);
    o.line(x + 1.2f * size, tip - 34 * size, x + 1.2f * size, tip - 5 * size, 1.4f * size, {190, 205, 240, a(255)}, kView);
    o.line(x - 8 * size, tip - 35 * size, x + 8 * size, tip - 35 * size, 3.0f * size, {255, 200, 70, a(255)}, kView);
    o.line(x, tip - 36 * size, x, tip - 45 * size, 2.6f * size, {200, 120, 50, a(255)}, kView);
    o.fill_circle(x, tip - 46 * size, 2.6f * size, {255, 215, 90, a(255)}, kView);
}

void draw_swords_of_light(HostOverlay& o, int t) {
    const float left = left_edge(o), show = shown(t, kSwordsLength, 5, 14);
    dim(o, t, kSwordsLength, {30, 24, 6, 130});
    const float floor = scrolled(caster ? 191.0f : 127.0f) + 14;
    if (t >= kSwordsStrike) wash(o, {255, 248, 200, alpha(90 * std::exp(-(t - kSwordsStrike) / 6.0f))});
    for (int k = 0; k < 9; ++k) {                   // three rows of three
        const float x = left + 120 + 26.0f * (k % 3 - 1) + 78 * (k / 3 - 1), fall = (t - 3 - 2.2f * (k * 4 % 9)) / 12.0f;
        if (fall <= 0) continue;
        const float tip = floor - 150 * (1 - unit(fall) * unit(fall)), landed = t - 15 - 2.2f * (k * 4 % 9);
        o.fill_rect(x - 5, 0, 10, tip, 0, {255, 240, 160, alpha(34 * show)}, kView);
        draw_sword(o, x, tip, 0.95f, show);
        if (landed > 0 && landed < 18) ellipse(o, x, floor, 3 + landed, 1.5f + landed * 0.35f, 0, 1, 1.4f, {255, 250, 200, alpha(230 * (1 - landed / 18))});
    }
}

constexpr int kTorrentStrike = 34, kTorrentHold = 58, kTorrentLength = 78;

void draw_torrential_tribute(HostOverlay& o, int t) {
    const float w = static_cast<float>(o.view_width()), show = shown(t, kTorrentLength, 6, 16);
    dim(o, t, kTorrentLength, {0, 16, 48, 130});
    constexpr OverlayColor kWater[] = {{10, 50, 130, 255}, {24, 100, 190, 255}, {60, 160, 230, 255}};
    for (int layer = 0; layer < 3; ++layer) {       // three waves, one behind the other
        constexpr int kPoints = 33;
        OverlayPoint crest[kPoints];
        const float front = -70 + (w + 190) * ease((t - 3 * layer) / 52.0f);
        for (int i = 0; i < kPoints; ++i) {
            const float x = w * i / (kPoints - 1), behind = (front - x) / 60;
            const float height = (112 - 20 * layer) * ease(behind) * (1 - 0.55f * ease((behind - 1.6f) / 3));
            crest[i] = {x, 146 - height + 5 * std::sin(x * 0.07f + t * 0.3f + layer * 2) * unit(behind)};
        }
        for (int i = 0; i + 1 < kPoints; ++i) {
            const float top = std::min(crest[i].y, crest[i + 1].y);
            if (top < 144) o.fill_rect(crest[i].x, top, w / (kPoints - 1) + 0.4f, 145 - top, 0, with_alpha(kWater[layer], 150 * show), kView);
        }
        o.polyline(crest, kPoints, 3.0f, {210, 240, 255, alpha(150 * show)}, kView);
        o.polyline(crest, kPoints, 1.2f, {255, 255, 255, alpha(230 * show)}, kView);
    }
    for (std::uint32_t k = 0; k < 34; ++k) {        // spray
        const float u = std::fmod(t / 24.0f + std::abs(noise(k * 5u)), 1.0f), front = -40 + (w + 150) * ease(t / 52.0f);
        const float x = front - 70 * std::abs(noise(k * 3u)) + 26 * u, y = 62 + 34 * noise(k * 9u) - 30 * u + 60 * u * u;
        if (x > -5 && x < w + 5) o.fill_circle(x, y, 1.9f * (1 - u) + 0.4f, {235, 250, 255, alpha(230 * (1 - u) * show)}, kView);
    }
}

constexpr int kRingStrike = 38, kRingHold = 50, kRingLength = 72;

void draw_ring_of_destruction(HostOverlay& o, int t) {
    const float left = left_edge(o), x = left + (has_target ? target.x : 120.0f), y = has_target ? target.y : 79.0f;
    dim(o, t, kRingLength, {40, 8, 4, 140});
    const int hit = t - kRingStrike;
    if (hit < 0) {
        const float close = ease(t / 20.0f), r = 62 - 43 * close, turn = 0.35f * (1 - close);
        o.stroke_circle(x, y, r, 7, {40, 40, 48, alpha(255 * unit(t / 5.0f))}, kView);
        o.stroke_circle(x, y, r + 1.5f, 1.6f, {150, 150, 165, alpha(255 * unit(t / 5.0f))}, kView);
        for (int k = 0; k < 8; ++k) {               // grenades, blinking faster and faster
            const float a = 2 * kPi * (k / 8.0f + turn), gx = x + std::cos(a) * r, gy = y + std::sin(a) * r;
            const bool lit = t > 18 && (t / (t > 28 ? 2 : 4)) % 2;
            const std::uint8_t in = alpha(255 * unit(t / 5.0f));
            o.fill_circle(gx, gy, 5, {62, 74, 46, in}, kView);
            o.fill_circle(gx - 1.2f, gy - 1.4f, 2.2f, {120, 140, 90, in}, kView);
            o.fill_circle(gx, gy, 1.6f, lit ? OverlayColor{255, 60, 40, 255} : OverlayColor{90, 20, 20, in}, kView);
        }
        return;
    }
    const float u = hit / 32.0f, fade = unit(1 - u);
    wash(o, {255, 200, 130, alpha(150 * std::exp(-hit / 5.0f))});
    for (int k = 0; k < 16; ++k) {                  // balls of fire turning to smoke
        const float a = 2 * kPi * k / 16 + noise(k * 3u), d = (16 + 30 * std::abs(noise(k * 7u))) * ease(u * 1.4f), r = (13 + 5 * noise(k * 11u)) * (0.5f + 0.7f * ease(u * 2)) * (1 - 0.6f * u);
        const OverlayColor c = u < 0.35f ? OverlayColor{255, 210, 90, 255} : u < 0.65f ? OverlayColor{240, 110, 30, 255} : OverlayColor{90, 60, 55, 255};
        o.fill_circle(x + std::cos(a) * d, y + std::sin(a) * d - 10 * u, r, with_alpha(c, 200 * fade), kView);
    }
    o.fill_circle(x, y, 24 * std::exp(-hit / 6.0f), {255, 255, 235, 255}, kView);
    o.stroke_circle(x, y, 14 + 92 * ease(u), 4 * fade + 0.4f, {255, 225, 170, alpha(220 * fade)}, kView);
    sparks(o, x, y, u, 20, 74, 17, {255, 220, 120, 255});
}

constexpr int kTyphoonStrike = 26, kTyphoonHold = 42, kTyphoonLength = 60;

void draw_mystical_space_typhoon(HostOverlay& o, int t) {
    const float left = left_edge(o), x = left + (has_target ? target.x : 120.0f), y = (has_target ? target.y : 90.0f) + 12;
    const float show = shown(t, kTyphoonLength, 8, 16);
    dim(o, t, kTyphoonLength, {4, 12, 40, 140});
    for (int k = 0; k < 15; ++k) {                  // a tall blue twister over the chosen card
        const float u = k / 14.0f, cy = y - 104 * u * ease(t / 12.0f), sway = std::sin(t * 0.24f + u * 4) * (2 + 7 * u);
        const float rx = (7 + 25 * std::pow(u, 1.3f)) * ease(t / 9.0f), ry = 2 + 5 * u, turn = -t * 0.085f + k * 0.16f;
        ellipse(o, x + sway, cy, rx, ry, 0, 1, 7.5f, {40, 90, 220, alpha(60 * show)});
        ellipse(o, x + sway, cy, rx, ry, turn, 0.6f, 2.4f, {120, 190, 255, alpha(190 * show)});
        ellipse(o, x + sway, cy, rx * 0.9f, ry * 0.9f, turn + 0.5f, 0.28f, 1.2f, {255, 255, 255, alpha(230 * show)});
    }
    if (t > 12 && t < 46) {
        const auto seed = static_cast<std::uint32_t>(t / 4) * 91u;
        bolt(o, x + 26 * noise(seed), y - 100, x + 5 * noise(seed + 2u), y - 8, 1.3f, 0.8f * show, seed, {120, 200, 255, 255});
    }
    sparks(o, x, y - 10, (t - kTyphoonStrike) / 26.0f, 14, 34, 3, {190, 225, 255, 255});
}

constexpr int kCylinderStrike = 34, kCylinderHold = 52, kCylinderLength = 72;

void draw_cylinder(HostOverlay& o, float x, float y, float grow, float show) {
    const float h = 30 * grow;
    o.fill_rect(x - 13, y - h, 26, 2 * h, 0, {120, 30, 130, alpha(245 * show)}, kView);
    o.fill_rect(x - 9, y - h, 6, 2 * h, 0, {215, 120, 220, alpha(200 * show)}, kView);
    for (const float band : {-0.62f, 0.0f, 0.62f}) o.fill_rect(x - 13, y + h * band - 1.5f, 26, 3, 0, {255, 210, 90, alpha(255 * show)}, kView);
    ellipse(o, x, y - h, 13, 4, 0, 1, 2.6f, {255, 215, 100, alpha(255 * show)});
    ellipse(o, x, y + h, 13, 4, 0, 1, 2.6f, {255, 215, 100, alpha(255 * show)});
    ellipse(o, x, y - h, 9, 2.2f, 0, 1, 3.0f, {20, 4, 26, alpha(255 * show)});
}

void draw_magic_cylinder(HostOverlay& o, int t) {
    const float left = left_edge(o), show = shown(t, kCylinderLength, 8, 14), grow = ease(t / 12.0f);
    dim(o, t, kCylinderLength, {30, 6, 38, 140});
    const float in = left + 74, out = left + 166, y = 80, sx = has_target ? left + target.x : left + 120, sy = has_target ? target.y : (caster ? 111.0f : 47.0f);
    const auto ball = [&](float x, float by) {
        o.fill_circle(x, by, 9, {255, 130, 60, alpha(90 * show)}, kView);
        o.fill_circle(x, by, 4.5f, {255, 240, 180, alpha(255 * show)}, kView);
    };
    draw_cylinder(o, in, y, grow, show);
    draw_cylinder(o, out, y, grow, show);
    if (t > 8 && t < 24) { const float u = ease((t - 8) / 15.0f); ball(sx + (in - sx) * u, sy + (y - 30 - sy) * u - 26 * std::sin(kPi * u)); }
    ellipse(o, in, y - 30, 13 + 10 * unit((t - 23) / 10.0f), 5 + 5 * unit((t - 23) / 10.0f), 0, 1, 1.6f, {255, 230, 170, alpha(255 * unit(1 - std::abs(t - 24) / 10.0f))});
    if (t >= kCylinderStrike) {                     // out of the other one, straight at the attacker's Life Points
        const float u = (t - kCylinderStrike) / 14.0f, ex = left + (caster ? 64.0f : 178.0f), ey = scrolled(caster ? 172.0f : 157.0f);
        if (u < 1) {
            const float v = ease(u);
            o.line(out, y - 30, out + (ex - out) * v, y - 30 + (ey - y + 30) * v, 4.0f, {255, 160, 80, alpha(150 * show)}, kView);
            ball(out + (ex - out) * v, y - 30 + (ey - y + 30) * v);
        }
        sparks(o, ex, ey, u - 1, 18, 40, 23, {255, 200, 110, 255});
        ellipse(o, ex, ey, 12 + 34 * unit(u - 1), 6 + 18 * unit(u - 1), 0, 1, 2.0f, {255, 190, 110, u > 1 ? alpha(230 * (2 - u)) : std::uint8_t{0}});
    }
}

constexpr int kJudgmentStrike = 32, kJudgmentHold = 56, kJudgmentLength = 78;

void draw_solemn_judgment(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120, show = shown(t, kJudgmentLength, 10, 16);
    dim(o, t, kJudgmentLength, {20, 18, 40, 165});
    for (int k = 4; k >= 1; --k) {                  // light from above, wider below
        const float half = 7.0f * k * ease((t - 2) / 20.0f);
        const OverlayPoint beam[] = {{cx, -6}, {cx, 150}};
        o.polyline(beam, 2, half * 2, {255, 245, 190, alpha(26 * show)}, kView);
    }
    for (int k = 0; k < 16; ++k) {                  // a sun of rays around the scales
        const float a = 2 * kPi * k / 16 + t * 0.008f, r = (k % 2 ? 58.0f : 76.0f) * ease((t - 4) / 20.0f);
        o.line(cx + std::cos(a) * 34, 66 + std::sin(a) * 34, cx + std::cos(a) * (34 + r * 0.5f), 66 + std::sin(a) * (34 + r * 0.5f), 1.8f, {255, 230, 140, alpha(120 * show)}, kView);
    }
    o.stroke_circle(cx, 66, 34, 1.6f, {255, 235, 160, alpha(230 * show)}, kView);
    const float tilt = 9 * (t < kJudgmentStrike ? std::sin(t * 0.22f) * 0.6f : ease((t - kJudgmentStrike) / 6.0f));
    const OverlayColor metal{255, 215, 95, alpha(255 * show)};
    o.line(cx, 42, cx, 92, 3.0f, metal, kView);
    o.line(cx - 10, 93, cx + 10, 93, 3.4f, metal, kView);
    o.fill_circle(cx, 42, 3.4f, metal, kView);
    o.line(cx - 24, 48 - tilt, cx + 24, 48 + tilt, 2.4f, metal, kView);
    for (const float side : {-1.0f, 1.0f}) {
        const float px = cx + side * 24, py = 48 + side * tilt;
        o.line(px, py, px - 7, py + 17, 0.9f, metal, kView);
        o.line(px, py, px + 7, py + 17, 0.9f, metal, kView);
        ellipse(o, px, py + 17, 8, 4, 0, 0.5f, 2.6f, metal);
    }
    const int hit = t - kJudgmentStrike;
    if (hit < 0) return;
    wash(o, {255, 250, 215, alpha(150 * std::exp(-hit / 6.0f))});
    const float fade = unit(1 - hit / 26.0f), x = left_edge(o) + (has_target ? target.x : 120.0f), y = has_target ? target.y : (caster ? 111.0f : 47.0f);
    if (fade > 0) bolt(o, cx + 46, -4, x, y, 2.4f, fade, static_cast<std::uint32_t>(hit / 3) * 17u, {255, 225, 120, 255});
    o.stroke_circle(cx, 66, 34 + 90 * ease(hit / 26.0f), 2.4f * fade + 0.3f, {255, 240, 180, alpha(220 * fade)}, kView);
}

constexpr int kPitStrike = 20, kPitHold = 44, kPitLength = 62;

void draw_trap_hole(HostOverlay& o, int t) {
    const float left = left_edge(o), x = left + (has_target ? target.x : 120.0f), y = has_target ? target.y : 79.0f;
    dim(o, t, kPitLength, {24, 14, 4, 130});
    const float open = ease(t / 14.0f) * (1 - ease((t - 48) / 12.0f));
    ellipse(o, x, y + 6, 33 * open, 19 * open, 0, 1, 7.0f * open, {120, 84, 44, 255});
    for (int k = 9; k >= 1; --k) {                  // the pit, darker towards the middle
        const float s = k / 9.0f * open;
        ellipse(o, x, y + 6, 30 * s, 17 * s, 0, 1, 5.0f * open + 0.5f, {static_cast<std::uint8_t>(9 * k), static_cast<std::uint8_t>(6 * k), static_cast<std::uint8_t>(3 * k), alpha(255 * unit(open * 3))});
    }
    for (int k = 0; k < 11; ++k) {                  // cracks around the edge
        const float a = 2 * kPi * (k + 0.4f * noise(k * 3u)) / 11, r = 34 * open, d = r + 12 * open * (0.6f + 0.4f * noise(k * 5u));
        o.line(x + std::cos(a) * r, y + 6 + std::sin(a) * r * 0.58f, x + std::cos(a + 0.1f) * d, y + 6 + std::sin(a + 0.1f) * d * 0.58f, 1.4f, {60, 36, 14, alpha(235 * open)}, kView);
    }
    const float fall = (t - 14) / 24.0f;            // the card falls in, turning and shrinking
    if (fall < 1) {
        const float s = fall <= 0 ? 1.0f : 1 - ease(fall), a = fall <= 0 ? 0.0f : 3.4f * fall * fall, lift = t < 14 ? -5 * std::sin(kPi * t / 14.0f) : 0.0f;
        const auto corner = [&](float u, float v) { return OverlayPoint{x + (u * std::cos(a) - v * std::sin(a)) * s, y + lift + 6 * ease(fall) + (u * std::sin(a) + v * std::cos(a)) * s}; };
        for (int k = -9; k <= 9; ++k) {             // thin stripes keep the corners square
            const float v = static_cast<float>(k);
            const OverlayPoint paper[] = {corner(v, -12), corner(v, 12)}, art[] = {corner(v, -8), corner(v, 6)};
            o.polyline(paper, 2, 1.4f * s, {200, 140, 60, 255}, kView);
            if (std::abs(k) < 8) o.polyline(art, 2, 1.4f * s, {46, 32, 62, 255}, kView);
        }
    }
    for (std::uint32_t k = 0; k < 16; ++k) {        // stones and dust
        const float u = (t - 3 - k % 5 * 3.0f) / 24.0f, side = noise(k * 7u);
        if (u <= 0 || u >= 1) continue;
        o.fill_circle(x + side * 36 * (0.7f + 0.5f * u), y + 4 + 9 * noise(k * 11u) - 22 * u + 34 * u * u, 1.2f + std::abs(noise(k * 13u)) * 1.6f, {170, 130, 80, alpha(240 * (1 - u))}, kView);
    }
}

constexpr int kHeartStrike = 28, kHeartHold = 50, kHeartLength = 70;

void draw_half_heart(HostOverlay& o, float x, float y, float size, float side, OverlayColor c) {
    constexpr int kSlices = 44;
    for (int k = 0; k < kSlices; ++k) {             // slices, broken in the middle
        const float u = (k + 0.5f) / kSlices, yy = y + (u - 0.42f) * 2 * size;
        // The upper part is half a circle over each side, the lower part narrows to the tip.
        const float round = (0.27f - u) / 0.27f, wide = u < 0.27f ? std::sqrt(unit(1 - round * round)) : 1.0f, narrow = (u - 0.27f) / 0.73f;
        const float outer = size * (u < 0.27f ? 0.5f + 0.5f * wide : 1 - narrow * narrow * 0.55f - narrow * 0.45f);
        const float saw = std::abs(std::fmod(u * 5, 1.0f) - 0.5f) * 9 - 1, inner = std::max(saw, u < 0.27f ? size * 0.5f * (1 - wide) : 0.0f);
        if (outer <= inner) continue;
        o.fill_rect(side > 0 ? x + inner : x - outer, yy - size / kSlices - 0.2f, outer - inner, 2 * size / kSlices + 0.4f, 0, c, kView);
    }
}

void draw_change_of_heart(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120, cy = 74, show = shown(t, kHeartLength, 9, 14);
    dim(o, t, kHeartLength, {30, 6, 22, 145});
    const float beat = 1 + 0.09f * std::exp(-static_cast<float>(t % 14) / 4), size = 25 * beat * ease(t / 10.0f);
    const float apart = 15 * ease((t - 14) / 12.0f), wing = ease((t - 12) / 14.0f);
    for (int k = 0; k < 6; ++k) {                   // an angel's wing on one side, a devil's on the other
        const float a = -0.55f + 0.24f * k, r = (44 - 4.0f * k) * wing;
        draw_feather(o, cx - apart - 15 - std::cos(a) * r * 0.62f, cy - 4 + std::sin(a) * r * 0.62f, 4 + r * 0.32f, a > 0 ? kPi - a : -kPi - a, {240, 240, 255, alpha(240 * show * wing)});
    }
    const float dx = cx + apart + 16;
    const OverlayPoint bone[] = {{dx, cy - 2}, {dx + 26 * wing, cy - 26 * wing}, {dx + 46 * wing, cy - 14 * wing}};
    for (int k = 1; k <= 4; ++k) {
        const float u = k / 4.0f;
        const OverlayPoint skin[] = {{dx + 26 * wing * u, cy - 26 * wing * u}, {dx + (12 + 30 * u) * wing, cy + (16 - 22 * u) * wing}};
        o.polyline(skin, 2, 8 * wing, {170, 30, 66, alpha(200 * show * wing)}, kView);
    }
    o.polyline(bone, 3, 3.0f, {70, 6, 30, alpha(255 * show * wing)}, kView);
    draw_half_heart(o, cx - apart, cy, size, -1, {255, 120, 160, alpha(255 * show)});
    draw_half_heart(o, cx + apart, cy, size, 1, {190, 20, 56, alpha(255 * show)});
    if (!has_target || t < kHeartStrike) return;    // the chosen monster is drawn over
    const float u = ease((t - kHeartStrike) / 24.0f), tx = left_edge(o) + target.x, ty = scrolled(caster ? 127.0f : 191.0f);
    for (int k = 0; k < 8; ++k) {
        const float v = unit(u * 1.5f - 0.07f * k);
        if (v > 0 && v < 1) o.fill_circle(tx + 8 * std::sin(v * 9 + k), target.y + (ty - target.y) * v, 2.6f, {255, 150, 185, alpha(240 * show)}, kView);
    }
    ellipse(o, tx, target.y, 17, 17, 0, 1, 1.8f, {255, 130, 170, alpha(240 * show * (1 - u))});
}

constexpr int kGraceStrike = 24, kGraceHold = 46, kGraceLength = 66;

void draw_graceful_charity(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120, show = shown(t, kGraceLength, 9, 14);
    dim(o, t, kGraceLength, {16, 22, 46, 140});
    for (int k = 4; k >= 1; --k) o.fill_circle(cx, 70, 13.0f * k * ease(t / 16.0f), {255, 245, 205, alpha(26 * show)}, kView);
    ellipse(o, cx, 32, 22, 6, 0, 1, 4.6f, {255, 215, 110, alpha(110 * show)});
    ellipse(o, cx, 32, 22, 6, 0, 1, 1.8f, {255, 245, 190, alpha(255 * show)});
    for (const float side : {-1.0f, 1.0f})
        for (int k = 0; k < 7; ++k) {               // wings
            const float a = -0.75f + 0.22f * k + 0.08f * std::sin(t * 0.14f), r = (62 - 5.0f * k) * ease(t / 18.0f);
            draw_feather(o, cx + side * (12 + std::cos(a) * r * 0.6f), 74 + std::sin(a) * r * 0.6f, 5 + r * 0.33f, side > 0 ? a : kPi - a, {240, 246, 255, alpha(235 * show)});
        }
    for (int k = 0; k < 3; ++k) {                   // the three cards drawn
        const float up = ease((t - kGraceStrike + 6 - 4 * k) / 14.0f), x = cx + 25.0f * (k - 1), y = 104 - 28 * up;
        if (up <= 0) continue;
        o.fill_rect(x - 9, y - 13, 18, 26, 0, {255, 245, 200, alpha(100 * show * up)}, kView);
        o.fill_rect(x - 8, y - 12, 16, 24, 0, {105, 60, 20, alpha(255 * show * up)}, kView);
        ellipse(o, x, y, 5, 8, 0, 1, 2.4f, {225, 150, 60, alpha(255 * show * up)});
        o.stroke_rect(x - 8, y - 12, 16, 24, 0, 1.2f, {250, 215, 120, alpha(255 * show * up)}, kView);
    }
}

constexpr int kGraveStrike = 26, kGraveHold = 52, kGraveLength = 72;

// Premature Burial and Call Of The Haunted: a hand out of the grave.
void draw_haunted_grave(HostOverlay& o, int t) {
    const float cx = left_edge(o) + 120, show = shown(t, kGraveLength, 9, 15);
    dim(o, t, kGraveLength, {8, 4, 26, 175});
    o.fill_circle(cx + 62, 34, 15, {225, 225, 200, alpha(210 * show)}, kView);
    o.fill_circle(cx + 56, 31, 13, {22, 16, 44, alpha(235 * show)}, kView);
    const OverlayColor stone{96, 100, 118, alpha(255 * show)}, dark{48, 50, 66, alpha(255 * show)};
    o.fill_circle(cx, 62, 25, dark, kView);
    o.fill_rect(cx - 25, 62, 50, 62, 0, dark, kView);
    o.fill_circle(cx, 63, 22, stone, kView);
    o.fill_rect(cx - 22, 63, 44, 61, 0, stone, kView);
    o.line(cx, 56, cx, 84, 3.2f, dark, kView);
    o.line(cx - 9, 65, cx + 9, 65, 3.2f, dark, kView);
    for (int k = 0; k < 13; ++k) o.fill_circle(cx + 9.0f * (k - 6), 128 + 2 * noise(k * 3u), 9, {44, 32, 22, alpha(255 * show)}, kView);
    const float up = ease((t - 12) / 16.0f), hx = cx + 26 + (t > kGraveStrike ? 1.4f * std::sin(t * 0.8f) : 0.0f), hy = 126 - 34 * up;
    const OverlayColor bone{170, 215, 160, alpha(255 * show * unit(up * 3))};
    if (up > 0) {
        o.line(cx + 28, 128, hx, hy + 8, 7, bone, kView);
        o.fill_circle(hx, hy + 4, 7, bone, kView);
        for (int k = 0; k < 4; ++k) {
            const float a = -2.25f + 0.42f * k, bend = 0.5f * std::sin(t * 0.18f);
            const OverlayPoint finger[] = {{hx + std::cos(a) * 5, hy + 3 + std::sin(a) * 5}, {hx + std::cos(a) * 12, hy + 3 + std::sin(a) * 12}, {hx + std::cos(a + bend) * 17, hy + 4 + std::sin(a + bend) * 16}};
            o.polyline(finger, 3, 3.0f, bone, kView);
        }
        sparks(o, cx + 27, 124, (t - 14) / 24.0f, 12, 26, 7, {120, 90, 55, 255});
    }
    for (int k = 0; k < 9; ++k) {                   // will-o'-the-wisps
        const float u = std::fmod(t / 46.0f + k * 0.11f, 1.0f), x = cx + 82 * noise(k * 9u) + 7 * std::sin(u * 8 + k), y = 128 - 84 * u, glow = std::sin(kPi * u) * show;
        o.fill_circle(x, y, 5, {90, 255, 190, alpha(60 * glow)}, kView);
        o.fill_circle(x, y, 2, {215, 255, 235, alpha(230 * glow)}, kView);
    }
}

constexpr int kRaimeiStrike = 14, kRaimeiHold = 26, kRaimeiLength = 46;

void draw_raimei(HostOverlay& o, int t) {
    const float x = left_edge(o) + (caster ? 64.0f : 178.0f), y = scrolled(caster ? 172.0f : 157.0f);
    dim(o, t, kRaimeiLength, {6, 8, 40, 140});
    const int hit = t - kRaimeiStrike;
    if (hit < 0) return;
    const float fade = unit(1 - hit / 22.0f);
    if (fade > 0) bolt(o, x + (caster ? 34.0f : -34.0f), -4, x, y, 2.6f, fade, 7u + static_cast<std::uint32_t>(hit / 4) * 29u, {255, 225, 110, 255});
    o.fill_circle(x, y, 20 * std::exp(-hit / 6.0f), {255, 250, 210, 230}, kView);
    sparks(o, x, y, hit / 26.0f, 14, 40, 3, {255, 235, 140, 255});
}

constexpr int kBurnStrike = 26, kBurnHold = 38, kBurnLength = 58;

// Hinotama, Ookazi and the other Spells that burn Life Points.
void draw_burn(HostOverlay& o, int t) {
    const float x = left_edge(o) + (caster ? 64.0f : 178.0f), y = scrolled(caster ? 172.0f : 157.0f), show = shown(t, kBurnLength, 6, 14);
    dim(o, t, kBurnLength, {44, 10, 2, 125});
    for (int k = 0; k < 5; ++k) {                   // balls of fire from the sky
        const float u = (t - 2.5f * k) / 18.0f, ex = x + 13.0f * (k * 2 % 5 - 2), sx = ex + (caster ? 70.0f : -70.0f), sy = -20;
        if (u <= 0) continue;
        if (u < 1) {
            const float px = sx + (ex - sx) * u, py = sy + (y - sy) * u;
            for (int i = 6; i >= 0; --i) {
                const float back = i * 0.055f, size = 7.5f - i;
                o.fill_circle(px - (ex - sx) * back, py - (y - sy) * back, size, {255, static_cast<std::uint8_t>(210 - 26 * i), static_cast<std::uint8_t>(90 - 12 * i), alpha((235 - 30 * i) * show)}, kView);
            }
            o.fill_circle(px, py, 3.4f, {255, 250, 215, alpha(255 * show)}, kView);
        } else sparks(o, ex, y, (u - 1) / 1.2f, 10, 24, k * 31u, {255, 190, 80, 255});
    }
    if (t < 18) return;
    const float burn = ease((t - 18) / 8.0f) * show;
    for (int k = 0; k < 15; ++k) {                  // the Life Points stand in flames
        const float fx = x + 5.0f * (k - 7), h = (15 + 9 * noise(k * 7u + static_cast<std::uint32_t>(t / 3) * 13u)) * burn * (1 - 0.07f * std::abs(k - 7));
        const OverlayPoint flame[] = {{fx, y + 8}, {fx + 2 * std::sin(t * 0.5f + k), y + 8 - h * 0.6f}, {fx + 3 * std::sin(t * 0.4f + k * 2), y + 8 - h * 1.35f}};
        o.polyline(flame, 3, 7.0f, {235, 70, 20, alpha(140 * burn)}, kView);
        o.polyline(flame, 2, 4.0f, {255, 200, 80, alpha(220 * burn)}, kView);
    }
}

Animation animations[] = {
    {0x08042CB0u, 0, kRaigekiStrike, kRaigekiHold, kRaigekiLength, draw_raigeki, thunder, 1.25f, 0},
    {0x08042C14u, 0, kHoleStrike, kHoleHold, kHoleLength, draw_dark_hole, black_hole, 1.8f, 0},
    {0x08047F44u, 0, kStormStrike, kStormHold, kStormLength, draw_heavy_storm, wind, 1.45f, 0},
    {0x080464CCu, 0, kRebornStrike, kRebornHold, kRebornLength, draw_monster_reborn, chime, 1.9f, 0},
    {0x08044460u, 0, kDusterStrike, kDusterHold, kDusterLength, draw_feather_duster, feathers, 1.2f, 0},
    {0x08047BA8u, 0x1317, kMirrorStrike, kMirrorHold, kMirrorLength, draw_mirror_force, mirror, 1.3f, 0},
    {0x08047BA8u, 0x1404, kCylinderStrike, kCylinderHold, kCylinderLength, draw_magic_cylinder, mirror, 1.4f, 0},
    {0x08046584u, 0x12EC, kPotStrike, kPotHold, kPotLength, draw_pot_of_greed, gold, 1.1f, 0},
    {0x08042F40u, 0, kSwordsStrike, kSwordsHold, kSwordsLength, draw_swords_of_light, blades, 1.1f, 0},
    {0x080460E0u, 0, kTorrentStrike, kTorrentHold, kTorrentLength, draw_torrential_tribute, wave, 1.6f, 0},
    {0x080451E0u, 0x138D, kRingStrike, kRingHold, kRingLength, draw_ring_of_destruction, explosion, 1.6f, 0},
    {0x08043A4Cu, 0x132D, kTyphoonStrike, kTyphoonHold, kTyphoonLength, draw_mystical_space_typhoon, wind, 1.3f, 0},
    {0x0804776Cu, 0, kJudgmentStrike, kJudgmentHold, kJudgmentLength, draw_solemn_judgment, verdict, 1.7f, 0},
    {0x080462CCu, 0x12E4, kPitStrike, kPitHold, kPitLength, draw_trap_hole, falling, 1.2f, 0},
    {0x08050204u, 0, kPitStrike, kPitHold, kPitLength, draw_trap_hole, falling, 1.2f, 0},
    {0x0804767Cu, 0x12FC, kHeartStrike, kHeartHold, kHeartLength, draw_change_of_heart, heart, 1.2f, 0},
    {0x08045E18u, 0, kGraceStrike, kGraceHold, kGraceLength, draw_graceful_charity, chime, 1.6f, 0},
    {0x08042DE4u, 0x10FD, kBurnStrike, kBurnHold, kBurnLength, draw_burn, explosion, 1.2f, 0},      // Sparks
    {0x08042DE4u, 0x10FE, kBurnStrike, kBurnHold, kBurnLength, draw_burn, explosion, 1.2f, 0},      // Hinotama
    {0x08042DE4u, 0x10FF, kBurnStrike, kBurnHold, kBurnLength, draw_burn, explosion, 1.2f, 0},      // Final Flame
    {0x08042DE4u, 0x1100, kBurnStrike, kBurnHold, kBurnLength, draw_burn, explosion, 1.2f, 0},      // Ookazi
    {0x08042DE4u, 0x1101, kBurnStrike, kBurnHold, kBurnLength, draw_burn, explosion, 1.2f, 0},      // Tremendous Fire
    {0x08042DE4u, 0x12E9, kRaimeiStrike, kRaimeiHold, kRaimeiLength, draw_raimei, thunder, 1.4f, 0},
    {0x08048C1Cu, 0, kGraveStrike, kGraveHold, kGraveLength, draw_haunted_grave, falling, 1.3f, 0},
};

}  // namespace

void enable_for_europe() { enabled = true; }

void on_instruction(std::uint32_t pc) {
    if (!enabled || pc < 0x08042C14u || pc > 0x08050204u || duel_effects::level() == duel_effects::kOff) return;
    if (std::none_of(std::begin(animations), std::end(animations), [pc](const Animation& x) { return x.routine == pc; })) return;
    const std::uint32_t effect = g_cpu.R[0];
    const std::uint16_t id = bus_read_u16(kCardIds + 2 * bus_read_u16(effect));
    const auto a = std::find_if(std::begin(animations), std::end(animations), [=](const Animation& x) { return x.routine == pc && (!x.card || x.card == id); });
    if (a == std::end(animations)) return;
    if (bus_read_u8(effect + 4) & 4) return;
    const auto now = g_runtime_vblank_starts;
    // A routine is called again after each monster it destroys. An earlier
    // time than the last call means a save state was loaded.
    const bool same = active == a && now >= last_call && now - last_call < kSameCard;
    active = a;
    last_call = now;
    // Cards that ask for something return with a later step: no second time for them.
    if (!same && bus_read_u8(kStep) == kCallAgain) start(*a, effect);
    if (running == a && age() < a->hold) {      // skip the routine, ask to be called next step
        g_cpu.R[0] = kCallAgain;
        g_cpu.R[15] = g_cpu.R[14] & ~1u;
    }
}

void draw(HostOverlay* overlay) {
    if (!running || duel_effects::level() == duel_effects::kOff) return;
    const int t = age();
    if (t < 0 || t >= running->length) { running = nullptr; return; }
    running->draw(*overlay, t);
}

}  // namespace card_effects

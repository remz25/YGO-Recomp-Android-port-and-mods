// Runs the app's own card animations (../native/card_effects.cpp) without the app and writes what they draw and sound like, for films.py.
//   c++ -O2 -std=c++17 -I../native -I<gbarecomp>/src/runtime -I<gbarecomp>/src/armv4t films.cpp -o films && ./films <folder>
#include "../native/card_effects.cpp"

#include <cstdio>
#include <string>

ArmCpuState g_cpu{};
extern "C" {
unsigned long long g_runtime_vblank_starts = 0;
std::uint16_t bus_read_u16(std::uint32_t a) { return a == effect_draw::kFieldScroll ? 80 : 0; }     // where the field stands while an effect is carried out
std::uint32_t bus_read_u32(std::uint32_t) { return 0; }
std::uint8_t bus_read_u8(std::uint32_t) { return 0; }
int gba_mod_audio_set_enabled(GBAModAudioClip, int) { return 0; }
int gba_mod_audio_play(GBAModAudioClip, int, int) { return 0; }
GBAModAudioClip gba_mod_audio_register_pcm_s16_mono(const std::int16_t*, std::uint32_t, std::uint32_t) { return GBA_MOD_AUDIO_CLIP_INVALID; }
}
namespace duel_effects { int level() { return kFull; } }

namespace {

using namespace gbarecomp;
constexpr int kStepFrames = 2;

// Colour over black and what is left of the picture below, with whole-screen washes kept apart.
struct Canvas : HostOverlay {
    int w, h; float ox, oy;                     // size, and where the GBA's 0, 0 is
    std::vector<float> px;                      // r, g, b, coverage
    float through = 1, light = 0;               // of the washes
    Canvas(int w_, int h_, float x, float y) : w(w_), h(h_), ox(x), oy(y), px(w_ * h_ * 4) {}

    void blend(int x, int y, OverlayColor c, float cover) {
        const float a = cover * c.a / 255.0f;
        if (a <= 0) return;
        float* p = &px[(y * w + x) * 4];
        const float rgb[] = {c.r / 255.0f, c.g / 255.0f, c.b / 255.0f, 1};
        for (int i = 0; i < 4; ++i) p[i] = p[i] * (1 - a) + rgb[i] * a;
    }
    template <class F> void shape(float x0, float y0, float x1, float y1, OverlayColor c, F cover) {
        for (int y = std::max(0, int(y0 + oy - 2)); y < std::min(h, int(y1 + oy + 3)); ++y)
            for (int x = std::max(0, int(x0 + ox - 2)); x < std::min(w, int(x1 + ox + 3)); ++x)
                blend(x, y, c, std::clamp(cover(x + 0.5f - ox, y + 0.5f - oy), 0.0f, 1.0f));
    }
    static float edge(float width, float away) { return width < 1 ? width * std::clamp(1.0f - away, 0.0f, 1.0f) : width / 2 + 0.5f - away; }

    int drawable_width() const override { return 240; }
    int drawable_height() const override { return 160; }
    PresentationLayout game_rect() const override { return {}; }
    int view_width() const override { return 240; }
    int view_height() const override { return 160; }
    float drawable_px_per_mm() const override { return 10; }
    Insets safe_insets() const override { return {}; }
    std::uint32_t host_ms() const override { return 0; }
    void to_drawable(float x, float y, OverlaySpace, float* dx, float* dy) const override { *dx = x; *dy = y; }
    void line(float x0, float y0, float x1, float y1, float t, OverlayColor c, OverlaySpace s) override {
        const OverlayPoint p[] = {{x0, y0}, {x1, y1}};
        polyline(p, 2, t, c, s);
    }
    void polyline(const OverlayPoint* p, std::size_t n, float t, OverlayColor c, OverlaySpace) override {
        if (!c.a || n < 2 || t <= 0) return;
        float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f;
        for (std::size_t i = 0; i < n; ++i) { x0 = std::min(x0, p[i].x); x1 = std::max(x1, p[i].x); y0 = std::min(y0, p[i].y); y1 = std::max(y1, p[i].y); }
        shape(x0 - t / 2, y0 - t / 2, x1 + t / 2, y1 + t / 2, c, [=](float x, float y) {
            float away = 1e9f;
            for (std::size_t i = 0; i + 1 < n; ++i) {
                const float dx = p[i + 1].x - p[i].x, dy = p[i + 1].y - p[i].y, u = std::clamp(((x - p[i].x) * dx + (y - p[i].y) * dy) / std::max(dx * dx + dy * dy, 1e-6f), 0.0f, 1.0f);
                away = std::min(away, std::hypot(x - p[i].x - u * dx, y - p[i].y - u * dy));
            }
            return edge(t, away);
        });
    }
    void fill_rect(float x, float y, float rw, float rh, float r, OverlayColor c, OverlaySpace) override {
        if (rw >= 240 && rh >= 160) {
            const float a = c.a / 255.0f;
            through *= 1 - a;
            light = light * (1 - a) + a * (c.r + c.g + c.b) / 765.0f;
            return;
        }
        if (rw <= 0 || rh <= 0) return;
        shape(x, y, x + rw, y + rh, c, [=](float px_, float py) {
            const float dx = std::abs(px_ - x - rw / 2) - rw / 2 + r, dy = std::abs(py - y - rh / 2) - rh / 2 + r;
            if (r > 0) return 0.5f - (std::hypot(std::max(dx, 0.0f), std::max(dy, 0.0f)) + std::min(std::max(dx, dy), 0.0f) - r);
            return std::clamp(0.5f - dx, 0.0f, std::min(1.0f, rw)) * std::clamp(0.5f - dy, 0.0f, std::min(1.0f, rh));
        });
    }
    void stroke_rect(float x, float y, float rw, float rh, float, float t, OverlayColor c, OverlaySpace s) override {
        const OverlayPoint p[] = {{x, y}, {x + rw, y}, {x + rw, y + rh}, {x, y + rh}, {x, y}};
        polyline(p, 5, t, c, s);
    }
    void fill_circle(float cx, float cy, float r, OverlayColor c, OverlaySpace) override {
        if (r > 0) shape(cx - r, cy - r, cx + r, cy + r, c, [=](float x, float y) { return edge(2 * r, std::hypot(x - cx, y - cy)); });
    }
    void stroke_circle(float cx, float cy, float r, float t, OverlayColor c, OverlaySpace) override {
        if (r > 0) shape(cx - r - t, cy - r - t, cx + r + t, cy + r + t, c, [=](float x, float y) { return edge(t, std::abs(std::hypot(x - cx, y - cy) - r)); });
    }
    void arc(float, float, float, float, float, float, OverlayColor, OverlaySpace) override {}
    bool text_supported() const override { return false; }
    void text(float, float, float, OverlayColor, const char*, OverlayAlign, OverlaySpace) override {}
    float text_width(const char*, float, OverlaySpace) const override { return 0; }
};

}  // namespace

int main(int argc, char** argv) {
    using namespace card_effects;
    if (argc < 2) return 1;
    const std::string folder = argv[1];
    std::FILE* list = std::fopen((folder + "/list.txt").c_str(), "w");
    int number = 0;
    for (Animation& a : animations) {
        const int n = number++;
        if (a.draw == draw_raigeki) continue;                               // has bolts for exactly the monsters there are: effects.py
        const bool aimed = a.draw == draw_ring_of_destruction || a.draw == draw_mystical_space_typhoon || a.draw == draw_trap_hole;
        const bool sided = a.draw == draw_feather_duster || a.draw == draw_mirror_force || a.draw == draw_swords_of_light || a.draw == draw_magic_cylinder ||
                           a.draw == draw_solemn_judgment || a.draw == draw_raimei || a.draw == draw_burn;
        const bool on_field = a.draw == draw_mirror_force || a.draw == draw_swords_of_light || a.draw == draw_raimei || a.draw == draw_burn;    // moves with it
        const int length = a.hold + 6;
        std::fprintf(list, "%d %08X %04X %d %d %d\n", n, a.routine, a.card, aimed ? 1 : on_field ? 2 : 0, sided, length);
        for (caster = 0; caster < (sided ? 2 : 1); ++caster) {
            started = 0;
            has_target = aimed;
            target = {120, 79, 0};
            monsters.clear();
            if (a.draw == draw_dark_hole) for (int p = 0; p < 2; ++p) for (int z = 0; z < 5; ++z) monsters.push_back({56.0f + 32 * z, p ? 47.0f : 111.0f, p});
            std::FILE* f = std::fopen((folder + "/" + std::to_string(n) + "-" + std::to_string(caster) + ".rgba").c_str(), "wb");
            // An aimed one is drawn around its target, which can stand anywhere.
            for (int t = 0; t < length; ++t) {
                Canvas c = aimed ? Canvas(256, 256, 8, 65) : Canvas(256, 160, 8, 0);
                g_runtime_vblank_starts = t;
                a.draw(c, t);
                const float wash[] = {c.through, c.light};
                std::fwrite(wash, 4, 2, f);
                if (t % kStepFrames == 1) std::fwrite(c.px.data(), 4, c.px.size(), f);
            }
            std::fclose(f);
        }
        constexpr float kRate = GBA_MOD_AUDIO_SAMPLE_RATE;                      // the sounds' filters are made for it
        std::vector<float> pcm(static_cast<std::size_t>(kRate * a.sound_seconds));
        low = mid = 0;
        for (std::size_t i = 0; i < pcm.size(); ++i)
            pcm[i] = a.sound(static_cast<float>(i) / kRate - a.strike / 60.0f, static_cast<std::uint32_t>(i)) * std::min(1.0f, static_cast<float>(pcm.size() - i) / (kRate / 10.0f));
        std::FILE* s = std::fopen((folder + "/" + std::to_string(n) + ".f32").c_str(), "wb");
        std::fwrite(pcm.data(), 4, pcm.size(), s);
        std::fclose(s);
    }
    std::fclose(list);
}

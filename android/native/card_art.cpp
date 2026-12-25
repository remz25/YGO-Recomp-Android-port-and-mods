#include "card_art.h"

#include "runtime_arm.h"

#include <algorithm>
#include <array>
#include <unordered_map>
#include <vector>

extern "C" std::uint8_t bus_read_u8(std::uint32_t);
extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" void bus_write_u16(std::uint32_t, std::uint16_t);
extern "C" unsigned long long g_runtime_vblank_starts;

namespace card_art {
namespace {

// European ROM.
constexpr std::uint32_t kSpriteFace = 0x0807BC10u;  // r0 = card -> first tile of its face, as a sprite
constexpr std::uint32_t kFieldFace = 0x0807BC64u;   // the same for the field layer
constexpr std::uint32_t kDrawField = 0x0807AB50u;   // r0, r1 = column, row; r2 = first of 4x4 tiles | palette
constexpr std::uint32_t kAddSprite = 0x08083F0Cu;   // r2 = first tile | priority | palette
constexpr std::uint32_t kAddScaledSprite = 0x08084610u;     // the same, for the enlarged card
constexpr std::uint32_t kUpload = 0x080831DCu;  // the main loop is about to upload sprites and layers
constexpr std::uint32_t kFieldMap = 0x03001E9Eu;    // work copy of the field layer, 32 columns wide
constexpr std::uint32_t kFieldMapSize = 0x1040u;
constexpr std::uint32_t kPalettes = 0x0809A34Cu, kPictures = 0x080BDC4Cu;   // 64 colours; 72x80, 6 bits a pixel
constexpr int kCards = 1138, kPictureSize = 4320;

constexpr std::uint32_t kFieldTiles = 0x06004000u, kSpriteTiles = 0x06010000u, kSprites = 0x0300029Cu;
// kSprites is the work copy of the sprite list: the screen may already be
// drawing during the upload, so the real list must never hold a half-done entry.
constexpr std::uint32_t kFieldPalettes = 0x05000000u, kSpritePalettes = 0x05000200u;
constexpr int kSideways = 0x60;                     // tiles from an upright face to its sideways one
constexpr int kNone = -1;

using Row = std::array<std::uint16_t, 16>;
struct Color { float r, g, b; };

// ---- Video memory the duel screen leaves unused, given back on other screens.

struct Borrowed {
    std::uint32_t at = 0;
    std::vector<std::uint16_t> before, ours;

    bool held() const { return !ours.empty(); }
    bool intact() const {
        for (std::size_t i = 0; i < ours.size(); ++i)
            if (bus_read_u16(at + 2 * static_cast<std::uint32_t>(i)) != ours[i]) return false;
        return true;
    }
    void write(const std::vector<std::uint16_t>& data) const {
        for (std::size_t i = 0; i < data.size(); ++i) bus_write_u16(at + 2 * static_cast<std::uint32_t>(i), data[i]);
    }
    void put(std::vector<std::uint16_t> data) {
        if (!held() || !intact()) {
            before.resize(data.size());
            for (std::size_t i = 0; i < data.size(); ++i) before[i] = bus_read_u16(at + 2 * static_cast<std::uint32_t>(i));
        }
        ours = std::move(data);
        write(ours);
    }
    void release() {
        if (held() && intact()) write(before);
        ours.clear();
    }
};

struct Face {
    int key = kNone;                    // card * 4 + full picture * 2 + sideways
    int tile = 0;                       // first tile of ours
    int more = kNone;                   // field, full picture: the second block of tiles
    int original = 0;                   // the game's own face
    int palette = kNone;                // field: palette row
    unsigned long long used = 0;
    Borrowed tiles;                     // sprites
    std::vector<std::uint16_t> colors;  // sprite: its palette row
};

std::array<Face, 40> field;             // a block of four tiles each, or two for a full picture
std::array<Face, 10> sprites;           // sixteen tiles each
std::array<Borrowed, 40> field_blocks;
std::array<Borrowed, 16> field_rows, sprite_rows;

bool enabled = false;
bool full_art = true;
int sprite_card = 0, field_card = 0;    // last card a face was looked up for

// ---- Pictures

struct Thumb {
    int w, h;
    std::vector<Color> pixels;
    const Color& at(int x, int y) const { return pixels[y * w + x]; }
};

// The small window of the game's blank card, or nearly the whole card.
constexpr int kSmallWidth = 14, kSmallHeight = 15, kFullWidth = 16, kFullHeight = 25;

const Thumb& thumb(int card, bool full_size) {
    static std::unordered_map<int, Thumb> cache;
    const auto [it, fresh] = cache.try_emplace(card * 2 + full_size);
    Thumb& out = it->second;
    if (!fresh) return out;
    const std::uint32_t colors = kPalettes + 128u * (card - 1), pixels = kPictures + kPictureSize * (card - 1);
    std::array<Color, 72 * 80> full;
    for (int y = 0; y < 80; ++y)
        for (int x = 0; x < 72; ++x) {
            const std::uint32_t bit = 6u * (((y / 8 * 9 + x / 8) * 8 + y % 8) * 8 + x % 8);
            const std::uint32_t two = bus_read_u8(pixels + bit / 8) | bus_read_u8(pixels + std::min<std::uint32_t>(bit / 8 + 1, kPictureSize - 1)) << 8;
            const std::uint16_t c = bus_read_u16(colors + 2 * (two >> bit % 8 & 63));
            full[y * 72 + x] = {float(c & 31), float(c >> 5 & 31), float(c >> 10 & 31)};
        }
    const int w = out.w = full_size ? kFullWidth : kSmallWidth, h = out.h = full_size ? kFullHeight : kSmallHeight;
    const float cell = full_size ? 80.0f / kFullHeight : 5.0f;      // the full picture is narrower: its sides are cut
    const float left = (72 - cell * w) / 2;
    std::vector<Color> small(w * h);
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x) {           // average of the area each pixel covers
            Color sum{};
            float n = 0;
            for (int v = y * 80 / h; v < (y + 1) * 80 / h; ++v)
                for (int u = int(left + x * cell); u < int(left + (x + 1) * cell); ++u, ++n) {
                    const Color& c = full[v * 72 + u];
                    sum = {sum.r + c.r, sum.g + c.g, sum.b + c.b};
                }
            small[y * w + x] = {sum.r / n, sum.g / n, sum.b / n};
        }
    out.pixels.resize(w * h);                   // sharpen, or small pictures turn to mush
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x) {
            const auto channel = [&](float Color::*c) {
                const auto at = [&](int u, int v) { return small[std::clamp(v, 0, h - 1) * w + std::clamp(u, 0, w - 1)].*c; };
                const float around = (at(x - 1, y) + at(x + 1, y) + at(x, y - 1) + at(x, y + 1)) / 4;
                return std::clamp(at(x, y) + 0.6f * (at(x, y) - around), 0.0f, 31.0f);
            };
            out.pixels[y * w + x] = {channel(&Color::r), channel(&Color::g), channel(&Color::b)};
        }
    return out;
}

float distance(const Color& a, const Color& b) {
    const float r = a.r - b.r, g = a.g - b.g, l = a.b - b.b;
    return 3 * r * r + 4 * g * g + 2 * l * l;
}

Color unpack(std::uint16_t c) { return {float(c & 31), float(c >> 5 & 31), float(c >> 10 & 31)}; }
std::uint16_t pack(const Color& c) {
    return static_cast<std::uint16_t>(int(c.r + 0.5f) | int(c.g + 0.5f) << 5 | int(c.b + 0.5f) << 10);
}

int nearest(const Color& c, const std::vector<Color>& from) {
    int best = 0;
    for (int i = 1; i < static_cast<int>(from.size()); ++i)
        if (distance(c, from[i]) < distance(c, from[best])) best = i;
    return best;
}

std::vector<Color> choose_colors(const std::vector<Color>& picture, int count) {
    std::vector<Color> chosen{picture[0]};
    while (static_cast<int>(chosen.size()) < count) {       // start far apart, then settle
        const Color* far = &picture[0];
        float most = -1;
        for (const Color& c : picture)
            if (const float d = distance(c, chosen[nearest(c, chosen)]); d > most) { most = d; far = &c; }
        chosen.push_back(*far);
    }
    for (int round = 0; round < 8; ++round) {
        std::vector<Color> sum(count, Color{});
        std::vector<int> n(count);
        for (const Color& c : picture) {
            const int k = nearest(c, chosen);
            sum[k] = {sum[k].r + c.r, sum[k].g + c.g, sum[k].b + c.b};
            ++n[k];
        }
        for (int k = 0; k < count; ++k)
            if (n[k]) chosen[k] = {sum[k].r / n[k], sum[k].g / n[k], sum[k].b / n[k]};
    }
    return chosen;
}

// A 32x32 face as palette indexes. The window for the picture is the block of
// colour 1 around the middle; a full picture leaves one line of the card's
// colour around it and lies on the middle eight of the sixteen tiles.
struct Blank {
    std::array<std::uint8_t, 32 * 32> pixels{};
    int x0 = 0, y0 = 0, x1 = 0, y1 = 0;

    bool load(std::uint32_t tiles, int first, bool full_size) {
        for (int y = 0; y < 32; ++y)
            for (int x = 0; x < 32; ++x) {
                const std::uint32_t at = tiles + 32u * (first + y / 8 * 4 + x / 8) + y % 8 * 4 + x % 8 / 2;
                pixels[y * 32 + x] = bus_read_u8(at) >> (x & 1 ? 4 : 0) & 15;
            }
        const auto window = [&](int x, int y) { return pixels[y * 32 + x] == 1; };
        x0 = x1 = 15; y0 = y1 = 15;
        if (!window(15, 15)) return false;
        while (x0 > 8 && window(x0 - 1, 15)) --x0;
        while (x1 < 23 && window(x1 + 1, 15)) ++x1;
        while (y0 > 8 && window(15, y0 - 1)) --y0;
        while (y1 < 23 && window(15, y1 + 1)) ++y1;
        const int w = x1 - x0 + 1, h = y1 - y0 + 1;
        if (w == kSmallWidth && h == kSmallHeight) {
            if (full_size) { x0 = 8; x1 = 23; y0 = 3; y1 = 27; }
            return true;
        }
        if (w != kSmallHeight || h != kSmallWidth) return false;
        if (full_size) { x0 = 4; x1 = 28; y0 = 8; y1 = 23; }
        return true;
    }
    bool inside(int x, int y) const { return x >= x0 && x <= x1 && y >= y0 && y <= y1; }
    const Color& picture(const Thumb& t, int x, int y) const {
        return x1 - x0 < y1 - y0 ? t.at(x - x0, y - y0)     // upright, or turned a quarter to the left
                                 : t.at(y1 - y, x - x0);
    }
};

std::vector<std::uint16_t> pack_tiles(const std::array<std::uint8_t, 32 * 32>& pixels, const std::vector<int>& tiles) {
    std::vector<std::uint16_t> out;
    for (const int t : tiles)
        for (int y = 0; y < 8; ++y)
            for (int x = 0; x < 8; x += 4) {
                std::uint16_t v = 0;
                for (int i = 0; i < 4; ++i) v |= pixels[(t / 4 * 8 + y) * 32 + t % 4 * 8 + x + i] << (4 * i);
                out.push_back(v);
            }
    return out;
}

std::vector<std::uint16_t> read_row(std::uint32_t at) {
    std::vector<std::uint16_t> row(16);
    for (int i = 0; i < 16; ++i) row[i] = bus_read_u16(at + 2 * i);
    return row;
}

const std::vector<int> kMiddle = {5, 6, 9, 10}, kUpright = {5, 6, 9, 10, 1, 2, 13, 14}, kSidewaysTiles = {5, 6, 9, 10, 4, 7, 8, 11};
const std::vector<int> kAll = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15};

// Fills the window of `blank`. Without `row` it makes one: the frame's colours
// (in the given tiles) keep their places and the picture gets the rest.
std::array<std::uint8_t, 32 * 32> fill(const Blank& blank, const Thumb& picture, const std::vector<int>& tiles,
                                       const std::vector<std::uint16_t>& frame, std::vector<std::uint16_t>& row) {
    std::array<bool, 16> taken{true};
    for (const int t : tiles)
        for (int i = 0; i < 64; ++i) {
            const int x = t % 4 * 8 + i % 8, y = t / 4 * 8 + i / 8;
            if (!blank.inside(x, y)) taken[blank.pixels[y * 32 + x]] = true;
        }
    std::vector<int> places;
    for (int i = 1; i < 16; ++i) if (!taken[i]) places.push_back(i);
    std::vector<Color> colors;
    if (row.empty()) {
        colors = choose_colors(picture.pixels, static_cast<int>(places.size()));
        row = frame;
        for (std::size_t i = 0; i < places.size(); ++i) row[places[i]] = pack(colors[i]);
    } else {
        for (const int i : places) colors.push_back(unpack(row[i]));
    }
    auto pixels = blank.pixels;
    for (int y = blank.y0; y <= blank.y1; ++y)
        for (int x = blank.x0; x <= blank.x1; ++x)
            pixels[y * 32 + x] = static_cast<std::uint8_t>(places[nearest(blank.picture(picture, x, y), colors)]);
    return pixels;
}

// ---- Field layer

constexpr int kFirstFieldTile = 848, kFirstFieldRow = 9;

bool on_duel_screen() {
    return (bus_read_u16(0x04000000u) & 0x0407u) == 0x0400u && bus_read_u16(0x0400000Cu) == 0x8305u;
}

int field_slot(std::uint16_t entry) {
    const int tile = entry & 1023;
    return tile < kFirstFieldTile || tile >= kFirstFieldTile + 4 * static_cast<int>(field.size()) ? kNone : (tile - kFirstFieldTile) / 4;
}

// What the layer still shows, including faces from before a save state was loaded.
void field_in_use(std::array<bool, 40>& slots, std::array<bool, 16>& rows) {
    slots = {}; rows = {};
    for (std::uint32_t at = 0; at < kFieldMapSize; at += 2) {
        const std::uint16_t entry = bus_read_u16(kFieldMap + at);
        if (const int slot = field_slot(entry); slot != kNone) { slots[slot] = true; rows[entry >> 12] = true; }
    }
}

void forget(Face& f) { f.key = kNone; f.palette = kNone; f.more = kNone; }

// The block of tiles that was not needed for the longest time.
int free_block(const std::array<bool, 40>& busy, int except) {
    int best = kNone;
    unsigned long long oldest = 0;
    for (int i = 0; i < static_cast<int>(field.size()); ++i) {
        if (busy[i] || i == except) continue;
        unsigned long long used = field[i].key != kNone ? field[i].used : 0;
        for (const Face& f : field) if (f.key != kNone && f.more == i) used = std::max(used, f.used);
        if (best == kNone || used < oldest) { best = i; oldest = used; }
    }
    return best;
}

Face* field_face(int card, int original, int palette, bool full_size) {
    const bool sideways = original >= 0x86 + kSideways;
    const int key = card * 4 + full_size * 2 + sideways;
    // Loading a save state can change video memory behind our back.
    const auto valid = [](const Face& f) {
        return f.key != kNone && field_blocks[&f - field.data()].intact() && (f.more == kNone || field_blocks[f.more].intact()) && field_rows[f.palette].held() && field_rows[f.palette].intact();
    };
    for (Face& f : field) if (f.key == key && f.original == original && valid(f)) return &f;

    Blank blank;
    if (!blank.load(kFieldTiles, original, full_size)) return nullptr;
    const std::vector<int>& tiles = !full_size ? kMiddle : sideways ? kSidewaysTiles : kUpright;
    std::array<bool, 40> busy;
    std::array<bool, 16> busy_rows;
    field_in_use(busy, busy_rows);
    const int slot = free_block(busy, kNone), more = full_size ? free_block(busy, slot) : kNone;
    if (slot == kNone || (full_size && more == kNone)) return nullptr;

    const Thumb& picture = thumb(card, full_size);
    const auto frame = read_row(kFieldPalettes + 32 * palette);
    int row = kNone;
    bool shared = false;
    for (const Face& other : field)             // the same card the other way up has the right colours
        if (valid(other) && other.key >> 1 == key >> 1 && other.original % 16 == original % 16 &&
            (other.original - 0x86) % kSideways == (original - 0x86) % kSideways) { row = other.palette; shared = true; }
    for (int i = kFirstFieldRow; row == kNone && i < 16; ++i) if (!busy_rows[i]) row = i;
    if (row == kNone) {                         // more cards than rows: use the closest colours there are
        shared = true;
        float best = 1e30f;
        std::array<bool, 16> needed{};          // a full picture shows more of the card's colour: that must be there
        for (const int t : tiles)
            for (int i = 0; i < 64; ++i)
                if (const int x = t % 4 * 8 + i % 8, y = t / 4 * 8 + i / 8; full_size && !blank.inside(x, y)) needed[blank.pixels[y * 32 + x]] = true;
        for (int i = kFirstFieldRow; i < 16; ++i) {
            const auto have = read_row(kFieldPalettes + 32 * i);
            if (have[3] != frame[3]) continue;
            bool complete = true;
            for (int k = 1; k < 16; ++k)
                if (needed[k] && std::find(have.begin() + 1, have.end(), frame[k]) == have.end()) complete = false;
            if (!complete) continue;
            std::vector<Color> colors;
            for (int k = 1; k < 16; ++k) colors.push_back(unpack(have[k]));
            float error = 0;
            for (const Color& c : picture.pixels) error += distance(c, colors[nearest(c, colors)]);
            if (error < best) { best = error; row = i; }
        }
        if (row == kNone) return nullptr;
    }
    std::vector<std::uint16_t> colors;
    std::array<std::uint8_t, 32 * 32> pixels;
    if (shared) {
        if (!field_rows[row].held() || !field_rows[row].intact()) {     // from a loaded save state
            field_rows[row].at = kFieldPalettes + 32 * row;
            field_rows[row].put(read_row(kFieldPalettes + 32 * row));
        }
        colors = field_rows[row].ours;
        // Another kind of card owns this row, so its frame colours sit elsewhere.
        std::vector<Color> all;
        for (int k = 1; k < 16; ++k) all.push_back(unpack(colors[k]));
        pixels = blank.pixels;
        for (const int t : tiles)
            for (int i = 0; i < 64; ++i) {
                const int x = t % 4 * 8 + i % 8, y = t / 4 * 8 + i / 8;
                const Color want = blank.inside(x, y) ? blank.picture(picture, x, y) : unpack(frame[blank.pixels[y * 32 + x]]);
                if (blank.inside(x, y) || blank.pixels[y * 32 + x])
                    pixels[y * 32 + x] = static_cast<std::uint8_t>(1 + nearest(want, all));
            }
    } else {
        for (Face& other : field) if (other.palette == row) forget(other);
        pixels = fill(blank, picture, tiles, frame, colors);
        field_rows[row].at = kFieldPalettes + 32 * row;
        field_rows[row].put(colors);
    }
    for (Face& other : field)                   // whoever had these blocks
        if (other.more != kNone && (other.more == slot || other.more == more)) forget(other);
    if (more != kNone) forget(field[more]);
    Face& f = field[slot];
    f.key = key;
    f.original = original;
    f.tile = kFirstFieldTile + 4 * slot;
    f.more = more;
    f.palette = row;
    const auto put = [&](int block, auto from) {
        field_blocks[block].at = kFieldTiles + 32u * (kFirstFieldTile + 4 * block);
        field_blocks[block].put(pack_tiles(pixels, {from, from + 4}));
    };
    put(slot, tiles.begin());
    if (more != kNone) put(more, tiles.begin() + 4);
    return &f;
}

// Does the game's 4x4 tile routine's work, with our tiles in the middle.
void draw_field_card() {
    const std::uint16_t first = static_cast<std::uint16_t>(g_cpu.R[2]);
    const int original = first & 1023;
    if (field_card < 1 || field_card > kCards || original < 0x86 || original >= 0x86 + 2 * kSideways) return;
    Face* f = full_art ? field_face(field_card, original, first >> 12, true) : nullptr;
    if (!f) f = field_face(field_card, original, first >> 12, false);   // no room for the full picture
    if (!f) return;
    f->used = g_runtime_vblank_starts;
    std::array<int, 16> entries;
    for (int t = 0; t < 16; ++t) entries[t] = first + t;
    const std::vector<int>& tiles = f->more == kNone ? kMiddle : f->key & 1 ? kSidewaysTiles : kUpright;
    for (int i = 0; i < static_cast<int>(tiles.size()); ++i)
        entries[tiles[i]] = f->palette << 12 | (i < 4 ? f->tile + i : kFirstFieldTile + 4 * f->more + i - 4);
    const std::uint32_t at = kFieldMap + 2 * ((g_cpu.R[0] & 0xFFFFu) + 32 * (g_cpu.R[1] & 0xFFFFu));
    for (int t = 0; t < 16; ++t) bus_write_u16(at + 64 * (t / 4) + 2 * (t % 4), static_cast<std::uint16_t>(entries[t]));
    g_cpu.R[15] = g_cpu.R[14] & ~1u;
}

// ---- Sprites

constexpr std::array<int, 10> kSpriteBlocks = {768, 784, 800, 816, 832, 848, 864, 912, 944, 992};

Face* sprite_face(int card, int original, int palette) {
    const int key = card * 4 + full_art * 2 + (original >= 0x60 + kSideways);
    Face* oldest = nullptr;
    for (Face& f : sprites) {
        if (f.key == key) return &f;
        // One shown in the last few frames may still be on screen.
        if ((f.key == kNone || f.used + 4 < g_runtime_vblank_starts || f.used > g_runtime_vblank_starts) &&
            (!oldest || f.used < oldest->used)) oldest = &f;
    }
    Blank blank;
    if (!oldest || !blank.load(kSpriteTiles, original, full_art)) return nullptr;
    Face& f = *oldest;
    f.colors.clear();
    const auto pixels = fill(blank, thumb(card, full_art), kAll, read_row(kSpritePalettes + 32 * palette), f.colors);
    f.key = key;
    f.original = original;
    f.tile = kSpriteBlocks[&f - sprites.data()];
    f.tiles.at = kSpriteTiles + 32u * f.tile;
    f.tiles.put(pack_tiles(pixels, kAll));
    return &f;
}

void draw_sprite_card() {
    const int original = g_cpu.R[2] & 1023;
    if (sprite_card < 1 || sprite_card > kCards || !on_duel_screen()) return;
    if (original % 16 || original < 0x60 || original >= 0x60 + 2 * kSideways) return;
    if (Face* f = sprite_face(sprite_card, original, g_cpu.R[2] >> 12 & 15)) {
        f->used = g_runtime_vblank_starts;
        g_cpu.R[2] = (g_cpu.R[2] & ~1023u) | static_cast<std::uint32_t>(f->tile);
    }
}

// The colours of borrowed sprite rows are also kept in unused video memory, so
// that a save state made meanwhile can still give them back after a restart.
// Layout: mark, which rows; a checksum of what we put in each; the 16 rows.
constexpr std::uint32_t kKept = kSpriteTiles + 32u * 990, kKeptSums = kKept + 32, kKeptRows = kSpriteTiles + 32u * 1008;
constexpr std::array<std::uint16_t, 4> kMark = {0x4143, 0x4452, 0x5241, 0x0154};
std::vector<std::uint16_t> under_kept;      // what was there before

std::uint16_t checksum(const std::vector<std::uint16_t>& row) {
    std::uint32_t sum = 1;
    for (const std::uint16_t c : row) sum = sum * 31 + c;
    return static_cast<std::uint16_t>(sum ^ sum >> 16);
}

template <class F> void each_kept(F f) {    // every halfword of the area
    std::size_t n = 0;
    for (std::uint32_t i = 0; i < 64; i += 2) f(kKept + i, n++);
    for (std::uint32_t i = 0; i < 512; i += 2) f(kKeptRows + i, n++);
}

bool marked() {
    for (std::uint32_t i = 0; i < kMark.size(); ++i) if (bus_read_u16(kKept + 2 * i) != kMark[i]) return false;
    return true;
}

void borrow_row(int row, const std::vector<std::uint16_t>& colors) {
    Borrowed& b = sprite_rows[row];
    b.at = kSpritePalettes + 32 * row;
    b.put(colors);
    for (int i = 0; i < 16; ++i) bus_write_u16(kKeptRows + 32 * row + 2 * i, b.before[i]);
    bus_write_u16(kKeptSums + 2 * row, checksum(colors));
    bus_write_u16(kKept + 8, bus_read_u16(kKept + 8) | 1 << row);
}

void return_row(int row) {
    if (!sprite_rows[row].held()) return;
    sprite_rows[row].release();
    if (marked()) bus_write_u16(kKept + 8, bus_read_u16(kKept + 8) & ~(1 << row));
}

// Take over rows borrowed in a save state that has been loaded since.
void adopt_rows() {
    if (!marked()) return;
    const std::uint16_t rows = bus_read_u16(kKept + 8);
    for (int row = 0; row < 16; ++row) {
        Borrowed& b = sprite_rows[row];
        if (!(rows >> row & 1) || (b.held() && b.intact())) continue;
        const auto now = read_row(kSpritePalettes + 32 * row);
        if (checksum(now) != bus_read_u16(kKeptSums + 2 * row)) continue;
        b.at = kSpritePalettes + 32 * row;
        b.ours = now;
        b.before = read_row(kKeptRows + 32 * row);
    }
}

// Sprite palettes are all spoken for, so borrow rows no sprite uses this frame.
void color_sprites() {
    adopt_rows();
    if (!marked()) {
        under_kept.clear();
        each_kept([](std::uint32_t at, std::size_t) { under_kept.push_back(bus_read_u16(at)); });
        for (std::uint32_t i = 0; i < kMark.size(); ++i) bus_write_u16(kKept + 2 * i, kMark[i]);
        bus_write_u16(kKept + 8, 0);
    }
    std::array<bool, 16> busy{};
    struct Shown { std::uint32_t at; Face* face; };
    std::vector<Shown> shown;
    for (std::uint32_t at = kSprites; at < kSprites + 0x400; at += 8) {
        const std::uint16_t shape = bus_read_u16(at), look = bus_read_u16(at + 4);
        if ((shape & 0x300) == 0x200) continue;
        const auto ours = std::find_if(sprites.begin(), sprites.end(), [look](const Face& f) { return f.key != kNone && f.tile == (look & 1023); });
        if (ours != sprites.end()) shown.push_back({at, &*ours});
        else if (!(shape & 0x2000)) busy[look >> 12] = true;
        else busy.fill(true);
    }
    for (int row = 0; row < 16; ++row)
        if (busy[row]) return_row(row);
    std::unordered_map<Face*, int> rows;
    for (const Shown& s : shown)                // keep a face on the row it already has
        for (int row = 0; row < 16 && !rows.count(s.face); ++row)
            if (!busy[row] && sprite_rows[row].held() && sprite_rows[row].ours == s.face->colors) { rows[s.face] = row; busy[row] = true; }
    for (const Shown& s : shown) {
        for (int row = 15; row >= 0 && !rows.count(s.face); --row)
            if (!busy[row]) { rows[s.face] = row; busy[row] = true; }
        std::uint16_t look = bus_read_u16(s.at + 4);
        if (const auto it = rows.find(s.face); it != rows.end()) {
            Borrowed& row = sprite_rows[it->second];
            if (row.ours != s.face->colors || !row.intact()) {
                return_row(it->second);
                borrow_row(it->second, s.face->colors);
            }
            if (!s.face->tiles.intact()) s.face->tiles.put(s.face->tiles.ours);
            look = static_cast<std::uint16_t>((look & 0x0FFF) | it->second << 12);
        } else {
            look = static_cast<std::uint16_t>((look & ~1023) | s.face->original);    // no colours left: blank face
        }
        bus_write_u16(s.at + 4, look);
    }
    for (int row = 0; row < 16; ++row)
        if (!busy[row]) return_row(row);
}

void give_back() {
    adopt_rows();
    for (int row = 0; row < 16; ++row) return_row(row);
    if (marked() && !under_kept.empty()) each_kept([](std::uint32_t at, std::size_t i) { bus_write_u16(at, under_kept[i]); });
    for (Borrowed& row : field_rows) row.release();
    for (Face& f : sprites) { f.tiles.release(); f.key = kNone; }
    for (Borrowed& block : field_blocks) block.release();
    for (Face& f : field) forget(f);
}

void before_upload() {
    static bool on_duel = false;
    const bool was = on_duel;
    on_duel = on_duel_screen();
    if (was && !on_duel) give_back();
    if (on_duel) color_sprites();
}

}  // namespace

void enable_for_europe() { enabled = true; }

int picture_size() { return full_art ? 0 : 1; }
void set_picture_size(int choice) { full_art = choice == 0; }

void at_hook(std::uint32_t pc) {
    if (!enabled) return;
    switch (pc) {
        case kSpriteFace: sprite_card = g_cpu.R[0] & 0xFFFF; break;
        case kFieldFace: field_card = g_cpu.R[0] & 0xFFFF; break;
        case kDrawField: draw_field_card(); field_card = 0; break;
        case kAddSprite: case kAddScaledSprite: draw_sprite_card(); break;
        case kUpload: before_upload(); break;
    }
}

}  // namespace card_art

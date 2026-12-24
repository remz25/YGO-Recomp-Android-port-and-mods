#include "settings.h"

#include "duel_effects.h"
#include "game_speed.h"
#include "recomp_runtime_ui.h"
#include "runtime.h"

#include <cstring>
#include <fstream>
#include <iterator>

namespace settings {
namespace {

struct Setting {
    const char* key;
    const char* label;
    const char* description;
    const char* const* names;
    int choices;
    const char* file;               // in the app's private folder
    int (*get)();
    void (*set)(int);
};

constexpr const char* kEffects[] = {"Full", "Short", "Off"};
const Setting kSettings[] = {
    {"wct2004.game_speed", "Game speed", "How fast duels, menus and text move. Music keeps its normal speed.",
     game_speed::kNames, static_cast<int>(std::size(game_speed::kNames)), "game_speed.txt", game_speed::choice, game_speed::set_choice},
    {"wct2004.duel_effects", "Duel effects", "Animations of cards, summons, attacks and Life Points. Short: quicker, and none around the large cards. Off: the original duel.",
     kEffects, static_cast<int>(std::size(kEffects)), "duel_effects.txt", duel_effects::level, duel_effects::set_level},
};
constexpr std::size_t kCount = std::size(kSettings);
RecompRuntimeUiItem items[kCount];

const Setting* find(const char* key) {
    for (const Setting& s : kSettings)
        if (!std::strcmp(key, s.key)) return &s;
    return nullptr;
}

int get(const char* key, int* value) {
    const Setting* s = find(key);
    if (!s) return 0;
    *value = s->get();
    return 1;
}

int set(const char* key, int value) {
    const Setting* s = find(key);
    if (!s || value < 0 || value >= s->choices) return 0;
    s->set(value);
    std::ofstream(s->file) << value << '\n';
    return 1;
}

}  // namespace

void configure(gbarecomp::RunOptions& opts) {
    for (std::size_t i = 0; i < kCount; ++i) {
        const Setting& s = kSettings[i];
        int saved = 0;
        if (std::ifstream(s.file) >> saved && saved >= 0 && saved < s.choices) s.set(saved);
        RecompRuntimeUiItem& item = items[i];
        item = {};
        item.key = s.key;
        item.section = "Game";
        item.label = s.label;
        item.description = s.description;
        item.type = RECOMP_RUNTIME_UI_CHOICE;
        item.maximum = s.choices - 1;
        item.step = 1;
        item.choices = s.names;
        item.choice_count = s.choices;
    }
    opts.ui_extra_items = items;
    opts.ui_extra_item_count = kCount;
    opts.ui_get = get;
    opts.ui_set = set;
}

}  // namespace settings

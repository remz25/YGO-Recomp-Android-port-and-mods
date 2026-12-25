#include "settings.h"

#include "boss_music.h"
#include "card_art.h"
#include "duel_effects.h"
#include "game_speed.h"
#include "recomp_runtime_ui.h"
#include "runtime.h"

#include <chrono>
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
constexpr const char* kMusic[] = {"Themes", "Original"};
constexpr const char* kPictures[] = {"Fill the card", "Small"};
const Setting kSettings[] = {
    {"wct2004.game_speed", "Game speed", "How fast duels, menus and text move. Music keeps its normal speed.",
     game_speed::kNames, static_cast<int>(std::size(game_speed::kNames)), "game_speed.txt", game_speed::choice, game_speed::set_choice},
    {"wct2004.duel_effects", "Duel effects", "Animations of cards, summons, attacks and Life Points. Short: quicker, and none around the large cards. Off: the original duel.",
     kEffects, static_cast<int>(std::size(kEffects)), "duel_effects.txt", duel_effects::level, duel_effects::set_level},
    {"wct2004.card_pictures", "Card pictures", "The cards on the field and in the hand: the picture fills the card, or is small in a wide frame. Cards already on the field change when they are drawn again.",
     kPictures, static_cast<int>(std::size(kPictures)), "card_pictures.txt", card_art::picture_size, card_art::set_picture_size},
    {"wct2004.boss_music", "Boss music", "Duels against Yugi, Kaiba, Bakura and the bosses: their themes from Worldwide Edition, or this game's own music. The themes need the boss music file.",
     kMusic, static_cast<int>(std::size(kMusic)), "boss_music.txt", boss_music::choice, boss_music::set_choice},
};
constexpr std::size_t kCount = std::size(kSettings);
RecompRuntimeUiItem items[kCount + 2];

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

constexpr const char* kQuit = "wct2004.quit";
void (*quit_game)() = nullptr;

int action(const char* key) {
    if (std::strcmp(key, kQuit) || !quit_game) return 0;
    static std::chrono::steady_clock::time_point until{};
    const auto now = std::chrono::steady_clock::now();
    if (now > until) until = now + std::chrono::seconds(3);
    else quit_game();
    return 1;
}

}  // namespace

void add_quit(gbarecomp::RunOptions& opts, void (*quit)()) {
    quit_game = quit;
    RecompRuntimeUiItem& item = items[opts.ui_extra_item_count];
    item = {};
    item.key = kQuit;
    item.section = "Game";
    item.label = "Quit game";
    item.description = "Select twice within 3 seconds to quit. The next start then begins at the title screen.";
    item.type = RECOMP_RUNTIME_UI_ACTION;
    ++opts.ui_extra_item_count;
    opts.ui_action = action;
}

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
    RecompRuntimeUiItem& buttons = items[kCount];
    buttons = {};
    buttons.key = "wct2004.buttons";
    buttons.section = "Game";
    buttons.label = "Controller buttons";
    buttons.description = "R2: fast forward while held. Y: fast forward on or off. L2: rewind (Steam Deck). Select + R1: save state. Select + L1: load state. "
                          "The speed of fast forward is under Assist Tools.";
    buttons.type = RECOMP_RUNTIME_UI_ACTION;
    opts.ui_extra_items = items;
    opts.ui_extra_item_count = kCount + 1;
    opts.ui_get = get;
    opts.ui_set = set;
}

}  // namespace settings

# WCT 2004 host for Android (target `main`) and a desktop test build.
#
# The committed generated/ code came from an older engine and covers only ~520
# functions; upstream runs the game with GBARECOMP_FORCE_INTERP=1. This host
# does the same through the engine's interpreter hook (main.cpp), so it links
# an empty dispatch table (no_native_code.cpp) instead of the stale shards.
cmake_minimum_required(VERSION 3.24)
project(Wct2004 VERSION 0.1.0 LANGUAGES C CXX)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(GBARECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../gbarecomp" CACHE PATH "gbarecomp checkout")
set(RECOMP_UI_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../recomp-ui" CACHE PATH "recomp-ui checkout")
set(GBARECOMP_RUNTIME_UI_ROOT "${RECOMP_UI_ROOT}" CACHE PATH "Runtime UI checkout")
set(GBARECOMP_ENABLE_MODS ON CACHE BOOL "" FORCE)
include("${GBARECOMP_ROOT}/cmake/GbaBuildProfile.cmake")
include("${RECOMP_UI_ROOT}/recomp_ui.cmake")
add_subdirectory("${GBARECOMP_ROOT}" "${CMAKE_BINARY_DIR}/gbarecomp_build" EXCLUDE_FROM_ALL)

set(_sources main.cpp boss_music.cpp card_art.cpp card_effects.cpp duel_effects.cpp emulator_keys.cpp game_speed.cpp no_native_code.cpp settings.cpp "${GBARECOMP_ROOT}/src/runtime/game_main.cpp")
if(ANDROID)
    set(_t main)
    add_library(${_t} SHARED ${_sources})
else()
    set(_t wct2004)
    add_executable(${_t} ${_sources})
endif()
target_compile_definitions(${_t} PRIVATE GBAGAME_RECOMP_UI=1
    GBARECOMP_GAME_VERSION="${PROJECT_VERSION}"
    GBARECOMP_DEFAULT_GAME_CONFIG="variants/wct2004/game.toml"
    GBARECOMP_PROGRAM_NAME="./wct2004")
gbarecomp_target_runtime(${_t})

add_library(${_t}_launcher STATIC "${GBARECOMP_ROOT}/src/runtime/game_launcher_boot.cpp")
target_include_directories(${_t}_launcher PRIVATE "${GBARECOMP_ROOT}/src/runtime" "${GBARECOMP_ROOT}/src/gba")
target_compile_definitions(${_t}_launcher PRIVATE GBARECOMP_ENABLE_MODS=1)
set_property(TARGET ${_t}_launcher PROPERTY POSITION_INDEPENDENT_CODE ON)
recomp_target_launcher_ui(${_t}_launcher CONSOLE gba)
target_compile_features(${_t}_launcher PRIVATE cxx_std_20)
if(NOT TARGET SDL2::SDL2)
    find_package(SDL2 REQUIRED)
endif()
target_link_libraries(${_t}_launcher PUBLIC SDL2::SDL2)
target_link_libraries(${_t} PRIVATE ${_t}_launcher)
gbarecomp_target_link_host_stack(${_t} PRIVATE 16777216)

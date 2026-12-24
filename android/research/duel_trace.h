#pragma once
#include "runtime_arm.h"
#include <cstdio>
#include <cstdlib>
extern "C" std::uint8_t bus_read_u8(std::uint32_t); extern "C" std::uint16_t bus_read_u16(std::uint32_t);
extern "C" unsigned long long g_runtime_vblank_starts;
namespace trace {
inline FILE* out() { static FILE* f = [] { const char* p = std::getenv("DUEL_TRACE"); FILE* q = p ? std::fopen(p, "w") : nullptr; if (q) std::setvbuf(q, nullptr, _IOLBF, 4096); return q; }(); return f; }
inline std::uint32_t ret_to[8]; 
inline void on(std::uint32_t pc) {
    // the answer to "may this card be activated?"
    static std::uint32_t gate_lr = 0, gate[5];
    if (gate_lr && pc == gate_lr) {
        gate_lr = 0;
        if (out()) std::fprintf(out(), "%llu GATE card=%u player=%u zone=%u timing=%x lr=%x -> %u\n", g_runtime_vblank_starts, gate[0], gate[1] & 1, gate[1] >> 4 & 63, gate[1] >> 10, gate[2], g_cpu.R[0] & 0xFFFF);
    }
    if (pc == 0x0803E06C) { gate_lr = g_cpu.R[14] & ~1u; gate[0] = bus_read_u16(g_cpu.R[0]); gate[1] = bus_read_u16(g_cpu.R[0] + 2); gate[2] = gate_lr; }
    const char* n = nullptr;
    static std::uint32_t atk_lr = 0;
    if (atk_lr && pc == atk_lr) { atk_lr = 0; if (out()) std::fprintf(out(), "%llu ATKRET %x %x\n", g_runtime_vblank_starts, g_cpu.R[0], g_cpu.R[1]); }
    if (pc == 0x0801A8E0) atk_lr = g_cpu.R[14] & ~1u;
    switch (pc) {
        case 0x080311A4: n = "CMD"; break;      case 0x08031EF0: n = "ENQUEUE"; break;
        case 0x0805A2E0: n = "EVENT"; break;    case 0x0803227A: break;
        case 0x0802D158: n = "GAIN_LP"; break;  case 0x0802CF68: n = "EFFECT_DMG"; break; case 0x0802D000: n = "BATTLE_DMG"; break;
        case 0x0802A584: n = "TO_GRAVE"; break; case 0x0802B628: n = "TRIBUTE"; break; case 0x0802BBB4: n = "BATTLE_GRAVE"; break; case 0x0802A9A0: n = "DESTROY"; break;  case 0x080412F4: break; case 0x0805E7EC: n = "LEAVES"; break; case 0x0805EEB8: n = "GRAVE_HOOK"; break;
        case 0x08064684: n = "BATTLE_A"; break; case 0x08066778: n = "BATTLE_B"; break;                 case 0x08058D1C: n = "WINDOW_SCAN"; break;
        case 0x080338C0: break;                 case 0x08033944: break;
        case 0x0801A8E0: n = "ATKDEF"; break;   case 0x0809972C: case 0x08099730: if ((g_cpu.R[14] >> 12) == 0x8033) n = "RESOLVE"; break;
        default: return;
    }
    // investigation probe only: refuse every Spell of one player at the activation gate
    static const int block = std::getenv("PROBE_BLOCK") ? std::atoi(std::getenv("PROBE_BLOCK")) : -1;
    if (pc == 0x0803E06C && block >= 0 && (bus_read_u8(g_cpu.R[0] + 2) & 1) == block) {
        const std::uint32_t c = bus_read_u16(g_cpu.R[0]), w = bus_read_u16(0x08663A00 + 4 * c + 2);
        if ((w >> 4 & 31) == 22) { if (out()) std::fprintf(out(), "%llu BLOCKED %u\n", g_runtime_vblank_starts, c); g_cpu.R[0] = 0; g_cpu.R[15] = g_cpu.R[14] & ~1u; return; }
    }
    if (!n || !out()) return;
    std::fprintf(out(), "%llu %s %x %x %x %x lr=%x q=%u chain=%u", g_runtime_vblank_starts, n, g_cpu.R[0], g_cpu.R[1], g_cpu.R[2], g_cpu.R[3], g_cpu.R[14] & ~1u, bus_read_u16(0x0201AA24), bus_read_u16(0x0201AA20));
    if (n[0] == 'R') { std::fputs(" entry=", out()); for (int i = 0; i < 20; ++i) std::fprintf(out(), "%02x", bus_read_u8(g_cpu.R[0] + i)); if (g_cpu.R[1]) std::fprintf(out(), " below=%u", bus_read_u16(g_cpu.R[1])); }
    std::fputc('\n', out()); std::fflush(out());
}
}

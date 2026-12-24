// Empty native-code tables: every guest instruction goes through the engine's
// interpreter (see main.cpp). With no compiled cartridge code, no ROM byte is
// baked into this binary, so a data patch can never disagree with it.
#include "native_program.h"

extern "C" const DispatchEntry kDispatchTable[] = {{0xFFFFFFFFu, 0u, 0u, nullptr}};
extern "C" const unsigned kDispatchTableLen = 0;

namespace {
const RuntimeNativeImageDependencies kNoDependencies{nullptr, 0u, true};
const bool registered = [] {
    runtime_register_native_image_dependencies(&kNoDependencies);
    return true;
}();
}

#include "../../config/library-word-argument.hpp"
#include <cstdint>

int main() {
#if defined(ST_NEGATIVE_FLOAT)
    float storage[8] = {};
#elif defined(ST_NEGATIVE_VOLATILE)
    volatile std::uint32_t storage[8] = {};
#else
    std::uint32_t storage[8] = {0x12345678U};
#endif
#if defined(ST_NEGATIVE_SIGNED_WORD)
    auto word = STLibraryStackAddressWord<std::int32_t>(storage);
#elif defined(ST_NEGATIVE_POINTER_INPUT)
    auto *pointer = storage;
    auto word = STLibraryStackAddressWord<std::uint32_t>(pointer);
#else
    auto word = STLibraryStackAddressWord<std::uint32_t>(storage);
#endif
    const void *decoded;
    std::memcpy(&decoded, &word, sizeof(decoded));
    return decoded != storage || storage[0] != 0x12345678U;
}

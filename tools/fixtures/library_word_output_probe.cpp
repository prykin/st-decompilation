#include "../../config/library-word-output.hpp"
#include <cassert>
#include <cstdint>
#include <initializer_list>

// Address-independent fixture for one terminal observable write. Earlier
// reads/writes may alias the destination: the adapter must retain their order.
static int leaf(std::uint32_t *output, void *earlier, std::uint32_t value,
                bool fail, int &calls) {
    ++calls;
    const std::uint32_t prefix = 0xaabc1234;
    if (earlier) std::memcpy(earlier, &prefix, 4);
    if (fail) return -4;
    if (earlier) std::memcpy(&value, earlier, 4);
    if (output) std::memcpy(output, &value, 4);
    return 0;
}

int main() {
    static_assert(sizeof(void *) == 4);
    for (bool fail : {false, true}) {
        for (bool alias : {false, true}) {
            for (std::uint32_t value : {0u, 1u, 0x80000000u, 0xffffffffu}) {
                std::uint32_t original = 0x12345678;
                std::uint32_t bits = original;
                int *adapted;
                std::memcpy(&adapted, &bits, 4);
                int calls = 0, reference_calls = 0;
                auto reference = leaf(&original, alias ? &original : nullptr,
                                      value, fail, reference_calls);
                auto result = STLibraryWordOutput<std::uint32_t>(&adapted,
                    [&](std::uint32_t *word) {
                        return leaf(word, alias ? &adapted : nullptr, value, fail, calls);
                    });
                std::memcpy(&bits, &adapted, 4);
                assert(bits == original && result == reference);
                assert(calls == 1 && reference_calls == 1);
            }
        }
    }
    int calls = 0;
    int **null_output = nullptr;
    auto result = STLibraryWordOutput<std::uint32_t>(null_output,
        [&](std::uint32_t *word) { assert(word == nullptr); ++calls; return -4; });
    assert(result == -4 && calls == 1);
#ifdef ST_NEGATIVE_SCALAR_OUTPUT
    std::uint32_t scalar;
    STLibraryWordOutput<std::uint32_t>(&scalar, [](std::uint32_t *p) { *p = 7; return 0; });
#endif
#ifdef ST_NEGATIVE_NARROW_WORD
    int *pointer;
    STLibraryWordOutput<std::uint16_t>(&pointer, [](std::uint16_t *p) { *p = 7; return 0; });
#endif
#ifdef ST_NEGATIVE_FLOAT_RETURN
    int *pointer;
    STLibraryWordOutput<std::uint32_t>(&pointer, [](std::uint32_t *p) { *p = 7; return 0.0f; });
#endif
}

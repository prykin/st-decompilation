#include "../../config/library-reference-views.hpp"
#include <cassert>
#include <cstdint>
#include <limits>

// No recovered game type: test unaligned representation, bounds and exact
// signed values independently of the declaration/ABI debt in SAPP.
int main() {
    unsigned char storage[12] = {0xa5, 0xa5, 0xa5, 0xa5, 0xa5, 0xa5,
                                 0xa5, 0xa5, 0xa5, 0xa5, 0xa5, 0xa5};
    STLibraryView<std::int32_t, 3>(storage) = std::numeric_limits<std::int32_t>::min();
    assert((STLibraryRead<std::int32_t, 3>(storage) == std::numeric_limits<std::int32_t>::min()));
    assert(storage[2] == 0xa5 && storage[7] == 0xa5);
    STLibraryView<std::uint16_t, 9>(storage) = 0xfff1;
    assert((STLibraryRead<std::uint16_t, 9>(storage) == 0xfff1));
    assert(storage[8] == 0xa5 && storage[11] == 0xa5);
    STLibraryView<std::uint32_t, 3>(storage) = 0xffffffff;
    assert((STLibraryRead<std::int32_t, 3>(storage) == -1));
#ifdef ST_NEGATIVE_VIEW_TEST
    // Must fail compilation: an object view cannot cross its proven extent.
    STLibraryView<std::uint32_t, 10>(storage) = 0;
#endif
}

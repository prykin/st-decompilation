#include "../../config/library-word-alias.hpp"
#include <cstdint>

int main() {
    unsigned int value = 0xffffffffU;
    auto signed_view = STLibraryWordAlias<int>(&value);
    if (*signed_view != -1 || STLibraryWordAlias<unsigned int>(signed_view) != &value) return 1;
    *signed_view = -2;
    if (value != 0xfffffffeU) return 2;
    if (STLibraryWordAlias<int>(static_cast<unsigned int *>(nullptr)) != nullptr) return 3;
#if defined(ST_NEGATIVE_FLOAT)
    STLibraryWordAlias<float>(&value);
#elif defined(ST_NEGATIVE_POINTER)
    STLibraryWordAlias<int *>(&value);
#elif defined(ST_NEGATIVE_VOLATILE)
    volatile unsigned int other = 0; STLibraryWordAlias<int>(&other);
#elif defined(ST_NEGATIVE_CONST)
    const unsigned int other = 0; STLibraryWordAlias<int>(&other);
#elif defined(ST_NEGATIVE_WIDTH)
    unsigned short other = 0; STLibraryWordAlias<short>(&other);
#elif defined(ST_NEGATIVE_SAME_SIGN)
    STLibraryWordAlias<unsigned int>(&value);
#endif
}

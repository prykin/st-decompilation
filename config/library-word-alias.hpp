#pragma once
#include <type_traits>

// C++17 [basic.lval]/8: corresponding signed/unsigned access is permitted.
// The proof producer additionally closes every input-cell use. This helper
// grants no array extent, semantic pointer type, or public ABI contract.
template<class To, class From>
To *STLibraryWordAlias(From *cell) noexcept {
    static_assert(std::is_integral_v<To> && std::is_integral_v<From>);
    static_assert(!std::is_const_v<To> && !std::is_const_v<From> &&
                  !std::is_volatile_v<To> && !std::is_volatile_v<From>);
    static_assert(sizeof(To) == 4 && sizeof(From) == 4 && alignof(To) == alignof(From));
    static_assert(std::is_same_v<std::make_unsigned_t<To>, std::make_unsigned_t<From>>);
    static_assert(std::is_signed_v<To> != std::is_signed_v<From>);
    return reinterpret_cast<To *>(cell);
}

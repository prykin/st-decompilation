#pragma once
#include <cstddef>
#include <cstring>
#include <type_traits>

// Only for a replayed machine LEA/PUSH of an independently bounded neutral
// carrier into an unchanged undefined4 stack slot. This does not recover the
// public parameter domain. The original address bits, not buffer bytes, travel.
template <class Word, class Element, std::size_t Count>
static inline Word STLibraryStackAddressWord(Element (&storage)[Count]) noexcept {
    static_assert(std::is_integral_v<Word> && std::is_unsigned_v<Word> && sizeof(Word) == 4);
    static_assert(std::is_integral_v<Element> && std::is_unsigned_v<Element>);
    static_assert(!std::is_volatile_v<Element> && Count > 0);
    const void *address = storage;
    static_assert(sizeof(address) == sizeof(Word), "x86 pointer-word transport only");
    Word word;
    std::memcpy(&word, &address, sizeof(word));
    return word;
}

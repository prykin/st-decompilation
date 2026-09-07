#pragma once
#include <cstring>
#include <type_traits>

// Instantiated only for an independently proved terminal output store. A
// successful callee writes the whole word; failures leave the destination
// unchanged. No initial zero, numeric conversion, public type or ABI change.
template <class Word, class Pointer, class Call>
static inline auto STLibraryWordOutput(Pointer *destination, Call &&call) {
    static_assert(std::is_integral_v<Word> && sizeof(Word) == 4);
    static_assert(std::is_pointer_v<Pointer> && sizeof(Pointer) == 4);
    static_assert(!std::is_const_v<Pointer> && !std::is_volatile_v<Pointer>);
    Word word;
    using Result = decltype(call(&word));
    static_assert(std::is_integral_v<Result> && sizeof(Result) == 4);
    if (destination == nullptr) return call(nullptr);
    Result result = call(&word);
    if (result == 0) std::memcpy(destination, &word, sizeof(word));
    return result;
}

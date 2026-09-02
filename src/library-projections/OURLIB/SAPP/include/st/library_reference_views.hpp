#pragma once
#include <cstddef>
#include <cstring>
#include <type_traits>

// Exact object-representation views. These do not create semantic members,
// change the installed layout, or assume alignment of the accessed byte range.
template <class T, std::size_t Offset, class Object>
static inline T STLibraryRead(const Object &object) {
    static_assert(std::is_trivially_copyable_v<T>);
    static_assert(Offset + sizeof(T) <= sizeof(Object));
    T result;
    std::memcpy(&result, reinterpret_cast<const unsigned char *>(&object) + Offset, sizeof(T));
    return result;
}

template <class T, std::size_t Offset, class Object>
class STLibraryViewProxy {
    Object &object;
public:
    explicit STLibraryViewProxy(Object &value) : object(value) {}
    operator T() const { return STLibraryRead<T, Offset>(object); }
    STLibraryViewProxy &operator=(T value) {
        static_assert(std::is_trivially_copyable_v<T>);
        static_assert(Offset + sizeof(T) <= sizeof(Object));
        std::memcpy(reinterpret_cast<unsigned char *>(&object) + Offset, &value, sizeof(T));
        return *this;
    }
};
template <class T, std::size_t Offset, class Object>
static inline STLibraryViewProxy<T, Offset, Object> STLibraryView(Object &object) {
    return STLibraryViewProxy<T, Offset, Object>(object);
}

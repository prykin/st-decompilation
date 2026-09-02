#pragma once

// A real, resumable x86 breakpoint, not an abort, a noreturn assertion or an
// empty provider. Continuation assumes the debugger restores the interrupted
// context without editing it. No claim about application exception handling.
#if defined(_MSC_VER) && defined(_M_IX86)
#include <intrin.h>
__forceinline void STLibraryBreakpoint() { __debugbreak(); }
#elif (defined(__i386__) || defined(__x86_64__)) && (defined(__clang__) || defined(__GNUC__))
__attribute__((always_inline)) static inline void STLibraryBreakpoint() {
    __asm__ __volatile__("int3" ::: "memory");
}
#else
#error "The library breakpoint projection requires an x86 breakpoint implementation"
#endif

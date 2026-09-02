#include "../../config/library-breakpoint.hpp"
#include <csignal>
#include <cstdio>

static volatile std::sig_atomic_t traps;
static void continued(int signal) {
    if (signal == SIGTRAP) ++traps;
}

static int run(bool stop, int value) {
    if (stop) STLibraryBreakpoint();
    return value * 7 + 3;
}

int main() {
    if (std::signal(SIGTRAP, continued) == SIG_ERR) return 1;
    if (run(false, 5) != 38 || traps != 0) return 2;
    if (run(true, 9) != 66 || traps != 1) return 3;
    if (run(true, -4) != -25 || traps != 2) return 4;
    std::puts("real INT3 signal/continuation and preserved input fixture passed");
}

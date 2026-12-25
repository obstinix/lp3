// fibonacci N: the Nth Fibonacci number, by a loop and by plain recursion.

#include "arguments.hpp"

constexpr int largestIndex = 92;      // the 93rd does not fit in 64 bits
constexpr int largestRecursive = 40;  // about 331 million calls

long long iterative(int n) {
    long long current = 0;
    unsigned long long next = 1;  // one step ahead, so it needs the extra bit
    for (int i = 0; i < n; i++) {
        unsigned long long sum = current + next;
        current = next;
        next = sum;
    }
    return current;
}

long long recursive(int n, long long& calls) {
    calls++;
    return n < 2 ? n : recursive(n - 1, calls) + recursive(n - 2, calls);
}

int main(int argc, char** argv) {
    if (argc != 2) fail("Usage: fibonacci N");
    int n = static_cast<int>(readNumber(argv[1], "N", 0, largestIndex));
    std::cout << "F(" << n << ") = " << iterative(n) << '\n';
    std::cout << "Loop: " << n << " additions\n";
    if (n > largestRecursive) {
        std::cout << "Recursion: skipped above N = " << largestRecursive << ", because the calls grow by 62% per step\n";
        return 0;
    }
    long long calls = 0;
    recursive(n, calls);
    std::cout << "Recursion: " << calls << " calls\n";
}

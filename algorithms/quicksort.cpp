// quicksort N [SEED]: counts the comparisons of quick sort with a fixed and with a random pivot.

#include <algorithm>
#include <iomanip>
#include <numeric>
#include <random>
#include <vector>

#include "arguments.hpp"

struct Sorter {
    bool randomPivot;
    std::mt19937 random;
    long long comparisons = 0;

    // Moves the pivot to its final position and returns that position.
    int partition(std::vector<int>& a, int low, int high) {
        if (randomPivot) std::swap(a[low + random() % (high - low + 1)], a[high]);
        int boundary = low;
        for (int i = low; i < high; i++) {
            comparisons++;
            if (a[i] < a[high]) std::swap(a[i], a[boundary++]);
        }
        std::swap(a[boundary], a[high]);
        return boundary;
    }

    // Recursing only into the smaller side keeps the call depth below log2(n), even in the worst case.
    void sort(std::vector<int>& a, int low, int high) {
        while (low < high) {
            int middle = partition(a, low, high);
            if (middle - low < high - middle) {
                sort(a, low, middle - 1);
                low = middle + 1;
            } else {
                sort(a, middle + 1, high);
                high = middle - 1;
            }
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 2 && argc != 3) fail("Usage: quicksort N [SEED]");
    int n = static_cast<int>(readNumber(argv[1], "N", 1, 50'000));
    auto seed = static_cast<unsigned>(argc == 3 ? readNumber(argv[2], "SEED", 0, 4294967295) : 1);

    std::vector<int> ascending(n);
    std::iota(ascending.begin(), ascending.end(), 0);
    std::vector<int> shuffled = ascending;
    std::mt19937 random(seed);
    for (int i = n - 1; i > 0; i--) std::swap(shuffled[i], shuffled[random() % (i + 1)]);

    std::cout << std::left << std::setw(16) << "Input" << std::right << std::setw(14) << "last value" << std::setw(14) << "random value" << '\n';
    const std::pair<const char*, std::vector<int>> inputs[] = {
        {"shuffled", shuffled}, {"already sorted", ascending}, {"all equal", std::vector<int>(n, 7)}};
    for (const auto& [name, input] : inputs) {
        std::cout << std::left << std::setw(16) << name << std::right;
        for (bool randomPivot : {false, true}) {
            std::vector<int> a = input;
            Sorter sorter{randomPivot, std::mt19937(seed + 1)};
            sorter.sort(a, 0, n - 1);
            if (!std::is_sorted(a.begin(), a.end())) fail("Internal error: the result is not sorted");
            std::cout << std::setw(14) << sorter.comparisons;
        }
        std::cout << '\n';
    }
    std::cout << "Comparisons, by the value used as pivot\n";
}

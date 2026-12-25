// knapsack CAPACITY WEIGHT:VALUE...: the most valuable items that fit, each used at most once.

#include <algorithm>
#include <vector>

#include "arguments.hpp"

struct Item {
    int weight;
    long long value;
};

// best[i][w] is the highest value using only the first i items and a capacity of w.
std::vector<std::vector<long long>> fill(const std::vector<Item>& items, int capacity) {
    std::vector<std::vector<long long>> best(items.size() + 1, std::vector<long long>(capacity + 1, 0));
    for (std::size_t i = 1; i <= items.size(); i++) {
        const Item& item = items[i - 1];
        for (int w = 0; w <= capacity; w++) {
            best[i][w] = best[i - 1][w];
            if (item.weight <= w) best[i][w] = std::max(best[i][w], best[i - 1][w - item.weight] + item.value);
        }
    }
    return best;
}

int main(int argc, char** argv) {
    if (argc < 3) fail("Usage: knapsack CAPACITY WEIGHT:VALUE...   for example: knapsack 50 10:60 20:100 30:120");
    int capacity = static_cast<int>(readNumber(argv[1], "The capacity", 0, 100'000));
    if (argc > 202) fail("Use at most 200 items");
    std::vector<Item> items;
    for (int i = 2; i < argc; i++) {
        auto [weight, value] = readPair(argv[i], "WEIGHT:VALUE");
        items.push_back({static_cast<int>(readNumber(weight, "A weight", 0, 1'000'000)), readNumber(value, "A value", 0, 1'000'000'000)});
    }

    auto best = fill(items, capacity);
    std::vector<std::size_t> chosen;
    int left = capacity;
    for (std::size_t i = items.size(); i > 0; i--) {
        if (best[i][left] != best[i - 1][left]) {
            chosen.push_back(i);
            left -= items[i - 1].weight;
        }
    }
    std::reverse(chosen.begin(), chosen.end());

    std::cout << "Value " << best[items.size()][capacity] << ", weight " << capacity - left << " of " << capacity << '\n';
    std::cout << "Items:";
    for (std::size_t i : chosen) std::cout << ' ' << i;
    std::cout << (chosen.empty() ? " none\n" : "\n");
}

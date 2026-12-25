// huffman SYMBOL:COUNT...: an optimal prefix code for the given symbol counts.

#include <algorithm>
#include <map>
#include <memory>
#include <queue>
#include <vector>

#include "arguments.hpp"

struct Node {
    long long count;
    int order;  // breaks ties, so the same input always gives the same codes
    std::string symbol;
    std::unique_ptr<Node> left;
    std::unique_ptr<Node> right;
};

struct Later {
    bool operator()(const Node* a, const Node* b) const {
        return a->count != b->count ? a->count > b->count : a->order > b->order;
    }
};

void collect(const Node& node, const std::string& code, std::map<std::string, std::string>& codes) {
    if (!node.left) {
        codes[node.symbol] = code.empty() ? "0" : code;  // a single symbol still needs one bit
        return;
    }
    collect(*node.left, code + "0", codes);
    collect(*node.right, code + "1", codes);
}

std::map<std::string, std::string> huffman(const std::map<std::string, long long>& counts) {
    std::priority_queue<Node*, std::vector<Node*>, Later> queue;
    int order = 0;
    for (const auto& [symbol, count] : counts) queue.push(new Node{count, order++, symbol, nullptr, nullptr});
    auto take = [&] {
        std::unique_ptr<Node> node(queue.top());
        queue.pop();
        return node;
    };
    while (queue.size() > 1) {
        std::unique_ptr<Node> left = take();
        std::unique_ptr<Node> right = take();
        long long count = left->count + right->count;
        queue.push(new Node{count, order++, "", std::move(left), std::move(right)});
    }
    std::map<std::string, std::string> codes;
    collect(*take(), "", codes);
    return codes;
}

int main(int argc, char** argv) {
    if (argc < 2) fail("Usage: huffman SYMBOL:COUNT...   for example: huffman a:5 b:9 c:12");
    std::map<std::string, long long> counts;
    for (int i = 1; i < argc; i++) {
        auto [symbol, count] = readPair(argv[i], "SYMBOL:COUNT");
        if (!counts.emplace(symbol, readNumber(count, "The count of " + symbol, 1, 1'000'000'000)).second) fail("'" + symbol + "' is listed twice");
    }

    long long total = 0;
    long long bits = 0;
    for (const auto& [symbol, code] : huffman(counts)) {
        std::cout << symbol << ' ' << code << '\n';
        total += counts[symbol];
        bits += counts[symbol] * static_cast<long long>(code.size());
    }
    int fixed = 1;
    while ((1ull << fixed) < counts.size()) fixed++;
    std::cout << bits << " bits, " << total * fixed << " with " << fixed << " bits per symbol\n";
}

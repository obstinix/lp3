// nqueens N [--all]: counts the ways to place N queens so that none attacks another.

#include <vector>

#include "arguments.hpp"

class Board {
public:
    explicit Board(int n) : n_(n), columns_(n), rising_(2 * n), falling_(2 * n) {}

    std::vector<std::vector<int>> solve() {
        place(0);
        return solutions_;
    }

private:
    void place(int row) {
        if (row == n_) {
            solutions_.push_back(queens_);
            return;
        }
        for (int column = 0; column < n_; column++) {
            if (columns_[column] || rising_[row + column] || falling_[row - column + n_]) continue;
            set(row, column, true);
            queens_.push_back(column);
            place(row + 1);
            queens_.pop_back();
            set(row, column, false);
        }
    }

    void set(int row, int column, bool taken) {
        columns_[column] = rising_[row + column] = falling_[row - column + n_] = taken;
    }

    int n_;
    std::vector<bool> columns_;
    std::vector<bool> rising_;
    std::vector<bool> falling_;
    std::vector<int> queens_;
    std::vector<std::vector<int>> solutions_;
};

int main(int argc, char** argv) {
    bool all = argc == 3 && std::string(argv[2]) == "--all";
    if (argc != 2 && !all) fail("Usage: nqueens N [--all]");
    int n = static_cast<int>(readNumber(argv[1], "N", 1, 12));
    auto solutions = Board(n).solve();
    std::cout << solutions.size() << " solutions for " << n << " queens\n";
    for (std::size_t i = 0; i < solutions.size() && (all || i == 0); i++) {
        std::cout << '\n';
        for (int column : solutions[i]) {
            for (int c = 0; c < n; c++) std::cout << (c == column ? 'Q' : '.') << (c + 1 < n ? " " : "\n");
        }
    }
}

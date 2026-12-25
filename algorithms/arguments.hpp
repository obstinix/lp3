#pragma once
// Reads whole numbers from the command line and explains what is wrong with bad ones.

#include <charconv>
#include <cstdlib>
#include <iostream>
#include <string>

[[noreturn]] inline void fail(const std::string& message) {
    std::cerr << message << '\n';
    std::exit(1);
}

inline long long readNumber(const std::string& text, const std::string& what, long long low, long long high) {
    long long value = 0;
    auto [end, error] = std::from_chars(text.data(), text.data() + text.size(), value);
    if (error != std::errc() || end != text.data() + text.size() || value < low || value > high) {
        fail(what + " must be a whole number from " + std::to_string(low) + " to " + std::to_string(high) + ", got '" + text + "'");
    }
    return value;
}

// Splits "a:b" at its last colon, so that ':' itself can be the first part.
inline std::pair<std::string, std::string> readPair(const std::string& text, const std::string& usage) {
    std::size_t colon = text.rfind(':');
    if (colon == std::string::npos || colon == 0 || colon + 1 == text.size()) fail("'" + text + "' is not in the form " + usage);
    return {text.substr(0, colon), text.substr(colon + 1)};
}

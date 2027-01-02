// bits/stdc++.h para los compiladores que no lo traen (Apple clang con libc++).
#pragma once
// Lo que C++17 quitó y g++ sigue admitiendo: random_shuffle, bind2nd, binary_function…
#define _LIBCPP_ENABLE_CXX17_REMOVED_AUTO_PTR
#define _LIBCPP_ENABLE_CXX17_REMOVED_BINDERS
#define _LIBCPP_ENABLE_CXX17_REMOVED_RANDOM_SHUFFLE
#define _LIBCPP_ENABLE_CXX17_REMOVED_UNARY_BINARY_FUNCTION
#define _LIBCPP_ENABLE_CXX20_REMOVED_BINDER_TYPEDEFS
#define _LIBCPP_ENABLE_CXX20_REMOVED_NEGATORS
#define _LIBCPP_ENABLE_CXX20_REMOVED_TYPE_TRAITS

#include <algorithm>
#include <any>
#include <array>
#include <atomic>
#include <bitset>
#include <cassert>
#include <cctype>
#include <cerrno>
#include <cfenv>
#include <cfloat>
#include <charconv>
#include <chrono>
#include <cinttypes>
#include <climits>
#include <clocale>
#include <cmath>
#include <complex>
#include <condition_variable>
#include <csignal>
#include <cstdarg>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <cwchar>
#include <cwctype>
#include <deque>
#include <exception>
#include <forward_list>
#include <fstream>
#include <functional>
#include <future>
#include <initializer_list>
#include <iomanip>
#include <ios>
#include <iosfwd>
#include <iostream>
#include <istream>
#include <iterator>
#include <limits>
#include <list>
#include <locale>
#include <map>
#include <memory>
#include <mutex>
#include <new>
#include <numeric>
#include <optional>
#include <ostream>
#include <queue>
#include <random>
#include <ratio>
#include <regex>
#include <set>
#include <shared_mutex>
#include <sstream>
#include <stack>
#include <stdexcept>
#include <streambuf>
#include <string>
#include <string_view>
#include <system_error>
#include <thread>
#include <tuple>
#include <type_traits>
#include <typeindex>
#include <typeinfo>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <valarray>
#include <variant>
#include <vector>
#if __cplusplus > 201703L
#include <bit>
#include <compare>
#include <concepts>
#include <numbers>
#include <ranges>
#include <span>
#endif

// En g++, un bitset sabe además cuál es su primer uno, b._Find_first(), y el que va detrás del i, b._Find_next(i).
namespace std {
template <size_t N> struct __viz_bitset : bitset<N> {
  using bitset<N>::bitset;
  __viz_bitset() = default;
  constexpr __viz_bitset(const bitset<N>& b) : bitset<N>(b) {}
  size_t _Find_next(size_t i) const {
    if (++i >= N) return N;
    if constexpr (sizeof(bitset<N>) == (N + 63) / 64 * 8) {      // de 64 en 64
      const char* p = reinterpret_cast<const char*>(this);
      unsigned long long x;
      size_t w = i / 64;
      memcpy(&x, p + 8 * w, 8);
      for (x &= ~0ull << i % 64; !x; memcpy(&x, p + 8 * w, 8)) if (++w * 64 >= N) return N;
      i = 64 * w + __builtin_ctzll(x);
    } else while (i < N && !(*this)[i]) ++i;
    return i < N ? i : N;
  }
  size_t _Find_first() const { return _Find_next(size_t(-1)); }
  __viz_bitset operator~() const { return bitset<N>::operator~(); }
  __viz_bitset operator<<(size_t k) const { return bitset<N>::operator<<(k); }
  __viz_bitset operator>>(size_t k) const { return bitset<N>::operator>>(k); }
  friend __viz_bitset operator&(const __viz_bitset& a, const __viz_bitset& b) { __viz_bitset c(a); c &= b; return c; }
  friend __viz_bitset operator|(const __viz_bitset& a, const __viz_bitset& b) { __viz_bitset c(a); c |= b; return c; }
  friend __viz_bitset operator^(const __viz_bitset& a, const __viz_bitset& b) { __viz_bitset c(a); c ^= b; return c; }
};
template <size_t N> struct hash<__viz_bitset<N>> : hash<bitset<N>> {};
}  // namespace std
#define bitset __viz_bitset

// Dos funciones internas de la biblioteca de g++ que usa todo el mundo.
namespace std {
constexpr int __lg(int n) { return 31 - __builtin_clz(unsigned(n)); }
constexpr unsigned __lg(unsigned n) { return 31 - __builtin_clz(n); }
constexpr long __lg(long n) { return 63 - __builtin_clzll((unsigned long long)n); }
constexpr unsigned long __lg(unsigned long n) { return 63 - __builtin_clzll(n); }
constexpr long long __lg(long long n) { return 63 - __builtin_clzll((unsigned long long)n); }
constexpr unsigned long long __lg(unsigned long long n) { return 63 - __builtin_clzll(n); }
template <class T> constexpr T __mcd(T a, T b) {
  while (b != 0) { T r = a % b; a = b; b = r; }
  return a;
}
}  // namespace std
#define __gcd __mcd                      // libc++ tiene un std::__gcd suyo que no admite enteros con signo

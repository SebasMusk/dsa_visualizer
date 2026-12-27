// viejo.hpp — lo que valía hasta C++17 y C++20 quitó. En los jueces se sigue usando, y aquí se compila con C++20.
#pragma once
#include <bits/stdc++.h>
#include <any>                           // el bits/stdc++.h de g++ 8 no trae estos cuatro
#include <optional>
#include <string_view>
#include <variant>

#if __cplusplus >= 202002L
namespace std {
// char s[N]; cin >> s + 1;    (cin >> s, con el array entero, sigue valiendo)
template <class P, enable_if_t<is_same_v<remove_cv_t<remove_reference_t<P>>, char*>, int> = 0>
istream& operator>>(istream& i, P&& s) {
  string t;
  i >> t;
  memcpy(s, t.c_str(), t.size() + 1);
  return i;
}
}  // namespace std
#endif

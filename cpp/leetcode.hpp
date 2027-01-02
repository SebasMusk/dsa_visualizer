// leetcode.hpp — el juez de una clase Solution sin main: lee la entrada como sale en LeetCode y escribe lo que devuelve.
// Lo que llama al método lo escribe leetcode.py, que sabe qué parámetros tiene. Solo se incluye en esos programas.
#pragma once
#include <bits/stdc++.h>

namespace __lc {
using std::string;

// ── La entrada ────────────────────────────────────────────────────────────────
struct Entrada {
  string s;
  std::vector<std::pair<string, size_t>> valores;        // cómo se llama y dónde empieza cada uno
  Entrada() {
    s.assign(std::istreambuf_iterator<char>(std::cin), {});
    // De un ejemplo copiado entero (Input: … Output: … Explanation: …), solo la entrada
    for (const char* que : {"Input", "Entrada"}) if (const size_t i = salta(0); empieza(i, que)) { s.erase(0, i + strlen(que)); if (const size_t j = salta(0); j < s.size() && s[j] == ':') s.erase(0, j + 1); }
    for (size_t i = s.find('\n'); i != string::npos; i = s.find('\n', i + 1))
      for (const char* que : {"Output", "Salida", "Explanation", "Explicación"}) if (i != string::npos && empieza(salta(i), que)) { s.resize(i); i = 0; break; }
    for (size_t i = 0; (i = salta(i)) < s.size();) {
      size_t j = i; string nombre;
      while (j < s.size() && (isalnum((unsigned char)s[j]) || s[j] == '_')) ++j;
      const size_t fin = j;
      while (j < s.size() && isspace((unsigned char)s[j])) ++j;
      if (fin > i && !isdigit((unsigned char)s[i]) && j < s.size() && s[j] == '=') { nombre = s.substr(i, fin - i); i = salta(j + 1); }
      valores.push_back({nombre, i});
      const size_t sigue = acaba(i);
      if (sigue == i) break;
      i = sigue;
    }
  }
  bool empieza(size_t i, const char* que) const { for (; *que; ++que, ++i) if (i >= s.size() || tolower((unsigned char)s[i]) != tolower((unsigned char)*que)) return false; return true; }
  size_t salta(size_t i) const { while (i < s.size() && (isspace((unsigned char)s[i]) || s[i] == ',' || s[i] == ';')) ++i; return i; }
  size_t acaba(size_t i) const {                           // detrás del valor que empieza en i
    if (i < s.size() && (s[i] == '"' || s[i] == '\'')) { const char c = s[i++]; while (i < s.size() && s[i] != c) i += s[i] == '\\' ? 2 : 1; return std::min(i + 1, s.size()); }
    if (i < s.size() && s[i] == '[') { for (i = salta(i + 1); i < s.size() && s[i] != ']'; i = salta(i)) { const size_t j = acaba(i); if (j == i) break; i = j; } return std::min(i + 1, s.size()); }
    while (i < s.size() && !strchr(",];\n \t\r", s[i])) ++i;
    return i;
  }
  /** Dónde está el parámetro número k: por su nombre, si los hay; si no, en orden. */
  size_t donde(size_t k, const char* nombre) const {
    for (auto& [n, i] : valores) if (*nombre && n == nombre) return i;
    if (k < valores.size()) return valores[k].second;
    std::cerr << "LEETCODE falta " << nombre; exit(77);
  }
  std::vector<size_t> trozos(size_t i) const {             // dónde empieza cada elemento de una lista
    std::vector<size_t> r;
    if (i >= s.size() || s[i] != '[') return r;
    for (i = salta(i + 1); i < s.size() && s[i] != ']'; i = salta(i)) { r.push_back(i); const size_t j = acaba(i); if (j == i) break; i = j; }
    return r;
  }
};

template <class T> struct es_vector : std::false_type {};
template <class T, class A> struct es_vector<std::vector<T, A>> : std::true_type {};
template <class T, class = void> struct es_lista : std::false_type {};
template <class T> struct es_lista<T*, std::void_t<decltype(std::declval<T*>()->next), decltype(std::declval<T*>()->val)>> : std::true_type {};
template <class T, class = void> struct es_arbol : std::false_type {};
template <class T> struct es_arbol<T*, std::void_t<decltype(std::declval<T*>()->left), decltype(std::declval<T*>()->right), decltype(std::declval<T*>()->val)>> : std::true_type {};
template <class T> inline constexpr bool no_se = false;

template <class T> T lee(const Entrada& e, size_t i) {
  const string& s = e.s;
  if constexpr (std::is_same_v<T, bool>) return s.compare(i, 4, "true") == 0 || s[i] == '1';
  else if constexpr (std::is_same_v<T, char>) return s[i] == '"' || s[i] == '\'' ? s[i + 1] : s[i];
  else if constexpr (std::is_floating_point_v<T>) return (T)strtod(s.c_str() + i, nullptr);
  else if constexpr (std::is_integral_v<T>) return std::is_unsigned_v<T> ? (T)strtoull(s.c_str() + i, nullptr, 10) : (T)strtoll(s.c_str() + i, nullptr, 10);
  else if constexpr (std::is_same_v<T, string>) {
    const size_t j = e.acaba(i);
    if (s[i] != '"' && s[i] != '\'') return s.substr(i, j - i);
    string r;
    for (size_t k = i + 1; k + 1 < j; ++k) { if (s[k] == '\\' && k + 2 < j) { ++k; r += s[k] == 'n' ? '\n' : s[k] == 't' ? '\t' : s[k]; } else r += s[k]; }
    return r;
  }
  else if constexpr (es_vector<T>::value) { T r; for (size_t k : e.trozos(i)) r.push_back(lee<typename T::value_type>(e, k)); return r; }
  else if constexpr (es_lista<T>::value) {
    using N = std::remove_pointer_t<T>;
    T cabeza = nullptr;
    auto v = e.trozos(i);
    for (size_t k = v.size(); k--;) { T n = new N(); n->val = lee<std::decay_t<decltype(n->val)>>(e, v[k]); n->next = cabeza; cabeza = n; }
    return cabeza;
  }
  else if constexpr (es_arbol<T>::value) {                 // por niveles, sin los hijos de los que no están
    using N = std::remove_pointer_t<T>;
    auto v = e.trozos(i);
    auto hazlo = [&](size_t k) -> T { if (k >= v.size() || s[v[k]] == 'n') return nullptr; T n = new N(); n->val = lee<std::decay_t<decltype(n->val)>>(e, v[k]); return n; };
    T raiz = hazlo(0);
    std::deque<T> fila;
    if (raiz) fila.push_back(raiz);
    for (size_t k = 1; !fila.empty() && k < v.size(); k += 2) {
      T n = fila.front(); fila.pop_front();
      n->left = hazlo(k); n->right = hazlo(k + 1);
      if (n->left) fila.push_back(n->left);
      if (n->right) fila.push_back(n->right);
    }
    return raiz;
  }
  else static_assert(no_se<T>, "LEETCODE_TIPO");
}

// ── Lo que devuelve ───────────────────────────────────────────────────────────
template <class T> void escribe(std::ostream& o, const T& x) {
  if constexpr (std::is_same_v<T, bool>) o << (x ? "true" : "false");
  else if constexpr (std::is_same_v<T, char>) o << '"' << x << '"';
  else if constexpr (std::is_floating_point_v<T>) { char b[64]; snprintf(b, sizeof b, "%.5f", (double)x); o << b; }
  else if constexpr (std::is_arithmetic_v<T>) o << x;
  else if constexpr (std::is_same_v<T, string>) o << '"' << x << '"';
  else if constexpr (es_vector<T>::value) { o << '['; for (size_t i = 0; i < x.size(); ++i) { if (i) o << ','; escribe(o, static_cast<typename T::value_type>(x[i])); } o << ']'; }
  else if constexpr (es_lista<T>::value) { o << '['; int n = 0; for (auto p = x; p && n < 10000; p = p->next) { if (n++) o << ','; escribe(o, p->val); } o << ']'; }
  else if constexpr (es_arbol<T>::value) {
    std::vector<string> dice; std::deque<T> fila{x};
    while (!fila.empty() && dice.size() < 10000) {
      T n = fila.front(); fila.pop_front();
      if (!n) { dice.push_back("null"); continue; }
      std::ostringstream v; escribe(v, n->val); dice.push_back(v.str());
      fila.push_back(n->left); fila.push_back(n->right);
    }
    while (!dice.empty() && dice.back() == "null") dice.pop_back();
    o << '['; for (size_t i = 0; i < dice.size(); ++i) o << (i ? "," : "") << dice[i]; o << ']';
  }
  else static_assert(no_se<T>, "LEETCODE_TIPO");
}
}  // namespace __lc

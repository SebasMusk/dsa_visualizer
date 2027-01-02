// ext/pb_ds para los compiladores que no lo traen (Apple clang con libc++).
//
// Lo que se usa en los concursos, hecho con la biblioteca estándar: tree con find_by_order y order_of_key,
// gp_hash_table, cc_hash_table y priority_queue con modify. Da los mismos resultados, pero order_of_key y
// find_by_order cuentan de uno en uno: para dibujar un programa sobra, y al juez se manda el código de siempre.
#pragma once
#include <functional>
#include <iterator>
#include <map>
#include <memory>
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <utility>

namespace __gnu_pbds {

struct null_type {};
using null_mapped_type = null_type;

// ── tree ──────────────────────────────────────────────────────────────────────
struct rb_tree_tag {};
struct splay_tree_tag {};
struct ov_tree_tag {};
template <class, class, class, class> struct null_node_update {};
template <class, class, class, class> struct tree_order_statistics_node_update {};

namespace shim {
template <class K, class M, class C> struct ordenado { using tipo = std::map<K, M, C>; static const K& clave(const std::pair<const K, M>& x) { return x.first; } };
template <class K, class C> struct ordenado<K, null_type, C> { using tipo = std::set<K, C>; static const K& clave(const K& x) { return x; } };
template <class K, class M, class H, class E> struct disperso { using tipo = std::unordered_map<K, M, H, E>; };
template <class K, class H, class E> struct disperso<K, null_type, H, E> { using tipo = std::unordered_set<K, H, E>; };
struct nada { nada() {} nada(size_t) {} };             // gp_hash_table<int, int> h({}, {}, {}, {}, {1 << 16});
}  // namespace shim

template <class K, class M, class C = std::less<K>, class Etiqueta = rb_tree_tag, template <class, class, class, class> class Actualiza = null_node_update,
          class A = std::allocator<char>>
struct tree : shim::ordenado<K, M, C>::tipo {
  using base = typename shim::ordenado<K, M, C>::tipo;
  using base::base;
  using iterator = typename base::iterator;
  using const_iterator = typename base::const_iterator;
  using point_iterator = iterator;
  using point_const_iterator = const_iterator;
  tree() = default;
  iterator find_by_order(size_t k) { return k < this->size() ? std::next(this->begin(), k) : this->end(); }
  const_iterator find_by_order(size_t k) const { return k < this->size() ? std::next(this->begin(), k) : this->end(); }
  // Con less_equal, que es como se guardan repetidos, también cuenta solo los menores.
  size_t order_of_key(const K& x) const {
    const auto menor = this->key_comp();
    size_t n = 0;
    for (const auto& e : *this) {
      const K& k = shim::ordenado<K, M, C>::clave(e);
      if (menor(x, k) || !menor(k, x)) break;
      ++n;
    }
    return n;
  }
  void join(tree& otro) { this->merge(otro); otro.clear(); }
  void split(const K& x, tree& otro) {                   // los mayores que x pasan al otro
    otro.clear();
    for (auto it = this->upper_bound(x); it != this->end();) otro.insert(this->extract(it++));
  }
};

// ── Tablas hash ───────────────────────────────────────────────────────────────
template <class = int, class = int> struct direct_mask_range_hashing {};
template <class = int, class = int> struct direct_mod_range_hashing {};
template <class = int> struct linear_probe_fn {};
template <class = int> struct quadratic_probe_fn {};
template <class = int> struct hash_exponential_size_policy {};
template <class = int> struct hash_prime_size_policy {};
template <bool = false, class = int> struct hash_load_check_resize_trigger {};
template <class = int, class = int, bool = false, class = int> struct hash_standard_resize_policy {};

template <class K, class M, class H = std::hash<K>, class E = std::equal_to<K>, class... Resto>
struct gp_hash_table : shim::disperso<K, M, H, E>::tipo {
  using base = typename shim::disperso<K, M, H, E>::tipo;
  using base::base;
  using point_iterator = typename base::iterator;
  gp_hash_table() = default;
  gp_hash_table(const H& h) : base(8, h) {}
  gp_hash_table(shim::nada, shim::nada, shim::nada, shim::nada, shim::nada) {}
  void resize(size_t) {}
};
template <class K, class M, class H = std::hash<K>, class E = std::equal_to<K>, class... Resto>
struct cc_hash_table : gp_hash_table<K, M, H, E> { using gp_hash_table<K, M, H, E>::gp_hash_table; cc_hash_table() = default; };

}  // namespace __gnu_pbds

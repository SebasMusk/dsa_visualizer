// La cola de prioridad de pb_ds, la que deja cambiar un elemento que ya está dentro (ver assoc_container.hpp).
#pragma once
#include <functional>
#include <set>
#include <utility>

namespace __gnu_pbds {

struct pairing_heap_tag {};
struct binary_heap_tag {};
struct binomial_heap_tag {};
struct rc_binomial_heap_tag {};
struct thin_heap_tag {};

template <class T, class C = std::less<T>, class Etiqueta = pairing_heap_tag, class A = std::allocator<char>>
class priority_queue {
  struct Antes { C c; bool operator()(const T& a, const T& b) const { return c(b, a); } };      // el que manda, el primero
  std::multiset<T, Antes> s;

 public:
  using value_type = T;
  using size_type = size_t;
  using iterator = typename std::multiset<T, Antes>::iterator;
  using const_iterator = typename std::multiset<T, Antes>::const_iterator;
  using point_iterator = iterator;
  using point_const_iterator = const_iterator;
  priority_queue() = default;
  template <class I> priority_queue(I a, I b) : s(a, b) {}
  point_iterator push(const T& x) { return s.insert(x); }
  const T& top() const { return *s.begin(); }
  void pop() { s.erase(s.begin()); }
  void erase(point_iterator it) { s.erase(it); }
  void modify(point_iterator it, const T& x) { auto n = s.extract(it); n.value() = x; s.insert(std::move(n)); }      // el nodo es el mismo: `it` sigue valiendo
  void join(priority_queue& otra) { s.merge(otra.s); }
  void clear() { s.clear(); }
  void swap(priority_queue& otra) { s.swap(otra.s); }
  bool empty() const { return s.empty(); }
  size_t size() const { return s.size(); }
  iterator begin() const { return s.begin(); }
  iterator end() const { return s.end(); }
};

}  // namespace __gnu_pbds

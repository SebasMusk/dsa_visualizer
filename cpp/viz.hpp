// viz.hpp — lo que el trazador mete en el programa para mirar sus variables.
//
// cpp/instrumentar.py inserta en el código:
//   vz_var   una variable que existe a partir de ahí   (deja de verse al salir de su bloque)
//   vz_frame una llamada a una función
//   vz_step  antes de cada instrucción: apunta lo que haya cambiado
//   vz_fin   detrás de la última de un bloque, y al empezar cada vuelta de un for: igual, pero aún no se sabe qué línea sigue
//   vz_linea al volver al principio de un bucle: lo que cambie ahora es cosa de esa línea
//   vz_vuelta  al empezar cada vuelta de un for (x : v), para saber por qué elemento va, y vz_acaba al salir
//   vz_if    antes de un if, y vz_si al entrar en él
//   vz_ret   alrededor de lo que devuelve un return
// y en cada struct del usuario un método __viz_fields() que enseña sus campos, también los privados.
//
// Aquí solo están las plantillas, que dependen de los tipos de cada programa. Todo lo que no
// depende de ellos está en viz.cpp, que se compila una vez: así cada edición tarda la mitad.
#pragma once
#include <bits/stdc++.h>

// ── Archivos ──────────────────────────────────────────────────────────────────
// En USACO y en algunos regionales se lee de «problema.in» y se escribe en «problema.out». Aquí no hay archivos:
// lo que se abre para leer es la entrada que se ha pegado, y lo que se abre para escribir, la salida.
namespace std {
struct __viz_tubo : streambuf {
  FILE* f;
  explicit __viz_tubo(FILE* f) : f(f) {}
  int_type underflow() override { const int c = getc(f); return c == EOF ? traits_type::eof() : ungetc(c, f); }
  int_type uflow() override { const int c = getc(f); return c == EOF ? traits_type::eof() : c; }
  int_type overflow(int_type c) override { return c == traits_type::eof() || putc(c, f) == EOF ? traits_type::eof() : c; }
  int sync() override { return fflush(f); }
};
template <class Flujo, int entrada> struct __viz_archivo : Flujo {
  __viz_tubo tubo;
  template <class... A> explicit __viz_archivo(const A&...) : Flujo(nullptr), tubo(entrada ? stdin : stdout) { this->rdbuf(&tubo); }
  template <class... A> void open(const A&...) {}
  void close() { this->flush_(); }
  void flush_() { if (!entrada) tubo.pubsync(); }
  bool is_open() const { return true; }
};
using __viz_ifstream = __viz_archivo<istream, 1>;
using __viz_ofstream = __viz_archivo<ostream, 0>;
inline FILE* __viz_freopen(const char*, const char*, FILE* f) { return f; }
inline FILE* __viz_fopen(const char*, const char* modo) { return *modo == 'r' ? stdin : stdout; }
}  // namespace std
using std::__viz_freopen, std::__viz_fopen;
#define ifstream __viz_ifstream
#define ofstream __viz_ofstream
#define freopen __viz_freopen
#define fopen __viz_fopen

namespace __viz {

constexpr int CAP = 300, CAP2 = 64;      // elementos que se guardan de una lista / de una fila larga
constexpr int CELDAS = 4096;             // valores que se guardan de una variable en un paso
#define VZ_NADA "\"¿?\""                 // sin inicializar

// ── Lo que hace viz.cpp ───────────────────────────────────────────────────────
using Escribe = bool (*)(std::string&, const void*);
extern int quedan;                       // valores que aún caben en la variable que se está escribiendo
extern size_t largo;                     // tamaño real de la última lista escrita
void esc(std::string& o, std::string_view s);                         // texto → JSON
void entero(std::string& o, long long v);
void natural(std::string& o, unsigned long long v);
void enorme(std::string& o, unsigned __int128 v, bool negativo);
void decimal(std::string& o, double v);
bool sin_iniciar(const void* p, size_t n, char clase);                // ¿sigue con el relleno de fábrica?
bool legible(const void* p, size_t n);
void cola_repetida(std::string& o, const std::vector<size_t>& marcas, size_t base, size_t n);
bool nodo(std::string& o, const void* p, size_t tam, size_t alinea, void (*fn)(std::string&, const void*), const char* clase);
// ¿Es `e` la dirección de un elemento de `c`? Escribe cuál: su posición o, en un mapa, su clave. `que`: POS, FIN (¿es el final?) o VALOR (lo que hay en él).
enum Que { POS, FIN, VALOR };
using Donde = bool (*)(std::string& o, const void* c, const void* e, const std::type_info& t, Que que);
bool senala(std::string& o, const void* e, const std::type_info& t, bool dentro);      // un iterador → {"@": ["v", 2]}; dentro de otra cosa, "→ 7": lo que hay ahí
void registra(const std::string& nombre, const void* p, Escribe fn, const char* tipo, const char* clase, Donde donde);
size_t cuantas();
void quita_desde(size_t marca);
void paso(int linea, const char* llamada = nullptr, bool detras = false);
void va_por(int linea);
void vuelta(int linea);
void acaba(int linea);
void pregunta(int linea);
void entra();
bool dentro_de_funcion();                // hay una llamada abierta (no solo main) y la traza sigue viva
void sale(int linea, const std::string& valor, int ret, const std::string& nodo);
void vz_libera(void* p) noexcept;
void vz_reserva(void* p) noexcept;

// ── Qué es cada tipo ─────────────────────────────────────────────────────────
template <class T> using limpio = std::remove_cv_t<std::remove_reference_t<T>>;
struct W;
template <class T, class = void> struct es_struct : std::false_type {};
template <class T> struct es_struct<T, std::void_t<decltype(std::declval<const T&>().__viz_fields(std::declval<W&>()))>> : std::true_type {};
template <class T, class = void> struct es_rango : std::false_type {};
template <class T> struct es_rango<T, std::void_t<decltype(std::begin(std::declval<const T&>())), decltype(std::end(std::declval<const T&>()))>> : std::true_type {};
template <class T, class = void> struct es_mapa : std::false_type {};
template <class T> struct es_mapa<T, std::void_t<typename T::mapped_type>> : std::bool_constant<!std::is_empty_v<typename T::mapped_type>> {};      // el ordered_set de pb_ds es un «mapa a nada»
template <class T, class = void> struct es_conjunto : std::false_type {};
template <class T> struct es_conjunto<T, std::void_t<typename T::key_type>> : std::bool_constant<!es_mapa<T>::value> {};
template <class T> struct es_par : std::false_type {};
template <class A, class B> struct es_par<std::pair<A, B>> : std::true_type {};
template <class T> struct es_tupla : std::false_type {};
template <class... A> struct es_tupla<std::tuple<A...>> : std::true_type {};
template <class T> struct es_bits : std::false_type {};
template <size_t N> struct es_bits<std::bitset<N>> : std::true_type {};
template <class T> struct es_complejo : std::false_type {};
template <class T> struct es_complejo<std::complex<T>> : std::true_type {};
template <class T> struct es_deque : std::false_type {};
template <class T, class A> struct es_deque<std::deque<T, A>> : std::true_type {};
template <class T> struct listo : std::false_type {};                    // unique_ptr y shared_ptr
template <class T, class D> struct listo<std::unique_ptr<T, D>> : std::true_type {};
template <class T> struct listo<std::shared_ptr<T>> : std::true_type {};
// De un iterador no se lee a qué apunta, que puede haberse borrado: se busca su dirección entre los elementos de lo que
// hay a la vista. Los que van del revés no valen: para saber su dirección tienen que moverse.
template <class T> struct del_reves : std::false_type {};
template <class I> struct del_reves<std::reverse_iterator<I>> : std::true_type {};
template <class T, class = void> struct es_iterador : std::false_type {};
template <class T> struct es_iterador<T, std::enable_if_t<std::is_class_v<T> && !del_reves<T>::value && std::is_lvalue_reference_v<typename std::iterator_traits<T>::reference> &&
                                                         std::is_base_of_v<std::forward_iterator_tag, typename std::iterator_traits<T>::iterator_category>>> : std::true_type {};
template <class P> inline constexpr bool es_casilla = !std::is_same_v<P, char> && (std::is_arithmetic_v<P> || es_par<P>::value || es_tupla<P>::value || std::is_same_v<P, std::string>);      // int* p = lower_bound(a, a + n, x)
// stack, queue y priority_queue guardan sus datos en el miembro protegido `c`.
template <class A> struct Mira : A { static const typename A::container_type& ver(const A& a) { return a.*(&Mira::c); } };
template <class T> struct adaptador : std::false_type { static constexpr const char* tipo = ""; };
template <class T, class C> struct adaptador<std::stack<T, C>> : std::true_type { static constexpr const char* tipo = "stack"; };
template <class T, class C> struct adaptador<std::queue<T, C>> : std::true_type { static constexpr const char* tipo = "deque"; };
template <class T, class C, class P> struct adaptador<std::priority_queue<T, C, P>> : std::true_type { static constexpr const char* tipo = "heap"; };
// Los elementos de vector<bool> no son bool, sino un objeto que lo imita.
template <class T> inline constexpr bool es_bit = std::is_same_v<T, bool> || std::is_same_v<T, limpio<decltype(*std::declval<std::vector<bool>&>().begin())>> ||
                                                  std::is_same_v<T, limpio<decltype(*std::declval<const std::vector<bool>&>().begin())>>;
template <class T> inline constexpr bool es_texto = std::is_same_v<T, std::string> || std::is_same_v<T, std::string_view> || es_bits<T>::value ||
                                                    (std::is_array_v<T> && std::is_same_v<std::remove_cv_t<std::remove_extent_t<T>>, char>);

// int a[n]: C++ no deja pasar un array de tamaño variable a una plantilla, así que se envuelve.
template <class T> struct Tira { const T* p; size_t n; const T* begin() const { return p; } const T* end() const { return p + n; } };
template <class T> struct Tiras {
  std::vector<Tira<T>> f;
  Tiras(const T* p, size_t n, size_t m) { for (size_t i = 0; i < n; ++i) f.push_back({p + i * m, m}); }
  auto begin() const { return f.begin(); }
  auto end() const { return f.end(); }
};

// ── Escribir valores en JSON ─────────────────────────────────────────────────
template <class T> bool dump(std::string& o, const T& x, int prof = 0);

// `cola`: a partir de qué tamaño se recorta la cola repetida (ver cola_repetida).
template <class It> bool dump_seq(std::string& o, It b, It e, size_t total, int prof, size_t cola = CAP2) {
  static std::vector<size_t> marcas;
  const size_t base = marcas.size(), cap = prof && total > (size_t)CAP2 ? CAP2 : CAP;
  if (!prof) largo = total > cola ? total : 0;
  o += '[';
  size_t n = 0;
  for (; b != e && n < cap && quedan > 0; ++b, ++n) {
    if (n) o += ',';
    marcas.push_back(o.size());
    if (!dump(o, *b, prof + 1)) { marcas.resize(base); return false; }
  }
  if (total > cola && n > 1) cola_repetida(o, marcas, base, n);
  marcas.resize(base);
  o += ']';
  return true;
}

struct W {                                              // recibe los campos de un struct
  std::string pref; int prof; std::string* json; bool primero = true;
  template <class T> void vz_field(const char* n, const T& x, const char* clase);
};
template <class T> void dump_struct(std::string& o, const T& x, int prof) { W w{"", prof, &o}; o += '{'; x.__viz_fields(w); o += '}'; }
template <class T> bool nodo_de(std::string& o, const T* p) {
  return nodo(o, p, sizeof(T), alignof(T), [](std::string& s, const void* q) { dump_struct(s, *static_cast<const T*>(q), 1); }, T::__viz_nombre());
}

template <class T> bool dump(std::string& o, const T& x, int prof) {
  using D = limpio<T>;
  if (prof > 7) { o += "\"…\""; return true; }
  if constexpr (std::is_arithmetic_v<D> || std::is_enum_v<D>) {
    --quedan;
    if (sin_iniciar((const void*)&x, sizeof(D), std::is_same_v<D, bool> ? 'b' : std::is_same_v<D, char> ? 'c' : std::is_floating_point_v<D> ? 'f' : 'i')) { o += VZ_NADA; return true; }
  }
  if constexpr (es_bit<D>) { o += bool(x) ? "true" : "false"; return true; }
  else if constexpr (std::is_same_v<D, char>) { if (x) esc(o, std::string_view((const char*)&x, 1)); else o += "\"\""; return true; }
#ifdef __SIZEOF_INT128__
  else if constexpr (std::is_same_v<D, __int128> || std::is_same_v<D, unsigned __int128>) { enorme(o, x < 0 ? -(unsigned __int128)x : (unsigned __int128)x, x < 0); return true; }
#endif
  else if constexpr (std::is_enum_v<D> || (std::is_integral_v<D> && std::is_signed_v<D>)) { entero(o, (long long)x); return true; }
  else if constexpr (std::is_integral_v<D>) { natural(o, x); return true; }
  else if constexpr (std::is_floating_point_v<D>) { decimal(o, (double)x); return true; }
  else if constexpr (std::is_same_v<D, std::string> || std::is_same_v<D, std::string_view>) { quedan -= 1 + (int)x.size() / 8; esc(o, std::string_view(x).substr(0, 400)); return true; }
  else if constexpr (std::is_array_v<D> && es_texto<D>) {
    size_t n = 0; while (n < std::min<size_t>(std::extent_v<D>, 400) && x[n]) ++n;
    if (n && sin_iniciar(x, 1, 'c')) { o += VZ_NADA; return true; }
    quedan -= 1 + (int)n / 8; esc(o, std::string_view((const char*)x, n)); return true;
  }
  else if constexpr (std::is_pointer_v<D>) {
    using P = std::remove_cv_t<std::remove_pointer_t<D>>;
    if constexpr (std::is_same_v<P, char>) {
      if (!x) { o += "null"; return true; }
      if (sin_iniciar(&x, sizeof x, 'p') || !legible(x, 1)) { o += VZ_NADA; return true; }
      size_t n = 0; while (n < 60 && x[n]) ++n;
      esc(o, std::string_view(x, n)); return true;
    }
    else if constexpr (es_struct<P>::value) return nodo_de<P>(o, x);
    else if constexpr (es_casilla<P>) return senala(o, x, typeid(P), prof);
    return false;
  }
  else if constexpr (listo<D>::value) { using P = std::remove_cv_t<typename D::element_type>; if constexpr (es_struct<P>::value) return nodo_de<P>(o, x.get()); return false; }
  else if constexpr (es_par<D>::value) { o += '['; bool ok = dump(o, x.first, prof + 1); o += ','; ok = ok && dump(o, x.second, prof + 1); o += ']'; return ok; }
  else if constexpr (es_tupla<D>::value) {
    o += '['; bool ok = true, primero = true;
    std::apply([&](const auto&... a) { ((primero ? void(primero = false) : void(o += ','), ok = ok && dump(o, a, prof + 1)), ...); }, x);
    o += ']'; return ok;
  }
  else if constexpr (es_complejo<D>::value) { o += '['; dump(o, x.real(), prof + 1); o += ','; dump(o, x.imag(), prof + 1); o += ']'; return true; }
  else if constexpr (es_bits<D>::value) { esc(o, x.to_string().substr(0, 400)); return true; }
  else if constexpr (adaptador<D>::value) {
    if constexpr (std::string_view(adaptador<D>::tipo) == "heap") {      // en el orden en que van a salir
      if (x.size() <= 120) {
        D copia = x; bool primero = true;
        for (o += '['; !copia.empty(); copia.pop()) { if (!primero) o += ','; primero = false; if (!dump(o, copia.top(), prof + 1)) return false; }
        o += ']'; return true;
      }
    }
    const auto& c = Mira<D>::ver(x);
    return dump_seq(o, std::begin(c), std::end(c), c.size(), prof);
  }
  else if constexpr (es_struct<D>::value) { dump_struct(o, x, prof); return true; }
  else if constexpr (es_iterador<D>::value) return senala(o, std::addressof(*x), typeid(limpio<typename std::iterator_traits<D>::value_type>), prof);
  else if constexpr (es_mapa<D>::value) {
    o += '{'; int n = 0; std::string k;
    for (auto& kv : x) {
      if (n >= CAP || quedan <= 0) break;
      if (n++) o += ',';
      k.clear(); if (!dump(k, kv.first, prof + 1)) return false;
      if (k[0] == '"') o += k; else esc(o, k);
      o += ':'; if (!dump(o, kv.second, prof + 1)) return false;
    }
    o += '}'; return true;
  }
  else if constexpr (std::is_array_v<D>) return dump_seq(o, &x[0], &x[0] + std::extent_v<D>, std::extent_v<D>, prof, prof ? 16 : 32);      // int a[N]: N se elige a ojo
  else if constexpr (es_rango<D>::value) return dump_seq(o, std::begin(x), std::end(x), (size_t)std::distance(std::begin(x), std::end(x)), prof);
  return false;
}

template <class T> bool donde(std::string& o, const void* c, const void* e, const std::type_info& t, Que que) {
  const T& x = *static_cast<const T*>(c);
  auto b = std::begin(x); const auto f = std::end(x);
  if (t != typeid(limpio<decltype(*b)>)) return false;
  if (que == FIN) { if (std::addressof(*f) != e) return false; o += "null"; return true; }
  for (int k = 0; b != f && k < CAP; ++b, ++k) if (std::addressof(*b) == e) {
    if (que == VALOR) return dump(o, *b, 1);
    if constexpr (es_mapa<T>::value) { std::string s; if (!dump(s, b->first, 1)) return false; if (s[0] == '"') o += s; else esc(o, s); }
    else o += std::to_string(k);
    return true;
  }
  return false;
}
template <class T> constexpr Donde donde_de() {
  if constexpr (es_rango<T>::value && !es_struct<T>::value) if constexpr (std::is_lvalue_reference_v<decltype(*std::begin(std::declval<const T&>()))>) return donde<T>;
  return nullptr;
}

// Pista de tipo para el visor (mismo vocabulario que instrumentor._kind).
template <class T> constexpr const char* tipo_de() {
  using D = limpio<T>;
  if constexpr (std::is_arithmetic_v<D> || std::is_enum_v<D>) return "";
  else if constexpr (es_texto<D>) return "str";
  else if constexpr (std::is_pointer_v<D>) { using P = std::remove_cv_t<std::remove_pointer_t<D>>; return std::is_same_v<P, char> ? "str" : es_casilla<P> ? "iter" : "ptr"; }
  else if constexpr (es_iterador<D>::value && !es_struct<D>::value) return "iter";
  else if constexpr (listo<D>::value) return "ptr";
  else if constexpr (adaptador<D>::value) return adaptador<D>::tipo;
  else if constexpr (es_deque<D>::value) return "deque";
  else if constexpr (es_conjunto<D>::value) return "set";
  else if constexpr (es_mapa<D>::value) {
    if constexpr (es_rango<typename D::mapped_type>::value && !es_texto<typename D::mapped_type>) {
      using F = limpio<decltype(*std::begin(std::declval<const typename D::mapped_type&>()))>;
      if constexpr (es_par<F>::value || es_tupla<F>::value) return "weighted_adj";
    }
    return "map";
  }
  else if constexpr (es_rango<D>::value || std::is_array_v<D>) {
    using E = limpio<decltype(*std::begin(std::declval<const D&>()))>;
    if constexpr (es_par<E>::value || es_tupla<E>::value || es_complejo<E>::value) return "tuple_list";
    else if constexpr (es_struct<E>::value) return "structs";
    else if constexpr (es_rango<E>::value && !es_texto<E> && !std::is_array_v<E>) {
      using F = limpio<decltype(*std::begin(std::declval<const E&>()))>;
      return es_par<F>::value || es_tupla<F>::value ? "weighted_adj" : "list";
    }
    else return "list";
  }
  else return "";
}

// ── Lo que se inserta en el programa ──────────────────────────────────────────
template <class T> void apunta(const std::string& nombre, const T& x, int prof, const char* clase) {
  using D = limpio<T>;
  if constexpr (es_struct<D>::value) { if (prof < 2) { W w{nombre + ".", prof + 1, nullptr}; x.__viz_fields(w); } }
  else registra(nombre, (const void*)std::addressof(x), [](std::string& o, const void* p) { return dump(o, *static_cast<const T*>(p)); }, tipo_de<T>(), clase, donde_de<T>());
}
template <class T> void W::vz_field(const char* n, const T& x, const char* clase) {
  if (!json) return apunta(pref + n, x, prof, clase);
  const size_t m = json->size(); const bool era = primero;
  if (!primero) *json += ',';
  primero = false; esc(*json, n); *json += ':';
  if (!dump(*json, x, prof + 1)) { json->resize(m); primero = era; }
}
struct vz_var {
  size_t marca;
  template <class T> vz_var(const char* n, const T& x) : marca(cuantas()) { apunta(n, x, 0, ""); }
  ~vz_var() { quita_desde(marca); }
  vz_var(const vz_var&) = delete;
};
struct vz_global { template <class T> vz_global(const char* n, const T& x) { apunta(n, x, 0, ""); } };
struct vz_frame {
  size_t args; const char* fin;
  explicit vz_frame(const char* n);
  void vz_entra(int linea);                             // con los parámetros ya apuntados
  ~vz_frame();
};
inline void vz_step(int linea) { paso(linea); }
inline void vz_fin(int linea) { paso(linea, nullptr, true); }
inline void vz_linea(int linea) { va_por(linea); }      // un bucle vuelve a mirar su condición
inline void vz_vuelta(int linea) { va_por(linea); vuelta(linea); }
inline void vz_acaba(int linea) { va_por(linea); acaba(linea); }
inline void vz_if(int linea) { paso(linea); pregunta(linea); }
inline void vz_si() { entra(); }                        // y si no se llama, es que no ha entrado

template <class T> std::string corto(const T& x) {      // "3", "'a'", "[5]"…: nunca una estructura entera
  using D = limpio<T>;
  if constexpr (std::is_pointer_v<D>) {
    if (!x) return "nullptr";
    if constexpr (es_struct<std::remove_cv_t<std::remove_pointer_t<D>>>::value) return std::remove_pointer_t<D>::__viz_nombre();
    return "puntero";
  }
  else if constexpr (listo<D>::value) return x ? "puntero" : "nullptr";
  else if constexpr (es_iterador<D>::value && !es_struct<D>::value) { std::string s; return dump(s, x, 1) ? s.substr(1, s.size() - 2) : "iterador"; }
  else {
    std::string s; quedan = 12;
    if (!dump(s, x)) return "…";
    if (s.size() <= 18) return s;
    if constexpr (es_rango<D>::value && !es_texto<D>) return s.size() <= 40 && quedan > 0 ? s : std::to_string(std::distance(std::begin(x), std::end(x))) + " elementos";
    size_t k = 16; while (k && ((unsigned char)s[k] & 0xC0) == 0x80) --k;
    return s.substr(0, k) + "…";
  }
}
template <class R> R vz_ret(R r, int linea) {           // el valor, con las variables de la función aún a la vista
  if (dentro_de_funcion()) {
    std::string nodo;                                   // un puntero a un nodo se escribe como los demás: {"@": 3}
    if constexpr (std::is_pointer_v<R>) if constexpr (es_struct<std::remove_cv_t<std::remove_pointer_t<R>>>::value) if (r) dump(nodo, r);
    sale(linea, corto(r), std::is_same_v<R, bool> ? int(!!*(const unsigned char*)&r) : -1, nodo);
  }
  return r;
}

}  // namespace __viz

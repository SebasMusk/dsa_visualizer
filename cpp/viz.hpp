// viz.hpp — lo que el trazador mete en el programa para mirar sus variables.
//
// cpp/instrumentar.py inserta en el código:
//   vz_var   una variable que existe a partir de ahí   (deja de verse al salir de su bloque)
//   vz_frame una llamada a una función
//   vz_step  antes de cada instrucción: apunta lo que haya cambiado
//   vz_fin   detrás de la última de un bloque, y al empezar cada vuelta de un for: igual, pero aún no se sabe qué línea sigue
//   vz_otra  al acabar una vuelta: lo que cambie ahora, y lo que falle, es cosa de la línea del bucle, que vuelve a mirar su condición
//   vz_linea al empezar otra, si su condición se cumple
//   vz_vuelta  al empezar cada vuelta de un for (x : v), para saber por qué elemento va, y vz_acaba al salir
//   vz_if    antes de un if, y vz_si al entrar en él
//   vz_ret   alrededor de lo que devuelve un return, y vz_sale antes de salir sin devolver nada
// y en cada struct del usuario un método __viz_fields() que enseña sus campos, también los privados.
//
// Aquí solo están las plantillas, que dependen de los tipos de cada programa. Todo lo que no
// depende de ellos está en viz.cpp, que se compila una vez: así cada edición tarda la mitad.
#pragma once
#include "viejo.hpp"
#if __has_include(<malloc.h>)             // antes de cambiarle el nombre a malloc: así, si el programa la incluye, ya está leída
#include <malloc.h>
#endif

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
inline int __viz_fclose(FILE* f) { return f == stdin ? 0 : fflush(f); }
}  // namespace std
using std::__viz_freopen, std::__viz_fopen, std::__viz_fclose;
#define ifstream __viz_ifstream
#define ofstream __viz_ofstream
#define freopen __viz_freopen
#define fopen __viz_fopen
#define fclose __viz_fclose

// ── Memoria a la manera de C ──────────────────────────────────────────────────
// Un puntero no sabe a cuántos apunta: se apunta aquí, al pedirla. (new T[n] lo cuenta el operator new[] que pone instrumentar.py.)
void* __viz_malloc(size_t n) noexcept;
void* __viz_calloc(size_t n, size_t tam) noexcept;
void* __viz_realloc(void* p, size_t n) noexcept;
void __viz_free(void* p) noexcept;
namespace std { using ::__viz_malloc, ::__viz_calloc, ::__viz_realloc, ::__viz_free; }
#ifndef VIZ_CPP
#define malloc __viz_malloc
#define calloc __viz_calloc
#define realloc __viz_realloc
#define free __viz_free
#endif

namespace __viz {

constexpr int CAP = 300, CAP2 = 64;      // elementos que se guardan de una lista / de una fila larga
constexpr int CELDAS = 4096;             // valores que se guardan de una variable en un paso
#define VZ_NADA "\"¿?\""                 // sin inicializar

// ── Lo que hace viz.cpp ───────────────────────────────────────────────────────
using Escribe = bool (*)(std::string&, const void*);
extern int quedan;                       // valores que aún caben en la variable que se está escribiendo
extern size_t largo, ancho;              // tamaño real de la última lista escrita y, si se ha recortado alguna, el de sus filas
extern const std::vector<size_t>* lejos;      // casillas de la variable que se va a escribir que se piden aparte, aunque no estén entre las primeras
extern char letras;                      // cómo se usa el char[] que se va a escribir (ver letras_de)
bool letras_de(const char* quienes);
void texto(std::string& o, const char* s, size_t n);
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
// ACABA es FIN, y también el final de una de sus filas: g[u].end().
enum Que { POS, FIN, VALOR, ACABA };
using Donde = bool (*)(std::string& o, const void* c, const void* e, const std::type_info& t, Que que);
// Un iterador → {"@": ["v", 2]}; dentro de otra cosa, "→ 7": lo que hay ahí. De un puntero (`tam` y `lee`), también si no es de ninguna lista.
bool senala(std::string& o, const void* e, const std::type_info& t, bool dentro, size_t tam = 0, Escribe lee = nullptr);
void en_fila(std::string& s);            // {"f":1,"c":2} → [1,2]: un struct que es la clave de un mapa, como una pareja
size_t tira(const void* p, size_t tam, bool cuenta);                  // cuántos hay desde p, si es el principio de un new T[n] o un malloc. 0 si no
struct Puntero {                         // lo que hay que saber de un puntero para mirar al otro lado
  size_t tam; bool cuenta, casilla;      // `cuenta`: T tiene destructor, y new T[n] guarda delante cuántos son
  const char* tipo;                      // el que tiene la lista, si es el principio de una
  const void* (*lee)(const void*);
  void (*campos)(const std::string&, const void*);      // Grafo* g = new Grafo(5): se enseñan los de *g, como si fuera g. Los de una lista o un árbol se dibujan como nodos
  bool nodo;                             // y entonces Nodo* raiz = reserva es el primero de los nodos, y no otro nombre para la lista de todos
};
void registra(const std::string& nombre, const void* p, Escribe fn, const char* tipo, const char* clase, Donde donde, const Puntero* punt = nullptr, std::pair<const void*, size_t> array = {});
size_t cuantas();
void quita_desde(size_t marca);
void paso(int linea, const char* llamada = nullptr, bool detras = false);
void va_por(int linea);
void vuelta(int linea);
void acaba(int linea);
void pregunta(int linea);
void entra();
void sigue(int linea);
void deja(int linea);
void rompe();
void fuera(int linea);
void empieza(int linea, int bucle, int ini, int fin);       // otra vuelta de un bucle, que va de la línea `ini` a la `fin`
void termina(int bucle);
void sale_del_salto();                   // si se está saltando las vueltas de un bucle de esta función, hasta aquí
// Cuando nadie mira, porque ya no caben más pasos o son vueltas de un bucle que no se enseñan, una sonda solo apunta por qué línea va. Así un
// bucle de diez millones de vueltas también acaba a tiempo.
extern volatile bool deprisa;
extern int va, desde, hasta;             // la última línea por la que se ha pasado, y entre cuáles vale lo de no mirar
extern long* aqui;                       // dónde se cuenta esa sonda (ver Traza::cuenta)
#define VZ_YA __attribute__((always_inline)) inline
bool dentro_de_funcion();                // hay una llamada abierta (no solo main) y la traza sigue viva
std::string sin_nombres(const std::string& json);           // {"x":3,"y":1} → {3,1}
void sale(int linea, const std::string& valor, int ret, const std::string& nodo);
void* vz_new(size_t n, bool varios = false);
void* nueva(size_t n);
void vieja(void* p) noexcept;
void vz_delete(void* p) noexcept;

// ── Qué es cada tipo ─────────────────────────────────────────────────────────
template <class T> using limpio = std::remove_cv_t<std::remove_reference_t<T>>;
struct W;
template <class T, class = void> struct es_struct : std::false_type {};
template <class T> struct es_struct<T, std::void_t<decltype(std::declval<const T&>().__viz_fields(std::declval<W&>()))>> : std::true_type {};
template <class T, class = void> struct es_rango : std::false_type {};
template <class T> struct es_rango<T, std::void_t<decltype(std::begin(std::declval<const T&>())), decltype(std::end(std::declval<const T&>()))>> : std::true_type {};
template <class T, class = void> struct es_mapa : std::false_type {};
template <class T> struct es_mapa<T, std::void_t<typename T::mapped_type>> : std::bool_constant<!std::is_empty_v<typename T::mapped_type>> {};      // el ordered_set de pb_ds es un «mapa a nada»
template <class T> struct es_multi : std::false_type {};                // multimap: varios valores con la misma clave
template <class K, class V, class C, class A> struct es_multi<std::multimap<K, V, C, A>> : std::true_type {};
template <class K, class V, class H, class E, class A> struct es_multi<std::unordered_multimap<K, V, H, E, A>> : std::true_type {};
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
template <class T> struct es_quiza : std::false_type {};                 // optional
template <class T> struct es_quiza<std::optional<T>> : std::true_type {};
template <class T> struct es_variante : std::false_type {};
template <class... A> struct es_variante<std::variant<A...>> : std::true_type {};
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
template <class T, class = void> struct completo : std::false_type {};      // de un struct que solo se ha anunciado no se sabe nada
template <class T> struct completo<T, std::void_t<decltype(sizeof(T))>> : std::true_type {};
template <class P> inline constexpr bool es_objeto = std::conjunction_v<std::is_object<P>, std::negation<std::is_same<P, char>>, completo<P>>;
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
template <class T> inline constexpr bool es_texto = std::is_same_v<T, std::string> || std::is_same_v<T, std::string_view> ||
                                                    (std::is_array_v<T> && std::is_same_v<std::remove_cv_t<std::remove_extent_t<T>>, char>);

// Un bitset se cuenta como un vector<bool>, con el bit 0 el primero: así se usa, con índices. Al imprimirlo sale del revés.
template <size_t N> struct Bit {
  const std::bitset<N>* b; size_t i;
  bool operator*() const { return (*b)[i]; }
  Bit& operator++() { ++i; return *this; }
  bool operator!=(const Bit& o) const { return i != o.i; }
};
template <size_t N> Bit<N> bit(const std::bitset<N>& b, size_t i) { return {&b, i}; }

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

template <class It, class = void> struct salta_a : std::false_type {};      // ¿se puede ir a la casilla k sin pasar por las de antes?
template <class It> struct salta_a<It, std::void_t<typename std::iterator_traits<It>::iterator_category>> : std::is_base_of<std::random_access_iterator_tag, typename std::iterator_traits<It>::iterator_category> {};
// `cola`: a partir de qué tamaño se recorta la cola repetida (ver cola_repetida).
template <class It> bool dump_seq(std::string& o, It b, It e, size_t total, int prof, size_t cola = CAP2) {
  static std::vector<size_t> marcas;
  const size_t base = marcas.size(), cap = prof && total > (size_t)CAP2 ? CAP2 : CAP, ini = o.size();
  if (!prof) largo = total > cola ? total : 0, ancho = 0;
  o += '[';
  size_t n = 0;
  for (; b != e && n < cap && quedan > 0; ++b, ++n) {
    if (n) o += ',';
    marcas.push_back(o.size());
    if (!dump(o, *b, prof + 1)) { marcas.resize(base); return false; }
  }
  if (prof == 1 && total > cola) ancho = total;
  if (!prof && ancho && !largo) largo = total;             // bool visto[20][20]: con las filas recortadas, también por abajo
  if ((total > cola || !prof && largo) && n > 1) cola_repetida(o, marcas, base, n);
  marcas.resize(base);
  o += ']';
  if constexpr (salta_a<It>::value) if (!prof && lejos) {      // {"~": las primeras, "+": las que se han pedido}
    const auto* van = lejos; lejos = nullptr;
    o.insert(ini, "{\"~\":"); o += ",\"+\":[";
    for (size_t i = 0; i < van->size(); ++i) { if (i) o += ','; quedan = 40; if (const size_t k = (*van)[i]; k >= total || k < n || !dump(o, *(b + (k - n)), 1)) o += "null"; }
    o += "]}";
  }
  return true;
}

// Lo que va suelto dentro de otra cosa: en un campo, en una pareja, en un mapa. Ahí un bitset es un dato más: «0101», como se imprime.
template <class T> bool suelto(std::string& o, const T& x, int prof) {
  if constexpr (es_bits<T>::value) { esc(o, x.to_string().substr(0, 400)); return true; }
  else return dump(o, x, prof);
}

struct W {                                              // recibe los campos de un struct
  std::string pref; int prof; std::string* json; bool primero = true;
  template <class T> void vz_field(const char* n, const T& x, const char* clase);
  template <class B> void vz_base(const B& x);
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
    if (prof == 1) ancho = std::extent_v<D>;
    texto(o, (const char*)x, std::extent_v<D>); return true;
  }
  else if constexpr (std::is_pointer_v<D>) {
    using P = std::remove_cv_t<std::remove_pointer_t<D>>;
    if constexpr (std::is_same_v<P, char>) {
      if (!x) { o += "null"; return true; }
      if (sin_iniciar(&x, sizeof x, 'p') || !legible(x, 1) || sin_iniciar(x, 1, 'c')) { o += VZ_NADA; return true; }
      size_t n = 0; while (n < 60 && x[n]) ++n;
      esc(o, std::string_view(x, n)); return true;
    }
    if constexpr (es_objeto<P>) if (!es_struct<P>::value || !prof)      // new T[n]
      if (const size_t n = tira(x, sizeof(P), !std::is_trivially_destructible_v<P>)) return dump_seq(o, x, x + n, n, prof, prof ? 16 : 32);
    if constexpr (es_struct<P>::value) return nodo_de<P>(o, x);
    else if constexpr (es_casilla<P>) return senala(o, x, typeid(P), prof, sizeof(P), [](std::string& s, const void* q) { return dump(s, *static_cast<const P*>(q), 1); });
    return false;
  }
  else if constexpr (listo<D>::value) { const typename D::element_type* p = x.get(); return dump(o, p, prof); }
  else if constexpr (es_quiza<D>::value) { if (x) return dump(o, *x, prof); o += "null"; return true; }
  else if constexpr (es_variante<D>::value) { if (x.valueless_by_exception()) return false; return std::visit([&](const auto& a) { return dump(o, a, prof); }, x); }
  else if constexpr (es_par<D>::value) { o += '['; bool ok = suelto(o, x.first, prof + 1); o += ','; ok = ok && suelto(o, x.second, prof + 1); o += ']'; return ok; }
  else if constexpr (es_tupla<D>::value) {
    o += '['; bool ok = true, primero = true;
    std::apply([&](const auto&... a) { ((primero ? void(primero = false) : void(o += ','), ok = ok && suelto(o, a, prof + 1)), ...); }, x);
    o += ']'; return ok;
  }
  else if constexpr (es_complejo<D>::value) { o += '['; dump(o, x.real(), prof + 1); o += ','; dump(o, x.imag(), prof + 1); o += ']'; return true; }
  else if constexpr (es_bits<D>::value) return dump_seq(o, bit(x, 0), bit(x, x.size()), x.size(), prof, prof ? 16 : 32);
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
    constexpr bool multi = es_multi<D>::value;           // {"3": [1, 2]}: los de la misma clave van seguidos
    o += '{'; int n = 0; std::string k, antes;
    for (auto& kv : x) {
      if (n >= CAP || quedan <= 0) break;
      k.clear(); if (!suelto(k, kv.first, prof + 1)) return false;
      if constexpr (es_struct<limpio<decltype(kv.first)>>::value) en_fila(k);
      if (multi && n && k == antes) o += ',';
      else { if (multi && n) o += ']'; if (n) o += ','; if (k[0] == '"') o += k; else esc(o, k); o += multi ? ":[" : ":"; }
      ++n; if (multi) antes = k;
      if (!suelto(o, kv.second, prof + 1)) return false;
    }
    if (multi && n) o += ']';
    o += '}'; return true;
  }
  else if constexpr (std::is_array_v<D>) return dump_seq(o, &x[0], &x[0] + std::extent_v<D>, std::extent_v<D>, prof, prof ? 16 : 32);      // int a[N]: N se elige a ojo
  else if constexpr (es_rango<D>::value) return dump_seq(o, std::begin(x), std::end(x), (size_t)std::distance(std::begin(x), std::end(x)), prof);
  return false;
}

template <class T> bool donde(std::string& o, const void* c, const void* e, const std::type_info& t, Que que) {
  const T& x = *static_cast<const T*>(c);
  auto b = std::begin(x); const auto f = std::end(x);
  using F = limpio<decltype(*b)>;
  if (t != typeid(F)) {
    if constexpr (es_rango<F>::value && !es_struct<F>::value) if constexpr (std::is_lvalue_reference_v<decltype(*std::begin(std::declval<const F&>()))>)      // it = g[u].begin()
      if (que == VALOR || que == ACABA) for (int k = 0; b != f && k < CAP; ++b, ++k) if (donde<F>(o, std::addressof(*b), e, t, que)) return true;
    return false;
  }
  if (que == FIN || que == ACABA) { if (std::addressof(*f) != e) return false; o += "null"; return true; }
  for (int k = 0; b != f && k < CAP; ++b, ++k) if (std::addressof(*b) == e) {
    if (que == VALOR) return dump(o, *b, 1);
    if constexpr (es_mapa<T>::value) { std::string s; if (!dump(s, b->first, 1)) return false; if (s[0] == '"') o += s; else esc(o, s); }
    else o += std::to_string(k);
    return true;
  }
  return false;
}
template <class P> bool donde_tira(std::string& o, const void* c, const void* e, const std::type_info& t, Que que) {      // lo mismo, en un new T[n]
  const P *x = *static_cast<P* const*>(c), *y = static_cast<const P*>(e);
  if (t != typeid(P) || y < x) return false;
  const size_t n = tira(x, sizeof(P), !std::is_trivially_destructible_v<P>), k = y - x;
  const bool fin = que == FIN || que == ACABA;
  if (!n || (fin ? k != n : k >= n)) return false;
  if (que == VALOR) return dump(o, x[k], 1);
  o += fin ? "null" : std::to_string(k); return true;
}
template <class T> constexpr Donde donde_de() {
  if constexpr (std::is_pointer_v<T>) { using P = std::remove_cv_t<std::remove_pointer_t<T>>; if constexpr (es_objeto<P>) if constexpr (es_casilla<P>) return donde_tira<P>; }
  else if constexpr (es_rango<T>::value && !es_struct<T>::value) if constexpr (std::is_lvalue_reference_v<decltype(*std::begin(std::declval<const T&>()))>) return donde<T>;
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
  else if constexpr (es_quiza<D>::value) return tipo_de<typename D::value_type>();
  else if constexpr (adaptador<D>::value) return adaptador<D>::tipo;
  else if constexpr (es_deque<D>::value) return "deque";
  else if constexpr (es_bits<D>::value) return "list";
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
template <class P> void campos_de(const std::string& nombre, const void* q) { W w{nombre + ".", 1, nullptr}; static_cast<const P*>(q)->__viz_fields(w); }
template <class P> constexpr auto campos_si() -> void (*)(const std::string&, const void*) {
  if constexpr (es_struct<P>::value) if constexpr (!P::__viz_nodo()) return campos_de<P>;
  return nullptr;
}
template <class D> const void* al_otro_lado(const void* p) {
  const D& x = *static_cast<const D*>(p);
  if constexpr (std::is_pointer_v<D>) return x; else return x.get();
}
template <class P> constexpr bool es_nodo() { if constexpr (es_struct<P>::value) return P::__viz_nodo(); else return false; }
template <class D, class P> inline constexpr Puntero un_puntero{sizeof(P), !std::is_trivially_destructible_v<P>, es_casilla<P>, tipo_de<Tira<P>>(), al_otro_lado<D>, campos_si<P>(), es_nodo<P>()};
template <class D> constexpr const Puntero* puntero_de() {
  if constexpr (std::is_pointer_v<D> || listo<D>::value) {
    using P = std::remove_cv_t<typename std::pointer_traits<D>::element_type>;
    if constexpr (es_objeto<P>) return &un_puntero<D, P>;
  }
  return nullptr;
}
// Un array: dónde está y cuánto ocupa, para cuando se le pase a una función, que recibe un puntero.
template <class T> std::pair<const void*, size_t> array_en(const T& x) { if constexpr (std::is_array_v<T>) return {&x, sizeof x}; else return {}; }
template <class T> std::pair<const void*, size_t> array_en(const Tira<T>& x) { return {x.p, x.n * sizeof(T)}; }
template <class T> void apunta(const std::string& nombre, const T& x, int prof, const char* clase) {
  using D = limpio<T>;
  if constexpr (es_struct<D>::value) { if (prof < 2) { W w{nombre + ".", prof + 1, nullptr}; x.__viz_fields(w); } }
  else registra(nombre, (const void*)std::addressof(x), [](std::string& o, const void* p) { return dump(o, *static_cast<const T*>(p)); }, tipo_de<T>(), clase, donde_de<D>(), puntero_de<D>(), array_en(x));
}
template <class T> void W::vz_field(const char* n, const T& x, const char* clase) {
  if (!json) return apunta(pref + n, x, prof, clase);
  const size_t m = json->size(); const bool era = primero;
  if (!primero) *json += ',';
  primero = false; esc(*json, n); *json += ':';
  if (!suelto(*json, x, prof + 1)) { json->resize(m); primero = era; }
}
// struct Rectas : multiset<Recta>. Lo que hereda de la librería es una estructura, y se llama como el objeto.
template <class B> void W::vz_base(const B& x) {
  if constexpr (es_struct<B>::value) x.__viz_fields(*this);
  else if constexpr (es_rango<B>::value || adaptador<B>::value) {
    if (json) vz_field("dentro", x, "");
    else apunta(pref.substr(0, pref.size() - 1), x, prof, "");
  }
}
struct vz_var {
  size_t marca = size_t(-1);
  template <class T> VZ_YA vz_var(const char* n, const T& x) { if (!deprisa) { marca = cuantas(); apunta(n, x, 0, ""); } }
  VZ_YA ~vz_var() { if (marca != size_t(-1)) quita_desde(marca); }
  vz_var(const vz_var&) = delete;
};
struct vz_global { template <class T> vz_global(const char* n, const T& x) { apunta(n, x, 0, ""); } };
struct vz_frame {
  size_t args = 0; const char* fin; const bool ligera; const int vuelve;      // `ligera`: ha empezado cuando nadie mira. `vuelve`: por qué línea iba quien la ha llamado
  explicit vz_frame(const char* n);
  void vz_entra(int linea);                             // con los parámetros ya apuntados
  void vz_sale();                                       // sin devolver nada, y con las variables aún a la vista
  void es_de(const void* yo, void (*campos)(const std::string&, const void*), Escribe nodo, const std::type_info& tipo);
  void usa(const void* p, size_t n);
  template <class... T> void vz_usa(const T&... x) { (usa(std::addressof(x), sizeof x), ...); }      // una lambda: lo que ha capturado por referencia
  template <class T> void vz_este(const T* yo) {        // un método: de qué objeto
    if constexpr (es_struct<T>::value) es_de(yo, campos_si<T>(), [](std::string& o, const void* p) { return dump(o, *static_cast<const T* const*>(p)); }, typeid(T));
  }
  ~vz_frame();
};
size_t vz_bit(size_t n, size_t i);                       // el índice de un bitset, si no se sale
void se_sale(const void* p, size_t tam, long long i);
template <class T, class I> VZ_YA I vz_dentro(const T* p, I i) { se_sale(p, sizeof(T), (long long)i); return i; }      // p[i], con un puntero: ¿cae en lo que se pidió con new, o en el array que se pasó?
void vz_nodo(const void* valor, size_t alinea);          // ¿es de verdad un nodo de un set o de un map, o el que hay detrás del último?
void vz_previo(const void* valor, size_t alinea);        // ¿y hay otro antes?
[[noreturn]] void vz_al_final();
// *it: si it está al final, da cualquier cosa y no falla. Q: 1, de un set o un map; 2, de uno unordered; 3, de un set del revés.
template <class I> I&& vz_hay_antes(I&& i) { vz_previo(std::addressof(*i), alignof(std::remove_reference_t<decltype(*i)>)); return std::forward<I>(i); }      // --it
template <int Q, class I> const I& vz_vivo(const I& i) {
  if constexpr (Q == 3) vz_hay_antes(i.base());
  else if constexpr (Q == 2) { if ((uintptr_t)std::addressof(*i) < 4096) vz_al_final(); }
  else vz_nodo(std::addressof(*i), alignof(std::remove_reference_t<decltype(*i)>));
  return i;
}
template <class I, class F> const I& vz_antes(const I& i, const F& fin) { if (i == fin) vz_al_final(); return i; }      // de un vector: se sabe cuál es
VZ_YA bool vz_sin_mirar(int l) { if (!deprisa || l < desde || l > hasta) return false; va = l; ++*aqui; return true; }
VZ_YA void vz_step(int linea) { if (!vz_sin_mirar(linea)) paso(linea); }
VZ_YA void vz_fin(int linea) { if (!vz_sin_mirar(linea)) paso(linea, nullptr, true); }
// Los bucles, al empezar cada vuelta y al acabar: `b` es qué bucle, y va de la línea `i` a la `f`.
VZ_YA void vz_otra(int linea) { if (!deprisa) va_por(linea); va = linea; }
VZ_YA void vz_linea(int linea, int b, int i, int f) { if (!deprisa) va_por(linea); empieza(linea, b, i, f); }
inline void vz_fuera(int linea, int b) { fuera(linea); termina(b); }
VZ_YA void vz_vuelta(int linea, int b, int i, int f) { if (!deprisa) { va_por(linea); vuelta(linea); } empieza(linea, b, i, f); }
inline void vz_acaba(int linea, int b) { fuera(linea); acaba(linea); termina(b); }
VZ_YA void vz_if(int linea) { if (!vz_sin_mirar(linea)) { paso(linea); pregunta(linea); } }
VZ_YA void vz_si() { if (!deprisa) entra(); }           // y si no se llama, es que no ha entrado
VZ_YA void vz_sigue(int linea, int b, int i, int f) { if (!deprisa) sigue(linea); empieza(linea, b, i, f); }       // la condición de un while se cumple: empieza otra vuelta
inline void vz_deja(int linea, int b) { deja(linea); termina(b); }         // y ya no, salvo que se haya salido con un break
inline void vz_break(int linea) { paso(linea); rompe(); }
// scanf(…); y cin >> x; a secas, sin mirar si se ha podido leer
int vz_lee(int linea, int pide, int da);
void vz_no_lee(int linea, const std::istream& f);
inline void vz_leido(int linea, const std::istream& f) { if (__builtin_expect(f.fail(), 0)) vz_no_lee(linea, f); }
inline void vz_leido(int linea, const std::__viz_ifstream& f) { if (__builtin_expect(f.fail(), 0)) vz_no_lee(linea, f); }
template <class T> void vz_leido(int, const T&) {}      // un stringstream, o x >> 1
inline void vz_vuelve(int linea) { sale_del_salto(); paso(linea); }        // un return

template <class T> std::string corto(const T& x) {      // "3", "'a'", "[5]"…: nunca una estructura entera
  using D = limpio<T>;
  if constexpr (std::is_pointer_v<D>) {
    if (!x) return "nullptr";
    if constexpr (es_struct<std::remove_cv_t<std::remove_pointer_t<D>>>::value) return std::remove_pointer_t<D>::__viz_nombre();
    std::string s; quedan = 12;
    if (!dump(s, x, 1) || s.size() > 40) return "puntero";
    return s[0] == '"' ? s.substr(1, s.size() - 2) : s;
  }
  else if constexpr (listo<D>::value) return x ? "puntero" : "nullptr";
  else if constexpr (es_iterador<D>::value && !es_struct<D>::value) { std::string s; return dump(s, x, 1) ? s.substr(1, s.size() - 2) : "iterador"; }
  else {
    std::string s; quedan = 12;
    if (!dump(s, x)) return "…";
    if constexpr (es_struct<D>::value) return sin_nombres(s);
    if constexpr (std::is_integral_v<D> && sizeof(D) >= 8) if (s[0] == '"') return s.substr(1, s.size() - 2);      // los que no caben en un número de JavaScript
    if (s.size() <= 18) return s;
    if constexpr (es_rango<D>::value && !es_texto<D>) return s.size() <= 40 && quedan > 0 ? s : std::to_string(std::distance(std::begin(x), std::end(x))) + " elementos";
    size_t k = 16; while (k && ((unsigned char)s[k] & 0xC0) == 0x80) --k;
    return s.substr(0, k) + "…";
  }
}
template <class R> R vz_ret(R r, int linea) {           // el valor, con las variables de la función aún a la vista
  if (dentro_de_funcion()) {
    std::string nodo;                                   // un puntero a un nodo se escribe como los demás: {"@": 3}
    if constexpr (std::is_pointer_v<R>) if constexpr (es_struct<std::remove_cv_t<std::remove_pointer_t<R>>>::value) if constexpr (std::remove_pointer_t<R>::__viz_nodo()) if (r) dump(nodo, r);
    sale(linea, corto(r), std::is_same_v<R, bool> ? int(!!*(const unsigned char*)&r) : -1, nodo);
  }
  return r;
}

}  // namespace __viz

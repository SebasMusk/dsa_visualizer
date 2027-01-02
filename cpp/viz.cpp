// viz.cpp — la parte del trazador que no depende de los tipos del programa. Se compila una vez.
#define VIZ_CPP
#include "viz.hpp"
#include "sistema.hpp"

// El producto de __int128 que avisa si se pasa. La pide el compilador, y en Linux con ARM no la trae nadie.
extern "C" __attribute__((weak)) __int128 __muloti4(__int128 a, __int128 b, int* pasa) {
  const __int128 r = (__int128)((unsigned __int128)a * (unsigned __int128)b);
  *pasa = a == -1 ? r == b && b != 0 : a != 0 && r / a != b;
  return r;
}

namespace __viz {

constexpr int NODOS = 200;               // nodos con punteros que se siguen
int quedan = CELDAS;
size_t largo = 0, ancho = 0;
const std::vector<size_t>* lejos = nullptr;
char letras = 0;

// ── Valores sueltos en JSON ───────────────────────────────────────────────────
void esc(std::string& o, std::string_view s) {
  o += '"';
  for (size_t i = 0; i < s.size(); ++i) {
    unsigned char c = s[i];
    if (c == '"' || c == '\\') { o += '\\'; o += char(c); }
    else if (c < 0x20 || c == 0x7f) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); o += b; }
    else if (c < 0x80) o += char(c);
    else {                               // UTF-8 bien formado, o nada
      const size_t n = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : c >= 0xC2 ? 1 : 0;
      bool ok = n && c < 0xF5 && i + n < s.size();
      for (size_t k = 1; ok && k <= n; ++k) ok = ((unsigned char)s[i + k] & 0xC0) == 0x80;
      if (ok) { o.append(s.substr(i, n + 1)); i += n; } else o += "¿";
    }
  }
  o += '"';
}
static void cifras(std::string& o, const char* b, size_t n) {      // JavaScript no guarda bien enteros de más de 15 cifras
  if (n > 15) { o += '"'; o.append(b, n); o += '"'; } else o.append(b, n);
}
void entero(std::string& o, long long v) { char b[24]; cifras(o, b, std::to_chars(b, b + sizeof b, v).ptr - b); }
void natural(std::string& o, unsigned long long v) { char b[24]; cifras(o, b, std::to_chars(b, b + sizeof b, v).ptr - b); }
void enorme(std::string& o, unsigned __int128 v, bool negativo) {
  std::string s;
  do s += char('0' + int(v % 10)); while (v /= 10);
  if (negativo) s += '-';
  std::reverse(s.begin(), s.end()); cifras(o, s.data(), s.size());
}
void decimal(std::string& o, double x) {
  if (x != x) o += "\"NaN\"";
  else if (std::isinf(x)) o += x > 0 ? "\"∞\"" : "\"-∞\"";
  else { char b[40]; snprintf(b, sizeof b, "%.6g", x); o += b; }
}

// La memoria sin inicializar llega rellena con un patrón: el compilador lo pone en las
// variables locales y malloc en la memoria nueva (ver Motor en cpp/motor.py).
bool sin_iniciar(const void* p, size_t n, char clase) {
  const unsigned char* b = (const unsigned char*)p;
  if (clase == 'b') return b[0] > 1;
  if (clase == 'c' ? n != 1 : n < 4) return false;
  auto todos = [&](unsigned char v) { for (size_t i = 0; i < std::min<size_t>(n, 8); ++i) if (b[i] != v) return false; return true; };
  return todos(0xAA) || todos(0xFE) || (clase == 'f' && todos(0xFF));
}
bool legible(const void* p, size_t n) {  // ¿se puede leer?
  const volatile char* q = (const char*)p;
  return a_salvo([&] { (void)q[0], (void)q[n - 1]; });
}
// Los arrays de los concursos se declaran enormes: su cola, toda igual, se guarda una sola vez.
void cola_repetida(std::string& o, const std::vector<size_t>& marcas, size_t base, size_t n) {
  auto trozo = [&](size_t i) { const size_t a = marcas[base + i], b = i + 1 < n ? marcas[base + i + 1] - 1 : o.size(); return std::string_view(o).substr(a, b - a); };
  const std::string cola(trozo(n - 1));
  size_t k = n;
  while (k > 1 && trozo(k - 2) == cola) --k;
  if (k < n) o.resize(marcas[base + k] - 1);
}

// ── char s[N] ─────────────────────────────────────────────────────────────────
// Casi siempre es un texto, y acaba donde hay un 0. Pero scanf("%s", s + 1) lo deja a partir de la posición 1 (1), y a veces no
// es un texto, sino una letra por cada cosa (2): entonces hay ceros por medio. instrumentar.py dice cuáles: "s=1 letra=2".
static std::unordered_map<std::string, char>& usos_de_letras() { static auto& m = *new std::unordered_map<std::string, char>; return m; }
bool letras_de(const char* quienes) {
  std::istringstream s(quienes);
  for (std::string q; s >> q;) usos_de_letras()[q.substr(0, q.size() - 2)] = q.back() - '0';
  return true;
}
void texto(std::string& o, const char* s, size_t tam) {
  const size_t tope = std::min<size_t>(tam, 400);
  auto hay = [&](size_t i) { return s[i] && !sin_iniciar(s + i, 1, 'c'); };
  size_t n = 0;
  if (!letras || hay(0) && letras == 1) {
    while (n < tope && s[n]) ++n;
    if (n && !hay(0)) { o += VZ_NADA; return; }
  } else if (letras == 1) {
    if (tope > 1 && hay(1)) for (n = 1; n < tope && s[n];) ++n;
  } else {
    for (n = tope; n && !hay(n - 1);) --n;
  }
  std::string t(s, n);
  if (letras) for (size_t i = 0; i < n; ++i) if (!hay(i)) t[i] = 0;
  quedan -= 1 + (int)n / 8; esc(o, t);
}

// ── Variables vivas y funciones abiertas ──────────────────────────────────────
// Estos registros no se destruyen nunca: el programa aún puede liberar memoria al salir.
// `clave` es el nombre con el que sale en la traza: el de una estructura lleva detrás un \1, por si una
// función tiene un entero que se llama igual (traza.nombra lo quita). `huella`: cómo estaba la última vez que se vio.
// Un puntero al principio de un new T[n] es esa lista: `datos` es entonces dónde está, y no la dirección del puntero.
enum De { VARIABLE, PARAMETRO, ESTE };   // ESTE: un campo del objeto en cuyo método se está
struct Viva {
  std::string nombre, clave; const void* p; Escribe fn; Donde donde; const char *tipo, *clase; int marco; bool suelta; unsigned id; const Puntero* punt; const void* datos; std::pair<const void*, size_t> array;
  size_t huella = 0; const void* destino = nullptr; De de = VARIABLE; bool objeto = false; char letras = 0;
};
static std::vector<Viva>& vivas() { static auto& v = *new std::vector<Viva>; return v; }
// `linea` es la última que ha corrido en esa llamada, `duda` un if del que aún no se sabe si ha entrado, `roto` si lo último es un break, y
// `vueltas`, por cuál va cada for (x : v) que está abierto: (línea, número).
// Y, si es un método, `yo` es su objeto, y `campos` o `nodo`, cómo se enseña. `son`: cómo se llama lo que ella conoce con otro nombre, {a: base, this: bit}.
struct Marco {
  const char* nombre; bool sale = false, roto = false; std::string texto{}; int linea = 0, duda = 0; std::vector<std::pair<int, int>> vueltas{};
  const void* yo = nullptr; void (*campos)(const std::string&, const void*) = nullptr; Escribe nodo = nullptr; const std::type_info* tipo = nullptr; std::map<std::string, std::string> son{};
  std::vector<std::pair<const char*, size_t>> usa{};      // en una lambda, lo que ha capturado por referencia: es de quien la llama, pero ella también lo cambia
  bool coge(const void* p) const { for (const auto& [ini, n] : usa) if ((const char*)p >= ini && (const char*)p < ini + n) return true; return false; }
};
static std::vector<Marco>& marcos() { static auto& v = *new std::vector<Marco>; return v; }
static bool es_suelta(const char* t) { return !*t || !strcmp(t, "str") || !strcmp(t, "ptr") || !strcmp(t, "iter"); }

// Las casillas que se piden aparte: "cnt 500000 99999;dsu.p 70000" (ver vistas/recorte.py).
static const std::unordered_map<std::string, std::vector<size_t>>& pedidas() {
  static const auto& m = *[] {
    auto* p = new std::unordered_map<std::string, std::vector<size_t>>;
    if (const char* v = getenv("VIZ_CASILLAS")) {
      std::istringstream s(v);
      for (std::string q; std::getline(s, q, ';');) { std::istringstream t(q); std::string n; t >> n; for (size_t k; t >> k;) (*p)[n].push_back(k); }
    }
    return p;
  }();
  return m;
}
static size_t salta = 0;                 // se están saltando vueltas de un bucle: cuál de los abiertos, contando desde 1 (ver empieza)
void registra(const std::string& nombre, const void* p, Escribe fn, const char* tipo, const char* clase, Donde donde, const Puntero* punt, std::pair<const void*, size_t> array) {
  const bool s = es_suelta(tipo);
  static unsigned cuenta = 0;
  vivas().push_back({nombre, s ? nombre : nombre + '\1', p, fn, donde, tipo, clase, (int)marcos().size(), s, ++cuenta, punt, p, array});
  if (const auto& m = usos_de_letras(); !m.empty()) if (auto it = m.find(nombre.substr(nombre.rfind('.') + 1)); it != m.end()) vivas().back().letras = it->second;
}
static const void* destino = nullptr;    // a dónde apuntaba el último iterador que se ha mirado
static const Viva* principio = nullptr;  // y si era el principio de una lista, de cuál
static bool liberada(const void* p);
static void flecha(std::string& o, const std::string& que) {      // un par, sin corchetes, y un texto, sin comillas
  esc(o, "→ " + (que.size() > 1 && strchr("[\"", que[0]) ? que.substr(1, que.size() - 2) : que));
}
bool senala(std::string& o, const void* e, const std::type_info& t, bool dentro, size_t tam, Escribe lee) {
  const auto& v = vivas();
  destino = e; principio = nullptr;
  std::string cual;
  for (const Que que : {POS, FIN, VALOR, ACABA})         // el final de una puede ser el principio de otra: primero, los elementos
    if (!dentro || que >= VALOR) for (size_t i = v.size(); i--;) if (v[i].donde && !(v[i].punt && v[i].suelta) && v[i].donde(cual, v[i].p, e, t, que)) {
      if (que == VALOR) flecha(o, cual);
      else if (que == ACABA) o += "\"→ end()\"";
      else { if (cual == "0") principio = &v[i]; o += "{\"@\":["; esc(o, v[i].clave); o += ','; o += cual; o += "]}"; }
      return true;
    }
  if (!tam) { if (dentro) o += "\"→\""; return dentro; }      // lo que hay en un iterador perdido no se mira, pero lo que lleva al lado sí se enseña
  if (!e) { o += "null"; return true; }
  if (liberada(e)) { o += dentro ? "\"liberada\"" : "\"memoria liberada\""; return true; }
  if (sin_iniciar(&e, sizeof e, 'p') || !legible(e, tam)) { o += VZ_NADA; return true; }
  if (!lee(cual, e)) return false;
  if (cual == VZ_NADA) o += cual; else flecha(o, cual);
  return true;
}
void en_fila(std::string& s) {
  std::string o; int prof = 0;
  for (size_t i = 0; i < s.size(); ++i) {
    if (s[i] == '"') {
      const size_t a = i; for (++i; s[i] != '"'; ++i) if (s[i] == '\\') ++i;
      if (prof == 1 && s[i + 1] == ':') { ++i; continue; }      // el nombre de un campo
      o.append(s, a, i - a + 1); continue;
    }
    const bool abre = s[i] == '{' || s[i] == '[', cierra = s[i] == '}' || s[i] == ']';
    prof += abre;
    o += prof == 1 && abre ? '[' : prof == 1 && cierra ? ']' : s[i];
    prof -= cierra;
  }
  s = o;
}
size_t cuantas() { return vivas().size(); }
static std::pair<const char*, const char*> cerca{};      // el último trozo de memoria en el que se ha mirado un índice (ver se_sale)
void quita_desde(size_t marca) { vivas().erase(vivas().begin() + marca, vivas().end()); cerca = {}; }

// ── Nodos con punteros ────────────────────────────────────────────────────────
// Un nodo que se ha visto se sigue enseñando mientras exista, aunque un momento nadie lo apunte.
struct Nodo { int id; void (*fn)(std::string&, const void*); const char* clase; std::string antes; };
static std::map<const void*, Nodo>& nodos() { static auto& m = *new std::map<const void*, Nodo>; return m; }
static std::vector<int>& borrados() { static auto& v = *new std::vector<int>; return v; }
static std::set<const void*>& libres() { static auto& v = *new std::set<const void*>; return v; }
// Estos registros también piden y liberan memoria: mientras se tocan, no hay que escucharse a uno mismo.
static bool interno = false;
struct Interno { const bool antes = interno; Interno() { interno = true; } ~Interno() { interno = antes; } };
static bool liberada(const void* p) { return libres().count(p); }
// Mirar una variable puede romper el programa sin que él haga nada mal: un puntero que aún señala a un objeto que ya no está, una clase sin
// construir. Entonces se deja, y sigue como si nadie hubiera mirado.
template <class F> static bool mira(F lee) {
  const bool antes = interno;
  if (a_salvo(lee)) return true;
  interno = antes;
  return false;
}
static bool valor(const Viva& e, std::string& val) {
  bool sale = false;
  if (mira([&] { sale = e.fn(val, e.p); })) return sale;
  val = VZ_NADA;
  return !*e.tipo && !*e.clase;          // una estructura que no se puede leer no se enseña
}

bool nodo(std::string& o, const void* p, size_t tam, size_t alinea, void (*fn)(std::string&, const void*), const char* clase) {
  static int sig = 0;
  static bool probando = false;
  if (probando) return true;
  const Interno _;
  if (!p) { o += "null"; return true; }
  if (sin_iniciar(&p, sizeof p, 'p') || (uintptr_t)p % alinea || !legible(p, tam)) { o += VZ_NADA; return true; }
  if (libres().count(p)) { o += "\"memoria liberada\""; return true; }
  auto it = nodos().find(p);
  if (it == nodos().end()) {
    if ((int)nodos().size() >= NODOS) { o += "\"…\""; return true; }
    static std::string prueba; prueba.clear();
    const int cabian = quedan; probando = true;          // ¿hay ahí uno, o es lo que quedó de otra cosa?
    const bool vale = mira([&] { fn(prueba, p); });
    probando = false; quedan = cabian;
    if (!vale) { o += VZ_NADA; return true; }
    it = nodos().emplace(p, Nodo{++sig, fn, clase, ""}).first;
  }
  o += "{\"@\":" + std::to_string(it->second.id) + "}";
  return true;
}
static void olvida(const void* desde, const void* hasta, bool apunta) {
  const Interno _;
  auto& m = nodos();
  for (auto it = m.lower_bound(desde); it != m.end() && it->first < hasta; it = m.erase(it)) {
    if (!it->second.antes.empty()) borrados().push_back(it->second.id);
    if (apunta) libres().insert(it->first);
  }
}

// ── La memoria que pide el programa ───────────────────────────────────────────
struct Bloque { size_t bytes; bool varios; };      // `varios`: con new T[n], aunque n sea 1
static std::map<const void*, Bloque>& bloques() { static auto& m = *new std::map<const void*, Bloque>; return m; }
size_t tira(const void* p, size_t tam, bool cuenta) {
  auto it = bloques().upper_bound(p);
  if (it == bloques().begin()) return 0;
  const auto [bytes, varios] = (--it)->second;
  const size_t antes = (const char*)p - (const char*)it->first;
  if (cuenta && varios) {                // delante de los elementos va cuántos son
    size_t n;
    if (antes < sizeof n || antes >= bytes) return 0;
    memcpy(&n, (const char*)p - sizeof n, sizeof n);
    return n <= bytes / tam && antes + n * tam == bytes ? n : 0;
  }
  const size_t n = antes ? 0 : bytes / tam;
  return varios || n > 1 ? n : 0;        // malloc(sizeof(int)) es uno solo
}
static void vz_libera(void* p) {
  if (!p || interno) return;
  cerca = {};
  char* const fin = (char*)p + cabe(p);
  if (!nodos().empty()) olvida(p, fin, true);
  const Interno _;
  if (!bloques().empty()) if (auto it = bloques().find(p); it != bloques().end()) {      // una fila de una matriz: también sale en otra lista
    for (const size_t k : {size_t(0), sizeof(size_t), 2 * sizeof(size_t)}) if (k < it->second.bytes) libres().insert((char*)p + k);
    bloques().erase(it);
  }
  for (const Viva& e : vivas()) if (e.punt) if (const void* q = e.punt->lee(e.p); q >= p && q < fin) libres().insert(q);
}
constexpr size_t RELLENA = 4 << 20;
static void vz_reserva(void* p, size_t n, bool varios, bool apunta) {
  if (interno) return;
  const Interno _;
  if (auto& l = libres(); !l.empty()) l.erase(l.lower_bound(p), l.lower_bound((char*)p + cabe(p)));
  if (apunta) bloques()[p] = {n, varios};
}
void* vz_new(size_t n, bool varios) {
  void* p = malloc(n ? n : 1);
  if (!p) throw std::bad_alloc();
  memset(p, 0xAA, std::min(n, varios ? RELLENA : size_t(4096)));      // malloc no siempre rellena la que ya se había usado
  vz_reserva(p, n, varios, varios);
  return p;
}
void vz_delete(void* p) noexcept { vz_libera(p); suelta(p); }
// Para donde malloc no rellena la memoria: ver RELLENA en instrumentar.py.
void* nueva(size_t n) { void* p = malloc(n ? n : 1); if (!p) throw std::bad_alloc(); return memset(p, 0xAA, std::min(n, RELLENA)); }
void vieja(void* p) noexcept { suelta(p); }

// ── La traza: un objeto JSON por línea ────────────────────────────────────────
// El búfer es propio para que una señal lo pueda volcar en cualquier momento sin bloquearse.
volatile bool deprisa = false;
int va = 0, desde = 0, hasta = 0;
static long nada = 0;
long* aqui = &nada;
static int hondo = 0;                    // cuántas funciones hay abiertas, también las que han empezado cuando nadie mira y no están en marcos()
constexpr int BUCLES = 512, VUELTAS = 4096;
constexpr int SIN_DECIR = 117;           // con lo que sale si no puede ni contar lo que ha pasado: ver motor.py
struct Traza;
static void lo_que_sobra(Traza& t);
struct Traza {
  int fd = -1, pasos = 0, max = 1500;
  // Bucles largos (ver empieza): de cuáles se saltan vueltas y cuántas se enseñan; en cuáles, contando las de todos los bucles, se vuelve a
  // mirar; y lo que se ha saltado y aún no se ha contado: (línea, cuántas). `da`: cuántas vueltas han dado entre todos.
  bool largo[BUCLES] = {}; long vueltas = 0, da = 0, proxima = 0; std::vector<long> mira{}, salidas{}; std::pair<int, long> saltado{0, 0};
  long cuenta[VUELTAS + 2] = {}, mayor[BUCLES] = {};           // cuántas sondas corren en la vuelta k de algún bucle, y la mayor vuelta a la que llega cada uno
  int hondura[BUCLES] = {};              // y dentro de cuántos está, contándolo a él
  size_t total = 0, cap = 1 << 22; volatile size_t n = 0; char* buf;
  volatile sig_atomic_t cortar = 0; bool acabada = false, roto = false; long salida = 0;      // `roto`: el bucle que está acabando, acaba con un break
  bool charla = false;                   // un problema interactivo: alguien le contesta
  double empezo = 0, limite = 0, de_mas = 0;      // cuánto puede trabajar, y cuánto más se le espera si el ordenador está muy cargado: ver le_deben
  size_t abierto = 0;                    // cuántas llamadas había en el último paso, si falta decir qué línea le sigue
  struct Visto { std::string valor; unsigned id = 0; };
  std::unordered_map<std::string, Visto> antes; std::unordered_set<std::string> dicha;
  struct Este { std::string nombre; int desde, hasta; };      // en qué pasos se ha enseñado un campo como «this.x»
  std::unordered_map<const void*, Este> estes;
  bool recien(int hasta) const {         // ¿se acaba de construir? F a(2), b(3); a acabó cuando empezaba b, y b, ahora mismo
    if (hasta == pasos) return true;
    for (const auto& [p, x] : estes) if (x.desde == hasta + 1) return recien(x.hasta);
    return false;
  }
  Traza();
  void a_disco(const char* s, size_t t) { al_archivo(fd, s, t); }
  static long vuelta_que_salta();
  static std::pair<int, long> bucle_que_salta();
  void vuelca() { a_disco(buf, n); n = 0; }
  void escribe(const std::string& s) {
    total += s.size();
    if (n + s.size() > cap) vuelca();
    if (s.size() > cap) return a_disco(s.data(), s.size());
    memcpy(buf + n, s.data(), s.size()); n = n + s.size();
  }
  void di_largos();
  std::string nacen{};                   // las que se han declarado, y nada más, desde el último paso: si el programa se rompe ahora, que se sepa que no valían nada
  // Puede haber destrozado la memoria entera, también la de aquí: primero se guarda lo que ya se sabe y, si al contar algo más se vuelve a romper, se
  // dice solo lo primero que ha pasado, y dónde, sin tocar nada de lo que se pide con new, que es donde se escribe sin querer.
  [[noreturn]] void muere(const char* que) {
    static volatile int vez = 0, en = 0; static const char* volatile primero = nullptr;
    if (vez) que = primero, va = en; else primero = que, en = va;
    vez = vez + 1;
    if (vez > 3) se_va(SIN_DECIR);
    vuelca();
    if (vez == 1) { di_largos(); if (!nacen.empty()) a_disco(nacen.data(), nacen.size()); }
    char b[160]; int k = 0;
    auto pon = [&](const char* s) { while (*s) b[k++] = *s++; };
    auto numero = [&](long x) { char c[24]; int n = 0; do c[n++] = char('0' + x % 10); while (x /= 10); while (n) b[k++] = c[--n]; };
    pon("{\"error\":\""); pon(que); pon("\",\"linea\":"); numero(std::max(va, 0));
    if (vez == 1 && salta) pon(",\"salto\":"), numero(std::max(vuelta_que_salta(), 0L));
    if (vez == 1 && salta && !strcmp(que, "output")) { const auto [l, k] = bucle_que_salta(); pon(",\"salta\":["); numero(l); pon(","); numero(std::max(k, 0L)); pon("]"); }
    if (vez == 1 && feof(stdin)) pon(",\"eof\":true");
    pon("}\n");
    a_disco(b, k); vez = 3;
    static bool ya = false;              // la salida que el programa tenía pendiente, si se deja, y lo que quedaba por leer
    if (!ya) { ya = true; alarma(150); std::cout.flush(); fflush(stdout); fflush(stderr); lo_que_sobra(*this); }
    se_va(100);
  }
};
static void al_acabar();
// No va con new: si el programa escribe donde no debe, lo más fácil es que sea en lo que se ha pedido con new, y esto hace falta para contarlo.
static Traza& traza() { alignas(Traza) static char aqui_mismo[sizeof(Traza)]; static Traza& t = *new (aqui_mismo) Traza; static const int fin = atexit(al_acabar); (void)fin; return t; }

// Las comprobaciones del compilador (-fsanitize-trap) paran el programa con una instrucción
// que lleva dentro el motivo: desbordamiento, índice fuera de un array, falta un return…
static const char* motivo(const void* pc) {
  int k = -1;
  if (pc && legible(pc, 5)) {
    const unsigned char* i = (const unsigned char*)pc; (void)i;
#if defined(__x86_64__)
    if (i[0] == 0x67 && i[1] == 0x0f && i[2] == 0xb9) k = i[3] == 0x40 ? i[4] : 0;      // el 0, una suma que desborda, no se escribe
#elif defined(__aarch64__)
    uint32_t w; memcpy(&w, i, 4);
    if ((w & 0xFFE0001F) == 0xD4200000 && (w >> 13 & 0xFF) == 0x55) k = w >> 5 & 0xFF;
#endif
  }
  switch (k) {
    case 0: case 12: case 13: case 21: return "desborda";
    case 3: return "fpe";
    case 11: return "sin_return";
    case 18: return "array";
    case 20: return "desplaza";
#ifdef __clang__
    default: return "trap";              // una comprobación de la librería (vector, string, stack…)
#else
    default: return "trampa";            // g++ no deja escrito el motivo
#endif
  }
}
static bool parado = true;
static const char* sin_tiempo() {
  if (hondo > 20000) return "honda";                    // una recursión sin fin tarda en llenar la pila
  if (!traza().charla) return "timeout";
  return parado && trabajado() * 2 < reloj() - traza().empezo ? "espera" : "timeout";      // casi todo el rato ha estado parado, y no porque otros no le dejaran
}
// En un ordenador muy cargado el reloj corre, pero a él casi no le dejan trabajar: se le da el rato que le deben, sin pasarse de `de_mas`.
static bool le_deben() {
  const Traza& t = traza();
  const double suyo = trabajado(), le_queda = t.limite + t.de_mas - (reloj() - t.empezo);
  if (t.charla || suyo > .75 * t.limite || le_queda <= 0) return false;
  alarma(long(1000 * std::min(t.limite - suyo, le_queda)) + 1);
  return true;
}
static void suena(bool en_read) {
  static volatile sig_atomic_t veces = 0;
  if (veces) traza().muere(sin_tiempo());
  if (le_deben()) return;
  const Traza& t = traza();              // si pregunta quien le contesta, y no espera nada, es que aún iba a ello: se mira otra vez enseguida
  if (const double ha = reloj() - t.empezo; t.charla && !en_read && trabajado() * 2 < ha && ha < t.limite + t.de_mas) return alarma(20);
  veces = 1; parado = en_read; traza().cortar = 1; deprisa = false; alarma(60);      // primero, por las buenas
}
static void se_rompe(Rotura que, const void* donde) {
  switch (que) {
    case ABORTA: traza().muere("abort");
    case CUENTA: traza().muere("fpe");
    case PILA: traza().muere("pila");
    case AJENA: traza().muere(hondo > 2000 ? "pila" : (uintptr_t)donde < 65536 ? "nulo" : "segfault");
    case TRAMPA: traza().muere(motivo(donde));
    case ESCRIBE: traza().muere("output");
  }
}
size_t vz_bit(size_t n, size_t i) { if (i >= n) traza().muere("array"); return i; }
void se_sale(const void* p, size_t tam, long long i) {
  const char* const a = (const char*)p;
  if (a < cerca.first || a >= cerca.second) {
    if (deprisa) return;                                 // buscarlo cada vez sería lento
    const Interno _;
    cerca = {};
    if (auto it = bloques().upper_bound(p); it != bloques().begin()) if (const char* de = (const char*)(--it)->first; a < de + it->second.bytes) cerca = {de, de + it->second.bytes};
    if (!cerca.first) for (const Viva& v : vivas()) if (const char* de = (const char*)v.array.first; de && a >= de && a < de + v.array.second) { cerca = {de, de + v.array.second}; break; }
    if (!cerca.first) return;                            // no se sabe de dónde ha salido
  }
  const char* const q = a + i * (long long)tam;
  if (q < cerca.first || q + tam > cerca.second) traza().muere("array");
}
// Los nodos de un set o de un map, por dentro. El que va detrás del último no es de verdad: está en el propio set, y lo que hay donde iría su valor es otra cosa.
void vz_al_final() { traza().muere("fin"); }
#if defined(__GLIBCXX__)
using NodoRB = std::_Rb_tree_node_base;
static const NodoRB* nodo_de(const void* valor, size_t) { return (const NodoRB*)((const char*)valor - sizeof(NodoRB)); }
static const NodoRB *izq(const NodoRB* n) { return n->_M_left; }
static const NodoRB *padre(const NodoRB* n) { return n->_M_parent; }
static bool borrado(const NodoRB* n) { return (unsigned)n->_M_color > 1 || (uintptr_t)n->_M_left == 0x5555555555555555; }      // lo que deja free() encima
static bool es_el_final(const NodoRB* n) { return !n->_M_parent || (n->_M_color == std::_S_red && n->_M_parent->_M_parent == n); }
#else
struct NodoRB { const NodoRB *izq, *der, *padre; };                // del final solo existe el primero
static const NodoRB* nodo_de(const void* valor, size_t alinea) { return (const NodoRB*)((const char*)valor - (24 + alinea) / alinea * alinea); }
static const NodoRB* izq(const NodoRB* n) { return n->izq; }
static const NodoRB* padre(const NodoRB* n) { return n->padre; }
static bool borrado(const NodoRB* n) { return (uintptr_t)n->izq == 0x5555555555555555; }
#ifdef __APPLE__
static bool es_el_final(const NodoRB* n) { return !malloc_size(n); }      // los de verdad se piden con new
#else
static bool es_el_final(const NodoRB*) { return false; }         // no se sabe
#endif
#endif
void vz_nodo(const void* valor, size_t alinea) {
  const NodoRB* n = nodo_de(valor, alinea);
  if (borrado(n)) traza().muere("borrado");
  if (es_el_final(n)) vz_al_final();
}
void vz_previo(const void* valor, size_t alinea) {
  const NodoRB* n = nodo_de(valor, alinea);
  if (borrado(n)) traza().muere("borrado");
  if (es_el_final(n)) { if (!izq(n) || izq(n) == n) vz_al_final(); return; }      // vacío
  if (izq(n)) return;
  const NodoRB* de = padre(n);
  while (!es_el_final(de) && izq(de) == n) n = de, de = padre(de);
  if (es_el_final(de) && izq(n) != n) traza().muere("primero");
}
Traza::Traza() : buf((char*)malloc(cap)) {
  const char* p = getenv("VIZ_OUT");
  if (p) fd = open(p, O_WRONLY | O_CREAT | O_TRUNC | O_BINARY, 0644);
  if (const char* m = getenv("VIZ_MAX")) max = atoi(m);
  if (const char* m = getenv("VIZ_VUELTAS")) vueltas = atol(m);
  if (const char* m = getenv("VIZ_LARGOS")) { std::istringstream s(m); for (int b; s >> b;) if (b > 0 && b < BUCLES) largo[b] = true; }
  if (const char* m = getenv("VIZ_MIRA")) { std::istringstream s(m); for (long k; s >> k;) mira.push_back(k); std::sort(mira.rbegin(), mira.rend()); if (!mira.empty()) proxima = mira.back(); }
  vigila();
  charla = getenv("VIZ_CHARLA"); empezo = reloj();
  if (const char* m = getenv("VIZ_DE_MAS_MS")) de_mas = atol(m) * 1e-3;
  if (const char* m = getenv("VIZ_TIMEOUT_MS")) limite = atol(m) * 1e-3, alarma(atol(m));
}

static void con_coma(std::string& o) { if (!o.empty()) o += ','; }

// Lo que se ve a través de los punteros. Uno puede ser el principio de una lista (int* a = new int[n]) o llevar a un objeto suelto
// (Grafo* g = new Grafo(5)), y entonces se enseñan sus campos. También los del objeto en cuyo método se está.
// Los campos se añaden al final de vivas(), solo para este paso: el que ya estaba en el anterior sigue siendo el mismo.
static std::vector<Viva>& previas() { static auto& v = *new std::vector<Viva>; return v; }
static void amplia() {
  auto& V = vivas();
  const int arriba = (int)marcos().size();
  auto abre = [&](const char* nombre, const void* q, void (*campos)(const std::string&, const void*), int marco, De de) {
    size_t i = V.size(); campos(nombre, q);
    for (; i < V.size(); ++i) {
      Viva& n = V[i]; n.marco = marco; n.de = de;
      for (const Viva& a : previas()) if (a.p == n.p && a.nombre == n.nombre) { n.id = a.id; n.huella = a.huella; n.destino = a.destino; break; }
    }
  };
  static std::vector<const void*> ya; ya.clear();
  auto estaba = [&](const void* q) { for (const void* x : ya) if (x == q) return true; ya.push_back(q); return false; };
  for (int k = arriba; k--;) {
    Marco& m = marcos()[k];
    if (!m.yo || (!ya.empty() && ya.back() == m.yo)) continue;
    if (m.campos) { if (!estaba(m.yo)) abre("this", m.yo, m.campos, k + 1, ESTE); }
    else if (k + 1 == arriba) { registra("this", &m.yo, m.nodo, "ptr", "", nullptr); V.back().de = ESTE; V.back().id = 0; }
  }
  ya.clear();
  for (size_t i = 0; i < V.size() && V.size() < 100000; ++i) {
    if (!V[i].punt) continue;
    const Puntero& t = *V[i].punt;
    const void* q = t.lee(V[i].p);
    bool lista = q && tira(q, t.tam, t.cuenta);
    for (size_t j = i; j-- && lista && V[j].marco == V[i].marco;) if (V[j].punt && !V[j].suelta && V[j].datos == q) lista = false;      // int* p = a: p recorre a
    Viva& e = V[i];
    e.objeto = false; e.datos = lista ? q : e.p;
    if (lista == e.suelta) { e.suelta = !lista; e.tipo = lista ? t.tipo : t.casilla ? "iter" : "ptr"; e.clave = lista ? e.nombre + '\1' : e.nombre; }
    if (lista || !t.campos || !q || sin_iniciar(&q, sizeof q, 'p') || liberada(q) || nodos().count(q)) continue;
    bool antes = false;                  // el mismo objeto, visto desde otra función: basta con los de la primera y la de ahora
    for (const void* x : ya) antes = antes || x == q;
    if (e.marco < arriba && antes) { e.objeto = true; continue; }
    if (!legible(q, t.tam)) continue;
    if (!antes) ya.push_back(q);
    e.objeto = true;
    abre(std::string(e.nombre).c_str(), q, t.campos, e.marco, e.de == ESTE ? ESTE : VARIABLE);
  }
}
static void recoge(size_t fijas) {
  auto& V = vivas();
  previas().assign(std::make_move_iterator(V.begin() + fijas), std::make_move_iterator(V.end()));
  V.erase(V.begin() + fijas, V.end());
}

// En qué línea va cada llamada y qué han dicho los if y los while desde el último paso (los últimos, si son muchos).
static bool dentro = false;              // copiar un valor puede ejecutar código del usuario, que también lleva sondas
static std::vector<int>& condiciones() { static auto& v = *new std::vector<int>; return v; }
static std::vector<std::pair<int, int>>& vueltas() { static auto& v = *new std::vector<std::pair<int, int>>; return v; }      // las que han empezado desde el último paso
static void decide(Marco& m, bool entra) {
  if (!m.duda) return;
  const Interno _;
  if (salta) { m.duda = 0; return; }
  auto& c = condiciones();
  if (c.size() >= 128) c.erase(c.begin(), c.begin() + 64);
  c.push_back(entra ? m.duda : -m.duda); m.duda = 0;
}
void va_por(int linea) { if (!dentro && !marcos().empty()) { Marco& m = marcos().back(); decide(m, false); m.linea = linea; m.roto = false; } }
static void decide_ya(int linea, bool entra) { Marco& m = marcos().back(); m.duda = linea; decide(m, entra); }
void sigue(int linea) { if (!dentro && !marcos().empty()) { va_por(linea); decide_ya(linea, true); } }
void deja(int linea) { if (!dentro && !marcos().empty()) { const bool roto = marcos().back().roto; va_por(linea); if (!roto) decide_ya(linea, false); traza().roto = roto; } }
void rompe() { if (!dentro && !marcos().empty()) marcos().back().roto = true; }
void fuera(int linea) { if (!dentro && !marcos().empty()) { const bool roto = marcos().back().roto; va_por(linea); traza().roto = roto; } }
void vuelta(int linea) {
  if (dentro || marcos().empty() || traza().acabada) return;
  const Interno _;
  auto& suyas = marcos().back().vueltas;
  size_t i = 0;
  while (i < suyas.size() && suyas[i].first != linea) ++i;
  if (i == suyas.size()) suyas.push_back({linea, 0});
  ++suyas[i].second;
  for (auto& [l, k] : vueltas()) if (l == linea) { k = suyas[i].second; return; }
  vueltas().push_back(suyas[i]);
}
void acaba(int linea) {
  if (dentro || marcos().empty()) return;
  const Interno _;
  auto& suyas = marcos().back().vueltas;
  for (size_t i = 0; i < suyas.size(); ++i) if (suyas[i].first == linea) { suyas.erase(suyas.begin() + i); return; }
}

// ── Bucles largos ─────────────────────────────────────────────────────────────
// Muchas plantillas empiezan precalculando un millón de cosas, y ahí se irían todos los pasos sin llegar a lo que interesa. Si no caben, el
// programa se vuelve a ejecutar (ver Motor.trazar): de los bucles largos se enseñan unas pocas vueltas y las demás corren sin mirarlas.
// `va`: por qué vuelta; `mayor`: la mayor, contando los que tiene alrededor; `esta` y `antes`: qué número hacen, entre las de todos los bucles, la
// última que ha empezado y la anterior; `libre`: ya no se salta.
struct Bucle { int id, linea, ini, fin, marco; long va, mayor, esta, antes; bool libre; };
static std::vector<Bucle>& bucles() { static auto& v = *new std::vector<Bucle>; return v; }
long Traza::vuelta_que_salta() { return bucles()[salta - 1].antes; }
std::pair<int, long> Traza::bucle_que_salta() { const Bucle& x = bucles()[salta - 1]; return {x.linea, x.va - traza().vueltas}; }
/** Hay que llamarla cada vez que cambia qué bucles hay, o si se está saltando alguno. */
static void ajusta() {
  auto& b = bucles(); Traza& t = traza();
  const bool suyo = salta && b[salta - 1].marco == hondo;      // en las funciones a las que llama, sus líneas no dicen nada
  desde = suyo ? b[salta - 1].ini : INT_MIN; hasta = suyo ? b[salta - 1].fin : INT_MAX;
  aqui = &t.cuenta[b.empty() ? 1 : std::min<long>(b.back().mayor, VUELTAS)];
  deprisa = (salta || t.acabada) && !t.cortar;
}
/** Cierra los bucles que hay a partir del número `n`. `de_golpe`: con un break, un return… La vuelta en la que eso pasa suele ser la que interesa. */
static void cierra(size_t n, bool de_golpe) {
  auto& b = bucles(); Traza& t = traza();
  if (salta > n) {
    const Bucle& x = b[salta - 1];
    if (de_golpe && t.salidas.size() < 40) { const Interno _; t.salidas.push_back(x.esta); }
    t.saltado = {x.linea, x.va - t.vueltas}; salta = 0;
  }
  for (; b.size() > n; b.pop_back()) {
    const Bucle& x = b.back();
    long& m = t.mayor[std::min(x.id, BUCLES - 1)]; m = std::max(m, x.va);
    const long fuera = b.size() > 1 ? b[b.size() - 2].mayor : 1;      // si se le quitan vueltas, hay un paso más: el que lo cuenta
    if (x.va > fuera) { ++t.cuenta[std::min<long>(fuera, VUELTAS)]; --t.cuenta[std::min<long>(x.va, VUELTAS + 1)]; }
  }
  ajusta();
}
/** Dónde está, entre los abiertos de esta función, el bucle `id`. 0 si no está. */
static size_t busca(int id) {
  auto& b = bucles();
  for (size_t i = b.size(); i && b[i - 1].marco == hondo; --i) if (b[i - 1].id == id) return i;
  return 0;
}
void empieza(int linea, int id, int ini, int fin) {
  if (dentro) return;
  auto& b = bucles(); Traza& t = traza();
  const bool toca = ++t.da == t.proxima;
  if (toca) { t.mira.pop_back(); t.proxima = t.mira.empty() ? 0 : t.mira.back(); }
  else if (deprisa && !b.empty() && b.back().id == id && b.back().marco == hondo) {      // lo que pasa casi siempre
    Bucle& x = b.back();
    x.antes = x.esta; x.esta = t.da;
    if (++x.va > x.mayor) { x.mayor = x.va; if (x.va <= VUELTAS) aqui = &t.cuenta[x.va]; }
    if (t.cortar) deprisa = false;
    return;
  }
  if (const size_t i = busca(id)) { if (i < b.size()) cierra(i, true); }      // si queda alguno de dentro, es que se ha salido con un goto
  else {
    while (!b.empty() && b.back().marco == hondo && (linea < b.back().ini || linea > b.back().fin)) cierra(b.size() - 1, true);
    const Interno _; b.push_back({id, linea, ini, fin, hondo, 0, 1, 0, 0, false}); int& h = t.hondura[std::min(id, BUCLES - 1)]; h = std::max(h, (int)b.size());
  }
  Bucle& x = b.back();
  x.antes = x.esta; x.esta = t.da;
  x.mayor = std::max(b.size() > 1 ? b[b.size() - 2].mayor : 1L, ++x.va);
  if (!salta && t.vueltas && x.va > t.vueltas && !x.libre && t.largo[std::min(id, BUCLES - 1)] && !t.acabada) salta = b.size();
  if (toca && salta && salta == b.size()) {
    if (x.va - 1 > t.vueltas) t.saltado = {x.linea, x.va - 1 - t.vueltas};
    x.libre = true; salta = 0;
    for (auto& [l, k] : marcos().back().vueltas) if (l == linea) { k = x.va; vueltas().assign(1, {l, k}); }      // for (x : v): por qué elemento va
  }
  ajusta();
  static bool otra = false;              // se ha acabado el tiempo, y en una vuelta entera no ha habido ningún paso en el que contarlo: while (x < y);
  if (t.cortar && otra) { va = linea; if (salta) sale_del_salto(); t.muere(sin_tiempo()); }
  otra = t.cortar;
}
static void di_que_salta() {             // el paso que cuenta lo que se ha saltado
  const int linea = traza().saltado.first, ahora = va;
  if (!linea) return;
  va_por(linea); paso(linea, nullptr, true); va = ahora;
}
void termina(int id) {
  if (dentro) return;
  if (const size_t i = busca(id)) { cierra(i - 1, traza().roto); di_que_salta(); }
  traza().roto = false;
}
void sale_del_salto() {
  if (salta && !dentro && bucles()[salta - 1].marco == hondo) { cierra(salta - 1, !traza().cortar); di_que_salta(); }
}
/** Si no han cabido todos los pasos: cuántas vueltas se pueden enseñar para que quepan, y qué bucles tienen más. Si caben, los que dan más de
 *  las que nadie va a mirar una a una. */
constexpr long DEMASIADAS = 200;
void Traza::di_largos() {
  if (!max || (!acabada && vueltas)) return;
  if (!dentro) cierra(0, false);
  long van = 0, v = 0;
  if (acabada) while (v < VUELTAS && (van += cuenta[v + 1]) <= max) ++v; else v = DEMASIADAS;
  v = std::min(v, DEMASIADAS);
  if (v < 4) v = 64;                     // demasiadas llamadas, o bucles unos dentro de otros: no va a caber, pero que no se quede en el primero
  char b[4096]; int k = 0, h = 1;
  for (int i = 1; i < BUCLES && k < 4000; ++i) if (mayor[i] > v) { k += snprintf(b + k, 16, "%s%d", k ? "," : "", i); h = std::max(h, hondura[i]); }
  if (!k) return;
  char c[96]; const int m = snprintf(c, sizeof c, "{\"vueltas\":%ld,\"hondura\":%d,\"largos\":[", v, h);
  vuelca(); a_disco(c, m); a_disco(b, k); a_disco("]}\n", 3);
}
// ── La entrada ────────────────────────────────────────────────────────────────
// Si cin o scanf se quedan sin nada que leer, o hay una letra donde esperaban un número, el programa sigue como si nada, con un 0 o un texto
// vacío, y lo que sale mal es otra cosa. Se apunta en qué línea ha pasado la primera vez y, al acabar, cuántos bytes han quedado sin leer.
// Lo demás se piensa en lectura.py.
static bool ya_fallo = false;
static void no_ha_leido(int linea, bool fin) {
  Traza& t = traza();
  if (ya_fallo || t.charla) return;
  ya_fallo = true;
  char b[80]; t.vuelca(); t.a_disco(b, snprintf(b, sizeof b, "{\"lee\":{\"falta\":%d,\"fin\":%s}}\n", linea, fin ? "true" : "false"));
}
int vz_lee(int linea, int pide, int da) { if (da < pide) no_ha_leido(linea, da < 0 || feof(stdin)); return da; }      // scanf: cuántos datos pide y cuántos ha leído
void vz_no_lee(int linea, const std::istream& f) { if (f.rdbuf() == std::cin.rdbuf() || dynamic_cast<const std::__viz_tubo*>(f.rdbuf())) no_ha_leido(linea, f.eof()); }
static void lo_que_sobra(Traza& t) {
  if (t.charla || getenv("VIZ_SIN_RESTO")) return;
  Interno i;
  if (!ya_fallo && std::cin.fail()) no_ha_leido(0, std::cin.eof());      // ya no se enseñaban los pasos: no se sabe en qué línea
  long quedan = 0;
  if (auto* b = std::cin.rdbuf()) while (b->sbumpc() != std::char_traits<char>::eof()) ++quedan;
  while (getc(stdin) != EOF) ++quedan;
  char b[48]; t.vuelca(); t.a_disco(b, snprintf(b, sizeof b, "{\"lee\":{\"quedan\":%ld}}\n", quedan));
}
static void decidido(std::string& l) {      // lo que han dicho los if y las vueltas que han empezado desde el último paso
  if (auto& c = condiciones(); !c.empty()) {
    l += ",\"si\":[";
    for (size_t i = 0; i < c.size(); ++i) { if (i) l += ','; l += '[' + std::to_string(std::abs(c[i])) + (c[i] > 0 ? ",true]" : ",false]"); }
    l += ']'; c.clear();
  }
  if (auto& c = vueltas(); !c.empty()) {
    l += ",\"vueltas\":[";
    for (size_t i = 0; i < c.size(); ++i) { if (i) l += ','; l += '[' + std::to_string(c[i].first) + ',' + std::to_string(c[i].second) + ']'; }
    l += ']'; c.clear();
  }
}
static void al_acabar() {
  Traza& t = traza();
  lo_que_sobra(t);
  if (!dentro) cierra(0, true);
  if (!t.salidas.empty()) {
    char b[1200]; int k = snprintf(b, sizeof b, "{\"salidas\":[");
    for (size_t i = 0; i < t.salidas.size(); ++i) k += snprintf(b + k, sizeof b - k, "%s%ld", i ? "," : "", t.salidas[i]);
    k += snprintf(b + k, sizeof b - k, "]}\n"); t.vuelca(); t.a_disco(b, k);
  }
  if (t.saltado.first) { char b[64]; t.vuelca(); t.a_disco(b, snprintf(b, sizeof b, "{\"salta\":[%d,%ld]}\n", t.saltado.first, t.saltado.second)); }
  else if (std::string l = "{\"acaba\":1"; !t.acabada) if (const size_t nada = l.size(); decidido(l), l.size() > nada) t.escribe(l += "}\n");
  t.di_largos(); t.vuelca();
}
void pregunta(int linea) { if (!dentro && !marcos().empty()) marcos().back().duda = linea; }
void entra() { if (!dentro && !marcos().empty()) decide(marcos().back(), true); }

void paso(int linea, const char* llamada, bool detras) {
  static const size_t NADA = std::hash<std::string>{}(VZ_NADA) | 1;
  Traza& t = traza();
  if (dentro) return;
  va = linea;
  for (auto& b = bucles(); !b.empty() && b.back().marco == hondo && (linea < b.back().ini || linea > b.back().fin);) cierra(b.size() - 1, true);      // se ha salido con un goto o una excepción
  if (salta && t.cortar) sale_del_salto();
  if (salta || t.acabada) {
    ++t.cuenta[bucles().empty() ? 1 : std::min<long>(bucles().back().mayor, VUELTAS)];
    if (t.cortar && !salta) t.muere(sin_tiempo());      // si se están saltando vueltas, en la próxima sonda se cuenta hasta dónde se ha llegado
    return;
  }
  struct Guarda { Interno i; size_t fijas = vivas().size(); Guarda() { dentro = true; } ~Guarda() { recoge(fijas); dentro = false; } } guarda;
  int tras = 0;                          // la línea que ha hecho los cambios que se van a ver
  if (const size_t k = marcos().size(); k) {
    Marco& m = marcos().back();
    decide(m, false); tras = m.linea ? m.linea : k > 1 ? marcos()[k - 2].linea : 0; m.linea = linea; m.roto = false;      // al entrar en una función, la que la llama
  }
  if (!ya_fallo && std::cin.fail()) no_ha_leido(tras, std::cin.eof());
  if (t.cortar && !t.saltado.first) { dentro = false; t.muere(sin_tiempo()); }      // lo que ha pasado en las vueltas que no se enseñan, sí se cuenta. Aquí todo está en su sitio, y se puede decir qué bucles daban vueltas
  ++t.cuenta[bucles().empty() ? 1 : std::min<long>(bucles().back().mayor, VUELTAS)];
  if (t.pasos >= t.max || t.total > (32u << 20)) { t.acabada = true; t.escribe("{\"truncada\":true}\n"); t.vuelca(); ajusta(); return; }
  if (!t.charla) { std::cout.flush(); fflush(stdout); }           // si alguien le contesta, vaciarla es cosa suya
  const long sal = std::max(0L, (long)lseek(1, 0, SEEK_CUR));

  // Se enseñan las estructuras de todas las funciones abiertas, y las variables sueltas
  // solo de la que está corriendo (más las globales, los punteros de main y lo que captura una lambda).
  static std::string cambia, mide, vuelven, quita, nuevas, red, alias, son, eran, val, fila;
  static std::unordered_map<const void*, std::string> vistas; static std::unordered_map<std::string, size_t> cual;
  for (std::string* s : {&cambia, &mide, &vuelven, &quita, &nuevas, &red, &alias, &son, &eran}) s->clear();
  vistas.clear(); cual.clear();
  const int arriba = (int)marcos().size();
  auto& V = vivas();
  amplia();
  static std::vector<size_t> orden; static std::unordered_set<const void*> mias, suyas;      // `mias`: los campos del objeto en cuyo método se está; `suyas`, los que ya se ven con otro nombre
  orden.resize(V.size()); std::iota(orden.begin(), orden.end(), size_t(0)); mias.clear(); suyas.clear();
  if (V.size() > guarda.fijas) {         // de fuera adentro: lo que se ve en main manda sobre lo que recibe una función
    auto fuera = [&](size_t a, size_t b) { return V[a].marco < V[b].marco; };
    std::stable_sort(orden.begin() + guarda.fijas, orden.end(), fuera);
    std::inplace_merge(orden.begin(), orden.begin() + guarda.fijas, orden.end(), fuera);
    for (size_t i = guarda.fijas; i < V.size(); ++i) if (V[i].de == ESTE && V[i].suelta && V[i].marco == arriba) mias.insert(V[i].p);
    if (!mias.empty()) for (const Viva& e : V) if (e.de != ESTE && e.suelta && !e.objeto && mias.count(e.p)) suyas.insert(e.p);
  }
  static std::map<std::string, std::string> aqui; aqui.clear();      // en esta llamada, a es base. Vacío: es la suya, como la a de { vector<int> a; }, dentro de void f(vector<int>& a)
  auto es = [&](const std::string& suyo, const std::string& visible) { aqui[suyo] = visible; };
  auto otro_nombre = [&](const std::string& visible, const Viva& e) {
    if (visible == e.nombre) return;
    if (arriba && (e.marco == arriba || marcos().back().coge(e.p))) {
      const size_t k = std::min(e.nombre.find('.'), e.nombre.size()), j = visible.size() - std::min(visible.size(), e.nombre.size() - k);
      if (j && !visible.compare(j, std::string::npos, e.nombre, k, std::string::npos)) es(e.nombre.substr(0, k), visible.substr(0, j));      // si this.t es bit.t, this es bit
      else if (e.de != ESTE) es(e.nombre, visible);
    }
    if (e.de == ESTE) return;
    if (t.dicha.insert(visible + "=" + e.nombre).second) { con_coma(alias); alias += '['; esc(alias, visible); alias += ','; esc(alias, e.nombre); alias += ']'; }
  };
  for (const size_t i : orden) {
    const Viva& e = V[i];
    if (e.objeto || (e.de == ESTE && e.suelta && (e.marco != arriba || suyas.count(e.p)))) continue;
    if (e.suelta) {
      const bool ptr = !strcmp(e.tipo, "ptr");
      bool tapada = !(e.marco == arriba || e.marco == 0 || (ptr && e.marco == 1) || mias.count(e.p) || (arriba && marcos().back().coge(e.p)));
      for (size_t j = i + 1; j < V.size() && !tapada; ++j)
        tapada = V[j].suelta && (V[j].marco == e.marco || V[j].marco == arriba) && V[j].nombre == e.nombre;
      const auto otra = e.punt && e.de == PARAMETRO ? vistas.find(e.punt->lee(e.p)) : vistas.end();
      for (size_t j = 0; j < V.size() && !tapada && !strcmp(e.tipo, "iter") && (otra == vistas.end() || otra->second == e.nombre); ++j)
        tapada = !V[j].suelta && V[j].nombre == e.nombre;                    // void f(int* a), con un array a: es el mismo, y ya se ve. Con f(b, a), no
      if (tapada) { if (ptr) { val.clear(); quedan = CELDAS; valor(e, val); } continue; }      // no se enseña, pero sus nodos sí
      if (e.punt && !e.punt->nodo && (e.de == PARAMETRO || !e.punt->casilla)) {      // ordena(int* a, int n), y se la llama con ordena(v, n): a es v
        if (auto it = vistas.find(e.punt->lee(e.p)); it != vistas.end()) { otro_nombre(it->second, e); continue; }
        if (e.punt->casilla) { val.clear(); quedan = CELDAS; if (valor(e, val) && principio) { otro_nombre(principio->nombre, e); continue; } }
      }
    } else if (auto [it, nueva] = vistas.emplace(e.datos, e.nombre); !nueva) {                      // la misma, pasada por referencia
      otro_nombre(it->second, e);
      continue;
    }
    if (arriba && e.marco == arriba && (aqui.count(e.nombre) || marcos().back().son.count(e.nombre))) es(e.nombre, "");
    cual[e.clave] = i;                   // si varias llamadas tienen una lista con el mismo nombre, la de la última
  }
  if (llamada && arriba && marcos().back().yo && marcos().back().campos && !aqui.count("this") && !marcos().back().son.count("this")) {      // d[1].une(a, b): el objeto no tiene nombre, pero está en una lista que sí
    std::string k; bool esta = false;
    for (const Viva& v : V) if (v.donde && !v.suelta && mira([&] { esta = v.donde(k, v.p, marcos().back().yo, *marcos().back().tipo, POS); }) && esta) { es("this", v.nombre + "[" + k + "]"); break; }
  }
  for (const auto& [suyo, visible] : aqui)      // y se vuelve a decir si cambia: auto& f = x > 0 ? suben : bajan;
    if (auto& antes = marcos().back().son[suyo]; antes != visible) { antes = visible; con_coma(son); esc(son, suyo); son += ':'; if (visible.empty()) son += "null"; else esc(son, visible); }
  static std::vector<const void*> ya_tienen; ya_tienen.clear();
  static std::vector<size_t> nacen; nacen.clear();             // las que se acaban de declarar y aún no valen nada
  bool algo = false;                     // ¿ha cambiado algo más?
  for (size_t i = 0; i < V.size(); ++i) {
    if (auto it = cual.find(V[i].clave); it == cual.end() || it->second != i) continue;
    const Viva e = V[i];
    val.clear(); quedan = CELDAS; largo = 0; letras = e.letras;
    if (const auto& m = pedidas(); !m.empty() && !e.suelta) if (auto q = m.find(e.nombre); q != m.end()) lejos = &q->second;
    const bool sale = valor(e, val);
    letras = 0; lejos = nullptr;
    if (!sale) { cual.erase(e.clave); continue; }
    if (!*e.tipo && !*e.clase && val == VZ_NADA)
      if (auto a = t.antes.find(e.clave); a == t.antes.end() || a->second.id != e.id) {
        if (e.huella == NADA) { con_coma(vuelven); esc(vuelven, e.clave); }
        con_coma(cambia); esc(cambia, e.clave); cambia += ":" VZ_NADA;
        nacen.push_back(i);
        continue;
      }
    auto [it, nueva] = t.antes.try_emplace(e.clave);
    const bool igual = !nueva && it->second.valor == val, misma = !nueva && it->second.id == e.id;
    it->second.id = e.id;
    if (igual && (misma || e.huella)) continue;
    const size_t huella = std::hash<std::string>{}(val) | 1;
    const bool quieto = !strcmp(e.tipo, "iter") && e.destino == destino;       // al meter algo en un set, los iteradores no se mueven, pero su posición sí
    const bool llega = llamada && i >= guarda.fijas;                           // los campos del objeto que recibe una función: ya estaban
    if (e.huella == huella || quieto || llega) { con_coma(vuelven); esc(vuelven, e.clave); }      // no ha cambiado: es que se vuelve a ver
    V[i].huella = huella; V[i].destino = destino;
    if (*e.clase && (e.de == ESTE || !t.estes.empty())) {      // un objeto recién construido: lo que en el constructor era this.x ahora se sabe que es g.x. En «P a[3]», a no es un campo: es la lista que empieza ahí
      auto otro = t.estes.find(e.p);
      if (otro != t.estes.end() && otro->second.nombre != e.nombre) {
        auto& [nombre, desde, hasta] = otro->second;
        const bool si = t.recien(hasta);
        if (si) { con_coma(eran); eran += '['; esc(eran, nombre); eran += ','; esc(eran, e.nombre); eran += ',' + std::to_string(desde) + ',' + std::to_string(hasta) + ']'; }
        if (si && e.de == ESTE) { nombre = e.nombre; hasta = t.pasos; }      // this.x es ahora this.a.x: el de fuera también se está construyendo
        else ya_tienen.push_back(e.p);
      }
    }
    it->second.valor = val; algo = true;
    con_coma(cambia); esc(cambia, e.clave); cambia += ':'; cambia += val;
    if (*e.tipo || *e.clase) {
      const size_t n = largo, m = ancho;
      if (n) { con_coma(mide); esc(mide, e.clave); mide += ':' + std::to_string(n); }
      fila.assign(e.clave).append("|").append(e.tipo).append("|").append(e.clase).append("|").append(std::to_string(n)).append("|").append(std::to_string(m));
      if (t.dicha.insert(fila).second) {
        con_coma(nuevas); esc(nuevas, e.clave); nuevas += ":["; esc(nuevas, e.tipo); nuevas += ','; esc(nuevas, e.clase);
        if (n) nuevas += ',' + std::to_string(n);
        if (n && m) nuevas += ',' + std::to_string(m);
        nuevas += ']';
      }
    }
  }
  for (const void* p : ya_tienen) t.estes.erase(p);
  // Al escribir un nodo pueden aparecer otros, así que se repite hasta que no haya nuevos.
  if (!nodos().empty() || !borrados().empty()) {
    static std::unordered_set<int> hechos; hechos.clear();
    for (size_t antes = 0; antes != nodos().size();) {
      antes = nodos().size();
      for (auto& [p, d] : nodos()) {
        if (!hechos.insert(d.id).second) continue;
        val = "{\"t\":"; esc(val, d.clase); val += ",\"c\":"; quedan = 400;
        if (!mira([&, p = p, fn = d.fn] { fn(val, p); })) continue;      // se queda como estaba
        val += '}';
        if (val != d.antes) { con_coma(red); red += '"' + std::to_string(d.id) + "\":"; red += val; d.antes = val; }
      }
    }
    for (int id : borrados()) { con_coma(red); red += '"' + std::to_string(id) + "\":null"; }
    borrados().clear();
  }
  if (!llamada && !algo && red.empty() && alias.empty() && son.empty() && sal == t.salida && !t.saltado.first) {          // nada nuevo: no hay paso. «int n;» a secas tampoco lo es: se cuenta con lo siguiente que pase
    if (!detras && t.abierto && t.abierto == marcos().size()) { t.abierto = 0; t.escribe("{\"sigue\":" + std::to_string(linea) + "}\n"); }
    if (!nacen.empty()) t.nacen.assign("{\"nacen\":{").append(cambia).append("}}\n");
    return;
  }
  t.nacen.clear();
  for (const size_t i : nacen) { V[i].huella = NADA; t.antes[V[i].clave] = {VZ_NADA, V[i].id}; }
  t.abierto = detras ? marcos().size() : 0;
  for (auto it = t.antes.begin(); it != t.antes.end();) {       // lo que deja de existir se cuenta con el siguiente cambio: solo, no merece un paso
    if (cual.count(it->first)) { ++it; continue; }
    con_coma(quita); esc(quita, it->first); it = t.antes.erase(it);
  }
  const long antes_sal = t.salida; t.salida = sal; ++t.pasos;
  for (const Viva& e : V) if (e.de == ESTE && *e.clase) if (auto it = cual.find(e.clave); it != cual.end() && &V[it->second] == &e) {
    auto [este, nuevo] = t.estes.try_emplace(e.p, Traza::Este{e.nombre, t.pasos, t.pasos});
    if (!nuevo) { if (este->second.hasta < t.pasos - 1 || este->second.nombre != e.nombre) este->second = {e.nombre, t.pasos, t.pasos}; else este->second.hasta = t.pasos; }
  }
  static std::string l; char b[80];
  snprintf(b, sizeof b, "{\"linea\":%d,\"nivel\":%d,\"salida\":%ld", linea, std::max(0, arriba - 1), sal); l = b;
  if (detras) l += ",\"detras\":1";
  if (t.saltado.first) { l += ",\"salta\":[" + std::to_string(t.saltado.first) + ',' + std::to_string(t.saltado.second) + ']'; t.saltado = {0, 0}; }
  else if (tras && (!cambia.empty() || !red.empty() || sal != antes_sal)) l += ",\"tras\":" + std::to_string(tras);
  decidido(l);
  if (!nuevas.empty()) l += ",\"nuevas\":{" + nuevas + "}";
  if (!alias.empty()) l += ",\"alias\":[" + alias + "]";
  if (!son.empty()) l += ",\"son\":{" + son + "}";
  if (!eran.empty()) l += ",\"eran\":[" + eran + "]";
  if (!cambia.empty()) l += ",\"cambia\":{" + cambia + "}";
  if (!mide.empty()) l += ",\"mide\":{" + mide + "}";
  if (!vuelven.empty()) l += ",\"vuelven\":[" + vuelven + "]";
  if (!quita.empty()) l += ",\"quita\":[" + quita + "]";
  if (!red.empty()) l += ",\"nodos\":{" + red + "}";
  if (llamada) { l += ",\"llamada\":"; l += llamada; }
  t.escribe(l += "}\n"); t.vuelca();      // según se da: si el programa destroza la memoria, en Windows no hay otra ocasión
}

// ── Llamadas a funciones ──────────────────────────────────────────────────────
static std::string llamada(const char* tipo, const std::string& texto, int ret = -1, const std::string& mas = "") {
  std::string o = "{\"tipo\":\""; o += tipo; o += "\",\"texto\":"; esc(o, texto);
  if (ret >= 0) o += ret ? ",\"ret\":true" : ",\"ret\":false";
  return o + mas + "}";
}
std::string recorta(const std::string& v) {      // lo que cabe en el texto de una llamada; un long long de los grandes llega entre comillas, para JavaScript, pero es un número
  if (v.size() > 17 && v[0] == '"' && v.find_first_not_of("0123456789", v[1] == '-' ? 2 : 1) == v.size() - 1) return v.substr(1, v.size() - 2);
  size_t k = v.size() <= 18 ? v.size() : 14;
  while (k < v.size() && k && ((unsigned char)v[k] & 0xC0) == 0x80) --k;
  return k < v.size() ? v.substr(0, k) + "…" : v;
}
std::string sin_nombres(const std::string& v) {      // {"x":3,"y":1} → {3,1}
  std::string o, abiertos;
  bool clave = false;                    // lo que viene es el nombre de un campo
  for (size_t i = 0; i < v.size(); ++i) {
    const size_t ini = i;
    if (v[i] == '"') while (++i < v.size() && v[i] != '"') if (v[i] == '\\') ++i;
    if (clave) { clave = false; ++i; continue; }        // y sus dos puntos
    o.append(v, ini, i + 1 - ini);
    if (v[ini] == '{' || v[ini] == '[') abiertos += v[ini];
    else if ((v[ini] == '}' || v[ini] == ']') && !abiertos.empty()) abiertos.pop_back();
    clave = (v[ini] == '{' && v[ini + 1] != '}') || (v[ini] == ',' && abiertos.back() == '{');
  }
  return recorta(o);
}
bool dentro_de_funcion() { return !deprisa && marcos().size() > 1 && !traza().acabada && !salta; }
void sale(int linea, const std::string& valor, int ret, const std::string& nodo) {
  Marco& m = marcos().back(); m.sale = true;
  std::string mas = ",\"valor\":";
  if (nodo.empty()) esc(mas, valor); else mas += nodo;
  const std::string s = llamada("sale", m.texto + (valor.rfind("→ ", 0) ? " → " : " ") + valor, ret, mas);
  paso(linea, s.c_str());
}
vz_frame::vz_frame(const char* n) : fin((const char*)__builtin_frame_address(1)), ligera(deprisa), vuelve(va) {
  ++hondo;
  if (ligera) { desde = INT_MIN; hasta = INT_MAX; return; }
  marcos().push_back({n}); args = vivas().size();
}
void vz_frame::vz_entra(int linea) {
  if (ligera || !dentro_de_funcion()) return;
  std::string x = std::string(marcos().back().nombre) + '(', v, nombres, objeto, campos;
  auto cierra = [&] { if (campos.find_first_not_of("…,") != std::string::npos) x += "={" + campos + '}'; objeto.clear(); campos.clear(); };
  for (size_t i = args; i < vivas().size(); ++i) {
    vivas()[i].de = PARAMETRO;
    const Viva e = vivas()[i];
    con_coma(nombres); esc(nombres, e.nombre);
    if (x.size() + campos.size() >= 90) continue;
    v.clear(); quedan = 12;
    if (const size_t punto = e.nombre.find('.'); punto != std::string::npos) {      // un struct llega campo a campo: a={3, 1}
      if (e.nombre.compare(0, punto, objeto) || objeto.empty()) { cierra(); if (i > args) x += ", "; objeto = e.nombre.substr(0, punto); x += objeto; }
      con_coma(campos);
      if (e.suelta && strcmp(e.tipo, "iter") && strcmp(e.tipo, "ptr") && valor(e, v)) campos += recorta(v); else campos += "…";
      continue;
    }
    cierra();
    if (i > args) x += ", ";
    x += e.nombre;
    if (!e.suelta) continue;
    if (!strcmp(e.tipo, "iter")) continue;
    if (!strcmp(e.tipo, "ptr")) { const void* q; memcpy(&q, e.p, sizeof q); if (!q) x += "=nullptr"; }
    else if (valor(e, v)) { x += '='; x += recorta(v); }
  }
  cierra();
  marcos().back().texto = x + ')';
  const std::string s = llamada("entra", x + ')', -1, nombres.empty() ? "" : ",\"args\":[" + nombres + "]");
  paso(linea, s.c_str());
}
void vz_frame::es_de(const void* yo, void (*campos)(const std::string&, const void*), Escribe nodo, const std::type_info& tipo) { if (ligera) return; Marco& m = marcos().back(); m.yo = yo; m.campos = campos; m.nodo = nodo; m.tipo = &tipo; }
void vz_frame::usa(const void* p, size_t n) { if (!ligera) marcos().back().usa.emplace_back((const char*)p, n); }
void vz_frame::vz_sale() {
  if (ligera) return;
  Marco& m = marcos().back();
  decide(m, false);
  if (m.sale || m.texto.empty() || !dentro_de_funcion() || std::uncaught_exceptions()) return;
  m.sale = true;
  const std::string s = llamada("sale", m.texto);
  paso(va, s.c_str());
}
vz_frame::~vz_frame() {
  vz_sale();
  if (size_t n = bucles().size(); n && !dentro && bucles()[n - 1].marco >= hondo) {      // un return desde dentro de un bucle
    while (n && bucles()[n - 1].marco >= hondo) --n;
    cierra(n, true);
  }
  --hondo;
  va = vuelve;                           // lo que falle ahora es de la línea que llamaba
  if (ligera) { if (salta && bucles()[salta - 1].marco == hondo) ajusta(); return; }
  marcos().pop_back();
  if (!nodos().empty()) olvida(fin - (8 << 20), fin, false);       // nodos que vivían en la pila de lo ya terminado
}

}  // namespace __viz

void* __viz_malloc(size_t n) noexcept { void* p = malloc(n); if (p) { memset(p, 0xAA, std::min(n, __viz::RELLENA)); __viz::vz_reserva(p, n, false, true); } return p; }
void* __viz_calloc(size_t n, size_t tam) noexcept { void* p = calloc(n, tam); if (p) __viz::vz_reserva(p, n * tam, false, true); return p; }
void* __viz_realloc(void* p, size_t n) noexcept { __viz::vz_libera(p); void* q = realloc(p, n); if (q) __viz::vz_reserva(q, n, false, true); return q; }
void __viz_free(void* p) noexcept { __viz::vz_libera(p); __viz::suelta(p); }

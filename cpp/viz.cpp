// viz.cpp — la parte del trazador que no depende de los tipos del programa. Se compila una vez.
#include "viz.hpp"
#include <csignal>
#include <fcntl.h>
#include <sys/resource.h>
#include <sys/time.h>
#include <sys/ucontext.h>                // no <ucontext.h>: en macOS pide _XOPEN_SOURCE
#include <unistd.h>
#ifdef __APPLE__
#include <malloc/malloc.h>
static size_t cabe(void* p) { return malloc_size(p); }
#else
#include <malloc.h>
static size_t cabe(void* p) { return malloc_usable_size(p); }
#endif

// El producto de __int128 que avisa si se pasa. La pide el compilador, y en Linux con ARM no la trae nadie.
extern "C" __attribute__((weak)) __int128 __muloti4(__int128 a, __int128 b, int* pasa) {
  const __int128 r = (__int128)((unsigned __int128)a * (unsigned __int128)b);
  *pasa = a == -1 ? r == b && b != 0 : a != 0 && r / a != b;
  return r;
}

namespace __viz {

constexpr int NODOS = 200;               // nodos con punteros que se siguen
int quedan = CELDAS;
size_t largo = 0;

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
bool legible(const void* p, size_t n) {  // ¿se puede leer? write() falla con EFAULT en vez de romper el programa
  static int fd[2] = {-1, -1};
  if (fd[0] < 0) { if (pipe(fd)) return false; fcntl(fd[0], F_SETFL, O_NONBLOCK); fcntl(fd[1], F_SETFL, O_NONBLOCK); }
  char c;
  for (const char* q : {(const char*)p, (const char*)p + n - 1})
    if (write(fd[1], q, 1) != 1 || read(fd[0], &c, 1) != 1) return false;
  return true;
}
// Los arrays de los concursos se declaran enormes: su cola, toda igual, se guarda una sola vez.
void cola_repetida(std::string& o, const std::vector<size_t>& marcas, size_t base, size_t n) {
  auto trozo = [&](size_t i) { const size_t a = marcas[base + i], b = i + 1 < n ? marcas[base + i + 1] - 1 : o.size(); return std::string_view(o).substr(a, b - a); };
  const std::string cola(trozo(n - 1));
  size_t k = n;
  while (k > 1 && trozo(k - 2) == cola) --k;
  if (k < n) o.resize(marcas[base + k] - 1);
}

// ── Variables vivas y funciones abiertas ──────────────────────────────────────
// Estos registros no se destruyen nunca: el programa aún puede liberar memoria al salir.
struct Viva { std::string nombre; const void* p; Escribe fn; const char *tipo, *clase; int marco; };
static std::vector<Viva>& vivas() { static auto& v = *new std::vector<Viva>; return v; }
struct Marco { const char* nombre; bool sale; std::string texto; };
static std::vector<Marco>& marcos() { static auto& v = *new std::vector<Marco>; return v; }
static bool suelta(const char* t) { return !*t || !strcmp(t, "str") || !strcmp(t, "ptr"); }

void registra(const std::string& nombre, const void* p, Escribe fn, const char* tipo, const char* clase) {
  vivas().push_back({nombre, p, fn, tipo, clase, (int)marcos().size()});
}
size_t cuantas() { return vivas().size(); }
void quita_desde(size_t marca) { vivas().erase(vivas().begin() + marca, vivas().end()); }

// ── Nodos con punteros ────────────────────────────────────────────────────────
// Un nodo que se ha visto se sigue enseñando mientras exista, aunque un momento nadie lo apunte.
struct Nodo { int id; void (*fn)(std::string&, const void*); const char* clase; std::string antes; };
static std::map<const void*, Nodo>& nodos() { static auto& m = *new std::map<const void*, Nodo>; return m; }
static std::vector<int>& borrados() { static auto& v = *new std::vector<int>; return v; }
static std::set<const void*>& libres() { static auto& v = *new std::set<const void*>; return v; }
// Estos registros también piden y liberan memoria: mientras se tocan, no hay que escucharse a uno mismo.
static bool interno = false;
struct Interno { const bool antes = interno; Interno() { interno = true; } ~Interno() { interno = antes; } };

bool nodo(std::string& o, const void* p, size_t tam, size_t alinea, void (*fn)(std::string&, const void*), const char* clase) {
  static int sig = 0;
  const Interno _;
  if (!p) { o += "null"; return true; }
  if (sin_iniciar(&p, sizeof p, 'p') || (uintptr_t)p % alinea || !legible(p, tam)) { o += VZ_NADA; return true; }
  if (libres().count(p)) { o += "\"memoria liberada\""; return true; }
  auto it = nodos().find(p);
  if (it == nodos().end()) {
    if ((int)nodos().size() >= NODOS) { o += "\"…\""; return true; }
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
void vz_libera(void* p) noexcept {       // operator delete
  if (p && !interno && !nodos().empty()) olvida(p, (char*)p + cabe(p), true);
}
void vz_reserva(void* p) noexcept {      // operator new
  if (interno) return;
  const Interno _;
  if (auto& l = libres(); !l.empty()) l.erase(l.lower_bound(p), l.lower_bound((char*)p + cabe(p)));
}

// ── La traza: un objeto JSON por línea ────────────────────────────────────────
// El búfer es propio para que una señal lo pueda volcar en cualquier momento sin bloquearse.
struct Traza {
  int fd = -1, pasos = 0, max = 1500, linea = 0;
  size_t total = 0, cap = 1 << 22; volatile size_t n = 0; char* buf;
  volatile sig_atomic_t cortar = 0; bool acabada = false; long salida = 0;
  std::unordered_map<std::string, std::string> antes; std::unordered_set<std::string> dicha;
  Traza();
  static void alarma(long ms) { itimerval it{}; it.it_value.tv_sec = ms / 1000; it.it_value.tv_usec = ms % 1000 * 1000; setitimer(ITIMER_REAL, &it, nullptr); }
  void a_disco(const char* s, size_t t) { while (t) { ssize_t w = write(fd, s, t); if (w <= 0) return; s += w; t -= w; } }
  void vuelca() { a_disco(buf, n); n = 0; }
  void escribe(const std::string& s) {
    total += s.size();
    if (n + s.size() > cap) vuelca();
    if (s.size() > cap) return a_disco(s.data(), s.size());
    memcpy(buf + n, s.data(), s.size()); n = n + s.size();
  }
  [[noreturn]] void muere(const char* que) {
    char b[96]; const int k = snprintf(b, sizeof b, "{\"error\":\"%s\",\"linea\":%d}\n", que, linea);
    vuelca(); a_disco(b, k);
    static bool ya = false;              // la salida que el programa tenía pendiente, si se deja
    if (!ya) { ya = true; alarma(150); std::cout.flush(); fflush(stdout); }
    _exit(100);
  }
};
static Traza& traza() { static Traza& t = *new Traza; static const int fin = atexit([] { traza().vuelca(); }); (void)fin; return t; }

// Las comprobaciones del compilador (-fsanitize-trap) paran el programa con una instrucción
// que lleva dentro el motivo: desbordamiento, índice fuera de un array, falta un return…
static const char* motivo(const void* pc) {
  int k = -1;
  if (pc && legible(pc, 5)) {
    const unsigned char* i = (const unsigned char*)pc; (void)i;
#if defined(__x86_64__)
    if (i[0] == 0x67 && i[1] == 0x0f && i[2] == 0xb9) k = i[4];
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
static const char* sin_tiempo() { return marcos().size() > 20000 ? "honda" : "timeout"; }      // una recursión sin fin tarda en llenar la pila
static void senal(int s, siginfo_t* si, void* ctx) {
  static volatile sig_atomic_t veces = 0; (void)ctx;
  if (s == SIGALRM && !veces) { veces = 1; traza().cortar = 1; Traza::alarma(60); return; }     // primero, por las buenas
  const char* que = "abort";
  if (s == SIGALRM) que = sin_tiempo();
  else if (s == SIGXFSZ) que = "output";
  else if (s == SIGFPE) que = "fpe";
  else if (s == SIGSEGV || s == SIGBUS) que = marcos().size() > 2000 ? "pila" : (uintptr_t)si->si_addr < 65536 ? "nulo" : "segfault";
  else if (s == SIGILL || s == SIGTRAP) {
    const void* pc = si->si_addr;
#if defined(__APPLE__) && defined(__aarch64__)
    pc = (const void*)((ucontext_t*)ctx)->uc_mcontext->__ss.__pc;
#endif
    que = motivo(pc);
  }
  traza().muere(que);
}
Traza::Traza() : buf((char*)malloc(cap)) {
  const char* p = getenv("VIZ_OUT");
  fd = open(p ? p : "/dev/null", O_WRONLY | O_CREAT | O_TRUNC, 0644);
  if (const char* m = getenv("VIZ_MAX")) max = atoi(m);
  static char alt[1 << 16]; stack_t ss{}; ss.ss_sp = alt; ss.ss_size = sizeof alt; sigaltstack(&ss, nullptr);
  struct sigaction sa{}; sa.sa_sigaction = senal; sa.sa_flags = SA_ONSTACK | SA_NODEFER | SA_SIGINFO;
  for (int s : {SIGSEGV, SIGABRT, SIGFPE, SIGALRM, SIGBUS, SIGXFSZ, SIGILL, SIGTRAP}) sigaction(s, &sa, nullptr);
  struct rlimit rl{64u << 20, 64u << 20}; setrlimit(RLIMIT_FSIZE, &rl);            // imprimir sin parar
  if (const char* t = getenv("VIZ_TIMEOUT_MS")) alarma(atol(t));
}

static void con_coma(std::string& o) { if (!o.empty()) o += ','; }

void paso(int linea, const char* llamada) {
  Traza& t = traza();
  static bool dentro = false;            // copiar un valor puede ejecutar código del usuario, que también lleva sondas
  if (dentro) return;
  struct Guarda { Interno i; Guarda() { dentro = true; } ~Guarda() { dentro = false; } } guarda;
  t.linea = linea;
  if (t.cortar) t.muere(sin_tiempo());
  if (t.acabada) return;
  if (t.pasos >= t.max || t.total > (32u << 20)) { t.acabada = true; t.escribe("{\"truncada\":true}\n"); t.vuelca(); return; }
  std::cout.flush(); fflush(stdout);
  const long sal = std::max(0L, (long)lseek(1, 0, SEEK_CUR));

  // Se enseñan las estructuras de todas las funciones abiertas, y las variables sueltas
  // solo de la que está corriendo (más las globales y los punteros de main).
  static std::string cambia, quita, nuevas, red, alias, val, fila; cambia.clear(); quita.clear(); nuevas.clear(); red.clear();
  static std::unordered_map<const void*, std::string> vistas; static std::unordered_set<std::string> nombres; vistas.clear(); nombres.clear(); alias.clear();
  const int arriba = (int)marcos().size();
  auto& V = vivas();
  for (size_t i = 0; i < V.size(); ++i) {
    const Viva e = V[i];
    if (suelta(e.tipo)) {
      const bool ptr = !strcmp(e.tipo, "ptr");
      bool tapada = !(e.marco == arriba || e.marco == 0 || (ptr && e.marco == 1));
      for (size_t j = i + 1; j < V.size() && !tapada; ++j)
        tapada = suelta(V[j].tipo) && (V[j].marco == e.marco || V[j].marco == arriba) && V[j].nombre == e.nombre;
      if (tapada) { if (ptr) { val.clear(); quedan = CELDAS; e.fn(val, e.p); } continue; }      // no se enseña, pero sus nodos sí
    } else if (auto [it, nueva] = vistas.emplace(e.p, e.nombre); !nueva) {                      // la misma, pasada por referencia
      if (it->second != e.nombre && t.dicha.insert(it->second + "=" + e.nombre).second) { con_coma(alias); alias += '['; esc(alias, it->second); alias += ','; esc(alias, e.nombre); alias += ']'; }
      continue;
    }
    if (!nombres.insert(e.nombre).second) continue;
    val.clear(); quedan = CELDAS; largo = 0;
    if (!e.fn(val, e.p)) { nombres.erase(e.nombre); continue; }
    auto [it, nueva] = t.antes.try_emplace(e.nombre);
    if (!nueva && it->second == val) continue;
    it->second = val;
    con_coma(cambia); esc(cambia, e.nombre); cambia += ':'; cambia += val;
    if (*e.tipo || *e.clase) {
      const size_t n = largo;
      fila.assign(e.nombre).append("|").append(e.tipo).append("|").append(e.clase).append("|").append(std::to_string(n));
      if (t.dicha.insert(fila).second) {
        con_coma(nuevas); esc(nuevas, e.nombre); nuevas += ":["; esc(nuevas, e.tipo); nuevas += ','; esc(nuevas, e.clase);
        if (n) nuevas += ',' + std::to_string(n);
        nuevas += ']';
      }
    }
  }
  for (auto it = t.antes.begin(); it != t.antes.end();) {
    if (nombres.count(it->first)) { ++it; continue; }
    con_coma(quita); esc(quita, it->first); it = t.antes.erase(it);
  }
  // Al escribir un nodo pueden aparecer otros, así que se repite hasta que no haya nuevos.
  if (!nodos().empty() || !borrados().empty()) {
    static std::unordered_set<int> hechos; hechos.clear();
    for (size_t antes = 0; antes != nodos().size();) {
      antes = nodos().size();
      for (auto& [p, d] : nodos()) {
        if (!hechos.insert(d.id).second) continue;
        val = "{\"t\":"; esc(val, d.clase); val += ",\"c\":"; quedan = 400; d.fn(val, p); val += '}';
        if (val != d.antes) { con_coma(red); red += '"' + std::to_string(d.id) + "\":"; red += val; d.antes = val; }
      }
    }
    for (int id : borrados()) { con_coma(red); red += '"' + std::to_string(id) + "\":null"; }
    borrados().clear();
  }
  if (!llamada && cambia.empty() && quita.empty() && red.empty() && alias.empty() && sal == t.salida) return;    // nada nuevo: no hay paso
  t.salida = sal; ++t.pasos;
  static std::string l; char b[80];
  snprintf(b, sizeof b, "{\"linea\":%d,\"nivel\":%d,\"salida\":%ld", linea, std::max(0, arriba - 1), sal); l = b;
  if (!nuevas.empty()) l += ",\"nuevas\":{" + nuevas + "}";
  if (!alias.empty()) l += ",\"alias\":[" + alias + "]";
  if (!cambia.empty()) l += ",\"cambia\":{" + cambia + "}";
  if (!quita.empty()) l += ",\"quita\":[" + quita + "]";
  if (!red.empty()) l += ",\"nodos\":{" + red + "}";
  if (llamada) { l += ",\"llamada\":"; l += llamada; }
  t.escribe(l += "}\n");
}

// ── Llamadas a funciones ──────────────────────────────────────────────────────
static std::string llamada(const char* tipo, const std::string& texto, int ret) {
  std::string o = "{\"tipo\":\""; o += tipo; o += "\",\"texto\":"; esc(o, texto);
  if (ret >= 0) o += ret ? ",\"ret\":true" : ",\"ret\":false";
  return o + "}";
}
bool dentro_de_funcion() { return marcos().size() > 1 && !traza().acabada; }
void sale(int linea, const std::string& valor, int ret) {
  Marco& m = marcos().back(); m.sale = true;
  const std::string s = llamada("sale", m.texto + " → " + valor, ret);
  paso(linea, s.c_str());
}
vz_frame::vz_frame(const char* n) : fin((const char*)__builtin_frame_address(1)) { marcos().push_back({n, false, ""}); args = vivas().size(); }
void vz_frame::vz_entra(int linea) {
  if (!dentro_de_funcion()) return;
  std::string x = std::string(marcos().back().nombre) + '(', v;
  bool primero = true;
  for (size_t i = args; i < vivas().size() && x.size() < 60; ++i) {
    const Viva e = vivas()[i];
    if (!primero) x += ", ";
    primero = false; x += e.nombre;
    if (!suelta(e.tipo)) continue;
    v.clear(); quedan = 12;
    if (!strcmp(e.tipo, "ptr")) { const void* q; memcpy(&q, e.p, sizeof q); if (!q) x += "=nullptr"; }
    else if (e.fn(v, e.p)) { x += '='; x += v.size() <= 18 ? v : v.substr(0, 14) + "…"; }
  }
  marcos().back().texto = x + ')';
  const std::string s = llamada("entra", x + ')', -1);
  paso(linea, s.c_str());
}
vz_frame::~vz_frame() {
  const Marco m = marcos().back();
  if (!m.sale && !m.texto.empty() && dentro_de_funcion() && !std::uncaught_exceptions()) { const std::string s = llamada("sale", m.texto, -1); paso(traza().linea, s.c_str()); }
  marcos().pop_back();
  if (!nodos().empty()) olvida(fin - (8 << 20), fin, false);       // nodos que vivían en la pila de lo ya terminado
}

}  // namespace __viz

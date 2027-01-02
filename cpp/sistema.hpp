// sistema.hpp — lo que cada sistema hace a su manera: leer memoria que quizá no se puede, una alarma, por qué se rompe el programa y cuánto ha escrito.
// Solo lo usa viz.cpp, que pone las dos funciones a las que se llama desde aquí: suena, si salta la alarma, y se_rompe.
#pragma once
#include <csignal>
#include <ctime>
#include <fcntl.h>

namespace __viz {

constexpr long LLENA = 64 << 20;         // bytes que puede escribir el programa: más es que imprime sin parar
enum Rotura { ABORTA, CUENTA, PILA, AJENA, TRAMPA, ESCRIBE };        // CUENTA: una división entre 0. AJENA: memoria que no es suya
static void suena(bool parado);          // `parado`: ¿estaba esperando algo de la entrada?
static void se_rompe(Rotura que, const void* donde);                 // `donde`: la memoria a la que iba o, en una TRAMPA, la instrucción
// Para leer algo que quizá no se puede: template <class F> bool a_salvo(F lee). Si se rompe, da false, y el programa sigue como si nada.
static volatile std::sig_atomic_t red = 0;                           // 1 mientras se lee así, y 2 si se ha roto

}  // namespace __viz

#ifndef _WIN32
// ── Linux y Mac ───────────────────────────────────────────────────────────────
#include <setjmp.h>
#include <sys/resource.h>
#include <sys/time.h>
#include <sys/ucontext.h>                // no <ucontext.h>: en macOS pide _XOPEN_SOURCE
#include <unistd.h>
#ifdef __APPLE__
#include <malloc/malloc.h>
#else
#include <malloc.h>
#endif
#define O_BINARY 0

namespace __viz {

#ifdef __APPLE__
static size_t cabe(void* p) { return malloc_size(p); }
#else
static size_t cabe(void* p) { return malloc_usable_size(p); }
#endif
static void suelta(void* p) { free(p); }              // y rellena con 0x55: ver Motor.ejecutar
[[noreturn]] static void se_va(int codigo) { _exit(codigo); }
static void al_archivo(int fd, const char* s, size_t t) { while (t) { const ssize_t w = write(fd, s, t); if (w <= 0) return; s += w; t -= w; } }
static double segundos(clockid_t de) { timespec t; clock_gettime(de, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
static double reloj() { return segundos(CLOCK_MONOTONIC); }
static double trabajado() { return segundos(CLOCK_PROCESS_CPUTIME_ID); }      // lo que ha usado el procesador

static void alarma(long ms) { itimerval it{}; it.it_value.tv_sec = ms / 1000; it.it_value.tv_usec = ms % 1000 * 1000; setitimer(ITIMER_REAL, &it, nullptr); }
// ¿Estaba dentro de una llamada al sistema, como read? Si es así, la señal lo ha pillado en la instrucción que la hace, o justo detrás.
static bool estaba_en_read(void* ctx) {
  const unsigned char* pc = nullptr; (void)ctx;
#if defined(__APPLE__) && defined(__aarch64__)
  pc = (const unsigned char*)((ucontext_t*)ctx)->uc_mcontext->__ss.__pc;
#elif defined(__APPLE__) && defined(__x86_64__)
  pc = (const unsigned char*)((ucontext_t*)ctx)->uc_mcontext->__ss.__rip;
#elif defined(__linux__) && defined(__x86_64__)
  pc = (const unsigned char*)((ucontext_t*)ctx)->uc_mcontext.gregs[REG_RIP];
#elif defined(__linux__) && defined(__aarch64__)
  pc = (const unsigned char*)((ucontext_t*)ctx)->uc_mcontext.pc;
#endif
  if (!pc) return true;                                 // no se sabe
#if defined(__x86_64__)
  return (pc[0] == 0x0f && pc[1] == 0x05) || (pc[-2] == 0x0f && pc[-1] == 0x05);
#else
  uint32_t i[2]; memcpy(i, pc - 4, sizeof i);
  return (i[0] & 0xffe0001f) == 0xd4000001 || (i[1] & 0xffe0001f) == 0xd4000001;
#endif
}
static sigjmp_buf vuelta_atras;
template <class F> static bool a_salvo(F lee) {
  const auto habia = red;                // puede ir una dentro de otra
  sigjmp_buf la_otra; if (habia) memcpy(&la_otra, &vuelta_atras, sizeof la_otra);
  red = 1;
  if (!sigsetjmp(vuelta_atras, 0)) lee();
  const bool bien = red == 1;
  if (habia) memcpy(&vuelta_atras, &la_otra, sizeof la_otra);
  red = habia;
  return bien;
}
static void senal(int s, siginfo_t* si, void* ctx) {
  const void* donde = si->si_addr; (void)ctx;
#if defined(__APPLE__) && defined(__aarch64__)
  if (s == SIGILL || s == SIGTRAP) donde = (const void*)((ucontext_t*)ctx)->uc_mcontext->__ss.__pc;
#endif
  if (s == SIGALRM) return suena(estaba_en_read(ctx));
  if (red == 1 && (s == SIGSEGV || s == SIGBUS)) { red = 2; siglongjmp(vuelta_atras, 1); }
  se_rompe(s == SIGXFSZ ? ESCRIBE : s == SIGFPE ? CUENTA : s == SIGSEGV || s == SIGBUS ? AJENA : s == SIGILL || s == SIGTRAP ? TRAMPA : ABORTA, donde);
}
static void vigila() {
  static char alt[1 << 16]; stack_t ss{}; ss.ss_sp = alt; ss.ss_size = sizeof alt; sigaltstack(&ss, nullptr);
  struct sigaction sa{}; sa.sa_sigaction = senal; sa.sa_flags = SA_ONSTACK | SA_NODEFER | SA_SIGINFO;
  for (int s : {SIGSEGV, SIGABRT, SIGFPE, SIGALRM, SIGBUS, SIGXFSZ, SIGILL, SIGTRAP}) sigaction(s, &sa, nullptr);
  struct rlimit rl{LLENA, LLENA}; setrlimit(RLIMIT_FSIZE, &rl);
}

}  // namespace __viz

#else
// ── Windows ───────────────────────────────────────────────────────────────────
// No hay señales ni alarmas. Las roturas llegan como excepciones del sistema, y de la hora se encarga un hilo, que también mira cuánto ha
// escrito el programa y si desde fuera le piden que lo deje: VIZ_AVISA es un archivo que aparece (ver charla.py).
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <io.h>
#include <malloc.h>

namespace __viz {

static size_t cabe(void* p) { return _msize(p); }
static void suelta(void* p) { if (p) memset(p, 0x55, std::min(cabe(p), size_t(4096))); free(p); }
[[noreturn]] static void se_va(int codigo) { TerminateProcess(GetCurrentProcess(), codigo); for (;;) Sleep(1000); }
// write() mira una tabla que se ha pedido con new: si el programa la ha destrozado, esto sigue funcionando.
static void al_archivo(int fd, const char* s, size_t t) { static const HANDLE a = (HANDLE)_get_osfhandle(fd); for (DWORD w; t && WriteFile(a, s, (DWORD)t, &w, nullptr) && w; s += w, t -= w); }
static double reloj() { return GetTickCount64() * 1e-3; }
static double trabajado() {
  FILETIME a, b, c, d; GetProcessTimes(GetCurrentProcess(), &a, &b, &c, &d);
  auto s = [](const FILETIME& t) { return (((unsigned long long)t.dwHighDateTime << 32) + t.dwLowDateTime) * 1e-7; };
  return s(c) + s(d);
}

static HANDLE programa;                  // su hilo
static volatile LONG64 a_las = 0;        // cuándo toca la alarma
static volatile bool sonando = false;
static const char* de_fuera = nullptr;   // el archivo con el que se le pide que lo deje. Al hacerlo, se borra: así se sabe que se ha enterado
static void alarma(long ms) { a_las = LONG64(GetTickCount64()) + ms; }
static DWORD WINAPI avisa(void* llena) { // con el programa quieto, que no siga por su cuenta mientras se mira cómo está
  SuspendThread(programa);
  alarma(400);                           // por si se queda esperando algo que tiene él: ver guardia
  if (llena) se_rompe(ESCRIBE, nullptr); else suena(true);
  ResumeThread(programa);
  if (de_fuera) DeleteFileA(de_fuera);
  sonando = false;
  return 0;
}
static DWORD WINAPI guardia(void*) {
  const HANDLE sale = GetStdHandle(STD_OUTPUT_HANDLE);
  for (bool pedido = false;; Sleep(3)) {
    if (de_fuera && !pedido && GetFileAttributesA(de_fuera) != INVALID_FILE_ATTRIBUTES) { pedido = true; alarma(0); }
    LARGE_INTEGER n{};
    const bool llena = GetFileType(sale) == FILE_TYPE_DISK && GetFileSizeEx(sale, &n) && n.QuadPart > LLENA, toca = a_las && LONG64(GetTickCount64()) >= a_las;
    if (!llena && !toca) continue;
    if (sonando) { if (toca) se_va(100); continue; }
    a_las = 0; sonando = true;
    CloseHandle(CreateThread(nullptr, 0, avisa, llena ? &n : nullptr, 0, nullptr));
    if (llena) Sleep(200);
  }
}
static CONTEXT vuelta_atras;
template <class F> static bool a_salvo(F lee) {
  const auto habia = red;                // puede ir una dentro de otra
  CONTEXT la_otra; if (habia) la_otra = vuelta_atras;
  red = 1;
  RtlCaptureContext(&vuelta_atras);      // si se rompe, vuelve aquí
  if (red == 1) lee();
  const bool bien = red == 1;
  if (habia) vuelta_atras = la_otra;
  red = habia;
  return bien;
}
static LONG CALLBACK excepcion(EXCEPTION_POINTERS* e) {
  const EXCEPTION_RECORD& r = *e->ExceptionRecord;
  if (red == 1 && r.ExceptionCode == EXCEPTION_ACCESS_VIOLATION) { red = 2; *e->ContextRecord = vuelta_atras; return EXCEPTION_CONTINUE_EXECUTION; }
  switch (r.ExceptionCode) {
    case EXCEPTION_ACCESS_VIOLATION: se_rompe(AJENA, (const void*)r.ExceptionInformation[1]); break;
    case EXCEPTION_STACK_OVERFLOW: se_rompe(PILA, nullptr); break;
    case EXCEPTION_INT_DIVIDE_BY_ZERO: case EXCEPTION_INT_OVERFLOW: se_rompe(CUENTA, nullptr); break;
    case EXCEPTION_ILLEGAL_INSTRUCTION: case EXCEPTION_BREAKPOINT: se_rompe(TRAMPA, r.ExceptionAddress); break;
  }
  return EXCEPTION_CONTINUE_SEARCH;      // las de C++, por ejemplo
}
static void vigila() {
  de_fuera = getenv("VIZ_AVISA");
  DuplicateHandle(GetCurrentProcess(), GetCurrentThread(), GetCurrentProcess(), &programa, 0, FALSE, DUPLICATE_SAME_ACCESS);
  ULONG queda = 1 << 16; SetThreadStackGuarantee(&queda);              // para poder contarlo cuando se llena la pila
  AddVectoredExceptionHandler(1, excepcion);
  signal(SIGABRT, [](int) { se_rompe(ABORTA, nullptr); });
  CloseHandle(CreateThread(nullptr, 0, guardia, nullptr, 0, nullptr));
}
// Sin esto, cada \n se escribe como dos bytes, y las cuentas de por dónde va la salida no salen.
static const bool tal_cual = (_setmode(0, _O_BINARY), _setmode(1, _O_BINARY), true);

}  // namespace __viz
#endif

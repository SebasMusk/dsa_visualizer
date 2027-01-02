"""Problemas interactivos: el programa pregunta y un juez le contesta. Ver charla.py"""
import sys
import threading
import time
import unittest
from unittest import mock

from charla import JuezMal
from contribuir import Ficha, comprueba, escribe, lee
from cpp import falta
from instrumentor import CodeInstrumentor
from tracker import StateTracker
from traza import primer_fallo, prueba, trazar

JUEZ = '''escondido = int(entrada)
for _ in range(12):
    que, x = input().split()
    if que == "!":
        assert int(x) == escondido, "no era ese número"
        break
    print("YES" if escondido > int(x) else "NO")
else:
    assert False, "demasiadas preguntas"
'''
PYTHON = '''lo, hi = 1, 100
while lo < hi:
    m = (lo + hi) // 2
    print("?", m)
    if input() == "YES":
        lo = m + 1
    else:
        hi = m
print("!", lo)
'''
CPP = '''#include <bits/stdc++.h>
using namespace std;

int main() {
    int lo = 1, hi = 100;
    while (lo < hi) {
        int m = (lo + hi) / 2;
        cout << "? " << m << endl;
        string r;
        cin >> r;
        if (r == "YES") lo = m + 1;
        else hi = m;
    }
    cout << "! " << lo << endl;
}
'''


class _Situaciones:
    """Lo que puede pasar, en los dos lenguajes. `cambios`: qué hay que cambiarle al programa que lo hace bien."""

    def cambia(self, *cambios):
        codigo = self.CODIGO
        for a, b in cambios:
            self.assertIn(a, codigo)
            codigo = codigo.replace(a, b)
        return codigo

    def queda(self, *cambios, entrada="37\n", juez=JUEZ):
        """(qué le parece al juez, qué error hay, la traza)"""
        t = trazar(self.LENGUAJE, self.cambia(*cambios), entrada, juez=juez, limite=2.0)
        self.assertTrue(t["pasos"][-1]["fin"])
        self.assertEqual(t["pasos"][-1].get("error"), t["error"] and t["error"]["mensaje"])
        return t["juez"]["mal"], t["error"], t

    def test_bien(self):
        mal, error, t = self.queda()
        self.assertEqual((mal, error), (None, None))
        self.assertEqual(t["salida"], "? 50\n? 25\n? 38\n? 32\n? 35\n? 37\n? 36\n! 37\n")
        self.assertEqual(t["juez"]["dice"][:3], [[5, "NO\n"], [10, "YES\n"], [15, "NO\n"]])      # cuánto llevaba escrito, y qué le dice

    def test_con_varias_entradas(self):
        self.queda()                                         # en C++, lo deja compilado
        for r, n in zip(prueba(self.LENGUAJE, self.CODIGO, ["1\n", "64\n", "100\n"], 2.0, JUEZ), (1, 64, 100)):
            self.assertEqual((r["error"], r["juez"]["mal"]), (None, None))
            self.assertTrue(r["salida"].endswith(f"! {n}\n"))
        self.assertIsNone(primer_fallo(self.LENGUAJE, self.CODIGO, [("1\n", None), ("50\n", None)], juez=JUEZ))
        falla = primer_fallo(self.LENGUAJE, self.cambia(("m + 1", "m")), [("1\n", None), ("50\n", None)], juez=JUEZ)
        self.assertEqual((falla["entrada"], falla["juez"]["mal"]), ("50\n", "demasiadas preguntas"))

    def test_mal(self):
        mal, error, t = self.queda((self.FINAL, self.FINAL.replace("lo", "lo + 1")))
        self.assertEqual((mal, error), ("no era ese número", None))

    def test_demasiadas_preguntas(self):
        mal, error, t = self.queda(("lo = m + 1", "lo += 1"), ("hi = m", "hi -= 1"))
        self.assertEqual((mal, error), ("demasiadas preguntas", None))
        self.assertEqual(t["salida"].count("?"), 12)         # y ahí se acaba: lo que haga después no cuenta

    def test_acaba_sin_decirlo(self):
        mal, error, _ = self.queda((self.FINAL, self.NADA))
        self.assertEqual((mal, error), ("el programa ha acabado, y aún esperaba que dijera algo", None))

    def test_sigue_cuando_ya_ha_acabado(self):
        mal, error, _ = self.queda((self.FINAL, self.FINAL + "\n" + self.FINAL.strip().replace("!", "?") + "\n"))
        self.assertEqual((mal, error), ("ya había acabado, y el programa sigue: «? 37»", None))

    def test_una_pregunta_que_no_entiende(self):
        mal, error, _ = self.queda((self.PREGUNTA, self.PREGUNTA.replace("?", "hola que tal")))
        self.assertIsNone(error)
        self.assertRegex(mal, r"^no entiende «hola que tal 50» \(línea 3 del juez")

    def test_se_rompe(self):
        mal, error, _ = self.queda(("2" + self.FIN_CUENTA, "(lo - 1)" + self.FIN_CUENTA))
        self.assertIsNone(mal)
        self.assertEqual((error["mensaje"].lower(), error["linea"]), ("división entre cero. lo - 1 vale 0", self.LINEA_M))

    def test_los_dos_esperan(self):
        mal, error, _ = self.queda(self.LEE_DOS)
        self.assertEqual((mal, error["tipo"], error["mensaje"]), (None, "espera", "El programa espera una respuesta y el juez espera otra pregunta"))

    def test_no_acaba(self):
        mal, error, _ = self.queda(self.BUCLE)
        self.assertIsNone(mal)
        self.assertIn(error["tipo"], ("timeout", "TimeoutError"))

    def test_sin_vaciar(self):
        mal, error, _ = self.queda(*self.SIN_VACIAR)
        self.assertEqual((mal, error["tipo"]), (None, "espera"))
        self.assertRegex(error["mensaje"], "^Al juez no le ha llegado lo último: después de escribir hay que vaciar la salida, con " + self.VACIA)

    def test_el_juez_no_se_puede_ejecutar(self):
        with self.assertRaisesRegex(JuezMal, "^El juez no se puede ejecutar. Línea 2: "):
            self.queda(juez="x = 1\nprint(x\n")


class Python(_Situaciones, unittest.TestCase):
    LENGUAJE, CODIGO, FINAL, NADA, PREGUNTA, FIN_CUENTA, LINEA_M = "python", PYTHON, 'print("!", lo)\n', "", 'print("?", m)', "\n", 3
    LEE_DOS = ('if input() == "YES":', 'if input() == "YES" or input():')
    BUCLE = ("        lo = m + 1", "        while True:\n            pass")
    SIN_VACIAR, VACIA = [("lo, hi = 1, 100", "import sys\ninput = sys.stdin.readline\nlo, hi = 1, 100")], r"print\(…, flush=True\)"      # input() la vacía, y readline() no

    def test_leer_deprisa(self):
        for lee_ in ("import sys\ninput = sys.stdin.readline\n", "import sys\ninput = lambda: sys.stdin.buffer.readline().decode()\n"):
            mal, error, _ = self.queda(("lo, hi = 1, 100", lee_ + "lo, hi = 1, 100"), ("input() ==", "input().strip() =="), ('"?", m', '"?", m, flush=True'))
            self.assertEqual((mal, error), (None, None))
        mal, error, _ = self.queda(("lo, hi = 1, 100", "import sys\ninput = sys.stdin.readline\nlo, hi = 1, 100"), ("input() ==", "input().strip() =="), ('print("?", m)', 'print("?", m)\n    sys.stdout.flush()'))
        self.assertEqual((mal, error), (None, None))


@unittest.skipIf(falta(), "hace falta clang")
class Cpp(_Situaciones, unittest.TestCase):
    LENGUAJE, CODIGO, FINAL, NADA, PREGUNTA, FIN_CUENTA, LINEA_M = "cpp", CPP, '    cout << "! " << lo << endl;', "", '"? "', ";", 7
    LEE_DOS = ("cin >> r;", "cin >> r >> r;")
    BUCLE = ('if (r == "YES") lo = m + 1;', 'if (r == "YES") while (true) lo += 0;')
    SIN_VACIAR, VACIA = [("int main() {", "int main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);"), ("endl", '"\\n"')], r"endl o cout.flush\(\)"

    def test_antes_prepara_algo(self):
        """Se pasa más de un segundo sin decir nada, pero no es que no acabe: está calculando, y luego pregunta."""
        espera = "int main() {\n    for (auto t = chrono::steady_clock::now(); chrono::steady_clock::now() - t < chrono::milliseconds(1300);) {}"
        mal, error, t = self.queda(("int main() {", espera))
        self.assertEqual((mal, error, t["salida"][-5:]), (None, None, "! 37\n"))

    def test_otras_maneras_de_vaciar(self):
        for cambios in ([("endl", '"\\n"')],                 # cin vacía cout antes de leer, si no se le dice que no
                        [("<< endl", '<< "\\n" << flush')], [("<< endl;", "<< '\\n'; cout.flush();")],
                        [('cout << "? " << m << endl', 'printf("? %d\\n", m), fflush(stdout)')]):
            mal, error, _ = self.queda(*cambios)
            self.assertEqual((mal, error), (None, None), cambios)

    def test_el_juez_no_arranca(self):
        """Si no hay memoria ni para eso, el programa no se queda esperando a nadie, y se dice."""
        corre = CodeInstrumentor.run_plain
        with mock.patch.object(CodeInstrumentor, "run_plain", lambda yo, codigo, *a, **k: corre(yo, codigo, *a, **k) if codigo != JUEZ else exec("raise MemoryError")), self.assertRaises(MemoryError):
            t0 = time.monotonic()
            trazar("python", PYTHON, "37\n", limite=5.0, juez=JUEZ)
        self.assertLess(time.monotonic() - t0, 4)

    def test_una_pila_mas_pequena(self):
        """Si no cabe la grande, con otra."""
        empieza, tallas = threading.Thread.start, []

        def start(hilo):
            tallas.append(threading.stack_size())
            if len(tallas) < 3:
                raise RuntimeError("can't start new thread")
            empieza(hilo)
        with mock.patch.object(threading.Thread, "start", start):
            r = CodeInstrumentor(StateTracker()).run_plain("print(3)")
        self.assertEqual((r["stdout"], r["error"], len(tallas), threading.stack_size()), ("3\n", None, 3, 0))
        self.assertEqual(tallas, sorted(tallas, reverse=True))

    def test_los_dos_a_la_vez(self):
        """El programa y el juez empiezan a la vez, y cada uno pide una pila grande. Después, los demás hilos vuelven a pedir la de siempre."""
        pone = threading.stack_size

        def despacio(*talla):
            time.sleep(.02 * bool(talla))
            return pone(*talla)
        with mock.patch.object(threading, "stack_size", despacio):
            van = [threading.Thread(target=CodeInstrumentor(StateTracker()).run_plain, args=("print(3)",)) for _ in range(3)]
            for h in van:
                h.start()
                time.sleep(.03)                              # el siguiente, cuando este acaba de poner la grande y aún no la ha quitado
            for h in van:
                h.join()
        self.assertEqual(threading.stack_size(), 0)

    def test_el_juez_acaba_antes(self):
        """El límite de recursión es de todo el proceso: que acabe el juez no deja al programa a medias, y después vuelve a ser el de antes."""
        antes, codigo = sys.getrecursionlimit(), "import sys\nsys.setrecursionlimit(10 ** 5)\nprint('ya', flush=True)\ndef baja(n):\n    return n and baja(n - 1)\nfor _ in range(300):\n    baja(3000)\nprint(baja(3000), file=sys.stderr)\n"
        for _ in range(3):
            self.assertIsNone(primer_fallo("python", codigo, [("1\n", None)], 5.0, juez="assert input() == 'ya'\n"))
        self.assertEqual(sys.getrecursionlimit(), antes)

    def test_muchas_preguntas(self):
        """Diez mil idas y vueltas tienen que caber de sobra en un segundo. En Windows, donde lo menos que se espera es un milisegundo, unos cientos."""
        veces = 300 if sys.platform == "win32" else 10000
        juez = "n = int(entrada)\nfor _ in range(n):\n    print(int(input()) * 2)\nassert input() == 'ya'\n"
        codigo = "#include <iostream>\nint main() {\n    long long x = 1, s = 0;\n    for (int i = 0; i < " + str(veces) + "; i++) {\n        std::cout << i << std::endl;\n        std::cin >> x;\n        s += x;\n    }\n    std::cout << \"ya\" << std::endl;\n}\n"
        self.assertIsNone(primer_fallo("cpp", codigo, [(str(veces), None)], 3.0, juez=juez))


class EnElCorpus(unittest.TestCase):
    def test_la_ficha(self):
        f = Ficha("python", PYTHON, "Adivina", "", "ejemplo", "37\n", "? 50\n? 25\n? 38\n? 32\n? 35\n? 37\n? 36\n! 37\n", tema="ordenar", nivel=1, juez=JUEZ)
        self.assertEqual(comprueba(f, casos=[["5\n", ""], ["99\n", ""]]), [])
        otra = lee(escribe(f), "a.py")
        self.assertEqual((otra.juez, otra.entrada, otra.codigo), (JUEZ, "37\n", PYTHON))
        otra.codigo = PYTHON.replace("m + 1", "m + 2")
        self.assertIn("al juez no le vale: no era ese número", comprueba(otra))
        f.codigo = PYTHON.replace("1, 100", "1, 90")
        self.assertEqual(comprueba(f, trazar("python", PYTHON, "37\n", juez=JUEZ), [["99\n", ""]]), ["con la entrada «99», el juez dice: no era ese número"])
        f.juez = JUEZ + "x = '\"\"\"'\n"      # cerraría la ficha antes de tiempo
        self.assertIn('el título, el juez, la entrada y la salida no pueden contener """', comprueba(f))
        f.juez = "if\n"
        self.assertRegex(comprueba(f)[0], "^El juez no se puede ejecutar. Línea 1")


if __name__ == "__main__":
    unittest.main()

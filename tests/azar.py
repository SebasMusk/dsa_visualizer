"""Programas al azar, el mismo en C++ y en Python: python3 -m tests.azar 7 los enseña.

De vez en cuando escriben cuánto vale una de sus variables, «#x=3»: así se sabe qué tendría que enseñar la traza en ese paso (test_azar.py). No hacen nada
que dependa del compilador: las cuentas no se pasan de un int, los índices caen siempre dentro (las listas nunca tienen menos de TRES) y los bucles acaban."""
import random
import sys

TRES = 3
NUMEROS = ["x", "y", "n", "t", "res", "cuenta", "mejor", "suma", "ant", "tope"]
LISTAS = ["a", "b", "v", "dist", "notas", "pila"]
OTRAS = {"tabla": ["g", "dp", "m"], "mapa": ["veces", "sitio", "d"], "conjunto": ["vistos", "s"], "punto": ["p", "q", "o"]}
CPP = {"numero": "int", "lista": "vector<int>", "tabla": "vector<vector<int>>", "mapa": "map<int, int>", "conjunto": "set<int>", "punto": "Punto"}
CABECERA = ("""#include <bits/stdc++.h>
using namespace std;

struct Punto {
    int x, y;
    Punto(int x0, int y0) : x(x0), y(y0) {}
    int largo() const { return abs(x) + abs(y); }
    void mueve(int dx, int dy) {
        x = (x + dx) % 1000;
        y = (y + dy) % 1000;
    }
};
""", """class Punto:
    def __init__(self, x0, y0):
        self.x = x0
        self.y = y0
    def largo(self):
        return abs(self.x) + abs(self.y)
    def mueve(self, dx, dy):
        self.x = resto(self.x + dx)
        self.y = resto(self.y + dy)

def resto(n):
    return n % 1000 if n >= 0 else -(-n % 1000)
""")


class Programa:
    """Cada expresión es una pareja (C++, Python). Cada orden, lo mismo, o con otras dentro: (cabecera, cabecera, [órdenes])."""

    def __init__(self, semilla):
        self.azar = random.Random(semilla)
        self.hay = [{}]                                   # las variables que se ven, por bloques: {nombre: tipo}
        self.fijas = []                                   # las que no se pueden tocar: el contador de un bucle, o la lista que se recorre
        self.indices = []                                 # (i, v): la i es una posición de v
        self.funciones = []
        self.usados = set()
        self.vueltas = 1
        self.en_lambda = False

    # ── Nombres ───────────────────────────────────────────────────────────────
    def nuevo(self, tipo, bloque=-1):
        de = {"numero": NUMEROS, "lista": LISTAS}.get(tipo) or OTRAS[tipo]
        nombre = next((n for n in self.azar.sample(de, len(de)) if n not in self.usados), f"{de[0]}{len(self.usados)}")
        self.usados.add(nombre)
        self.hay[bloque][nombre] = tipo
        return nombre

    def una(self, *tipos, tocar=False, menos=()):
        """Una variable de esos tipos. None si no hay."""
        hay = [n for b in self.hay for n, t in b.items() if t in tipos and n not in menos and not (tocar and n in self.fijas)]
        return self.azar.choice(hay) if hay else None

    # ── Expresiones ───────────────────────────────────────────────────────────
    def numero(self, hondo=2):
        a, k = self.azar, self.azar.random()
        n = self.una("numero")
        if hondo == 0 or k < .3:
            return (n, n) if n and a.random() < .7 else (str(a.randrange(12)),) * 2
        x, y = self.numero(hondo - 1), self.numero(hondo - 1)
        if k < .5:
            s = a.choice("+-")
            return tuple(f"{p} {s} {q}" if s == "+" else f"{p} - ({q})" for p, q in zip(x, y))
        if k < .57:
            s = a.choice(["min", "max"])
            return tuple(f"{s}({p}, {q})" for p, q in zip(x, y))
        if k < .64:
            c = self.condicion()
            return f"({c[0]} ? {x[0]} : {y[0]})", f"({x[1]} if {c[1]} else {y[1]})"
        v = self.una("lista")
        if v and k < .8:
            i = self.indice(v)
            return a.choice([(f"{v}[{i[0]}]", f"{v}[{i[1]}]"), (f"(int){v}.size()", f"len({v})"), (f"*max_element({v}.begin(), {v}.end())", f"max({v})")])
        otra = self.una("tabla", "mapa", "conjunto", "punto")
        tipo = next((b[otra] for b in self.hay if otra in b), None)
        if tipo == "tabla":
            i, j = self.indice(otra), str(a.randrange(TRES))
            return tuple(f"{otra}[{p}][{j}]" for p in i)
        if tipo in ("mapa", "conjunto"):
            return f"(int){otra}.count({x[0]})", f"int(({x[1]}) in {otra})"
        if tipo == "punto":
            return a.choice([(f"{otra}.x",) * 2, (f"{otra}.y",) * 2, (f"{otra}.largo()",) * 2])
        puras = [f for f in self.funciones if f[2]]
        if puras and self.vueltas < 9 and hondo == 2:
            return self.llama(a.choice(puras))
        return x

    def indice(self, v):
        suyos = [i for i, w in self.indices if w == v]
        if suyos and self.azar.random() < .7:
            return (self.azar.choice(suyos),) * 2
        x = self.numero(0)
        return f"abs({x[0]}) % {TRES}", f"abs({x[1]}) % {TRES}"

    def condicion(self):
        x, y, s = self.numero(1), self.numero(0), self.azar.choice(["<", ">", "==", "!=", "<=", ">="])
        c = tuple(f"{p} {s} {q}" for p, q in zip(x, y))
        if self.azar.random() < .2:
            z, si = self.numero(0), self.azar.choice([("&&", "and"), ("||", "or")])
            c = tuple(f"{p} {o} {q} > 3" for p, o, q in zip(c, si, z))
        return c

    def cabe(self, x):
        """Que no se pase nunca de un int, y que en los dos dé lo mismo con un negativo."""
        return f"({x[0]}) % 1000", f"resto({x[1]})"

    def llama(self, f):
        """Si cambia lo que recibe, cada cosa, una vez: con toca(b, b), alargar una lista mientras se recorre la otra no acabaría nunca. None si no hay bastantes."""
        nombre, tipos, pura = f
        args, van = [], []
        for t in tipos:
            v = self.una(t, tocar=not pura, menos=() if pura else van) if t != "numero" else None
            if v is None and t != "numero" and not pura:
                return None
            van.append(v)
            args.append((v, v) if v else self.numero(0) if t == "numero" else {"lista": ("{4, 2, 7}", "[4, 2, 7]"), "tabla": ("{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}}", "[[1, 2, 3], [4, 5, 6], [7, 8, 9]]"), "punto": ("Punto(1, 2)",) * 2}[t])
        return tuple(f"{nombre}({', '.join(x[i] for x in args)})" for i in (0, 1))

    # ── Órdenes ───────────────────────────────────────────────────────────────
    def declara(self):
        a, k = self.azar, self.azar.random()
        x, y = self.cabe(self.numero()), self.cabe(self.numero(1))
        if k < .4:
            n = self.nuevo("numero")
            return f"int {n} = {x[0]};", f"{n} = {x[1]}"
        if k < .7:
            v = self.nuevo("lista")
            return a.choice([(f"vector<int> {v} = {{{x[0]}, {y[0]}, 5, 2}};", f"{v} = [{x[1]}, {y[1]}, 5, 2]"), (f"vector<int> {v}(5, {y[0]});", f"{v} = [{y[1]}] * 5")])
        if k < .8:
            m = self.nuevo("tabla")
            return f"vector<vector<int>> {m}({TRES}, vector<int>({TRES}, 1));", f"{m} = [[1] * {TRES} for _ in range({TRES})]"
        if k < .87:
            d = self.nuevo("mapa")
            return f"map<int, int> {d} = {{{{1, 5}}}};", f"{d} = {{1: 5}}"
        if k < .93:
            s = self.nuevo("conjunto")
            return f"set<int> {s} = {{3, 1}};", f"{s} = {{3, 1}}"
        p = self.nuevo("punto")
        return f"Punto {p}({x[0]}, {y[0]});", f"{p} = Punto({x[1]}, {y[1]})"

    def cambia(self):
        a, x, y = self.azar, self.cabe(self.numero()), self.cabe(self.numero(1))
        n, v, m, d, s, p = (self.una(t, tocar=True) for t in CPP)
        i, j = self.indice(v) if v else None, a.randrange(TRES)
        hay = []
        if n:
            otra = self.una("numero", tocar=True)
            hay += [(f"{n} = {x[0]};", f"{n} = {x[1]}")] * 2 + [(f"{n} = ({n} + {y[0]}) % 1000;", f"{n} = resto({n} + {y[1]})"), (f"swap({n}, {otra});", f"{n}, {otra} = {otra}, {n}")]
        if v:
            w = self.una("lista")
            hay += [(f"{v}[{i[0]}] = {y[0]};", f"{v}[{i[1]}] = {y[1]}")] * 2 + [
                (f"{v}.push_back({y[0]});", f"{v}.append({y[1]})"), (f"if ({v}.size() > {TRES}) {v}.pop_back();", f"if len({v}) > {TRES}: {v}.pop()"), (f"sort({v}.begin(), {v}.end());", f"{v}.sort()"),
                (f"reverse({v}.begin(), {v}.end());", f"{v}.reverse()"), (f"swap({v}[0], {v}[{j}]);", f"{v}[0], {v}[{j}] = {v}[{j}], {v}[0]"), (f"{v} = {w};", f"{v}[:] = {w}"), (f"{v}.insert({v}.begin(), {y[0]});", f"{v}.insert(0, {y[1]})")]
        if m:
            f = self.indice(m)
            hay += [(f"{m}[{f[0]}][{j}] = {y[0]};", f"{m}[{f[1]}][{j}] = {y[1]}")] * 3
        if d:
            hay += [(f"{d}[{y[0]}] = {j};", f"{d}[{y[1]}] = {j}"), (f"{d}.erase({j});", f"{d}.pop({j}, None)")]
        if s:
            hay += [(f"{s}.insert({y[0]});", f"{s}.add({y[1]})"), (f"{s}.erase({j});", f"{s}.discard({j})")]
        if p:
            hay += [(f"{p}.x = {y[0]};", f"{p}.x = {y[1]}"), (f"{p}.mueve({y[0]}, {j});", f"{p}.mueve({y[1]}, {j})")]
        cambian = [f for f in self.funciones if not f[2]]
        f = self.llama(a.choice(cambian)) if cambian and self.vueltas < 9 else None
        if f:
            hay += [(f[0] + ";", f[1])] * 3
        return a.choice(hay) if hay else self.declara()

    def escribe(self, solo=None):
        """cout << "#x=" << x: lo que vale ahora una variable."""
        n = solo or self.una(*CPP)
        tipo = next((b[n] for b in self.hay if n in b), None)
        if tipo is None:
            return self.declara()
        de_cpp = {"numero": f'cout << {n} << " ";', "punto": f'cout << {n}.x << " " << {n}.y << " ";', "mapa": f'for (auto& e : {n}) cout << e.first << " " << e.second << " ";', "tabla": f'for (auto& f : {n}) for (int e : f) cout << e << " ";'}
        de_python = {"numero": f"str({n})", "punto": f'f"{{{n}.x}} {{{n}.y}}"', "mapa": f'" ".join(f"{{e}} {{{n}[e]}}" for e in sorted({n}))', "tabla": f'" ".join(str(e) for f in {n} for e in f)', "conjunto": f'" ".join(map(str, sorted({n})))'}
        return (f'cout << "#{n}="; ' + de_cpp.get(tipo, f'for (int e : {n}) cout << e << " ";') + ' cout << "\\n";', f'print("#{n}=" + ' + de_python.get(tipo, f'" ".join(map(str, {n}))') + ' + " ")')

    def ordenes(self, cuantas, hondo):
        self.hay.append({})
        res = [self.orden(hondo) for _ in range(cuantas)]
        self.hay.pop()
        return res

    def orden(self, hondo=0):
        a, k = self.azar, self.azar.random()
        if k < .2:
            return self.escribe()
        if k < .4 and hondo == 0:
            return self.declara()
        if k < .66 or hondo > 2 or self.vueltas > 16:
            return self.cambia()
        if k < .78:
            c = self.condicion()
            si = (f"if ({c[0]})", f"if {c[1]}:", self.ordenes(a.randint(1, 3), hondo + 1))
            return si if a.random() < .5 else [si, ("else", "else:", self.ordenes(a.randint(1, 2), hondo + 1))]
        if k < .83 and not self.en_lambda:
            return self.lambda_()
        return self.bucle(hondo)

    def bucle(self, hondo):
        a, antes = self.azar, (self.vueltas, len(self.fijas), len(self.indices))
        self.vueltas *= TRES
        i, v = next(c for c in "ijkl" if c not in self.fijas), self.una("lista")
        self.hay.append({})
        if v and a.random() < .4:                          # for (int e : v)
            e = self.nuevo("numero")
            self.fijas += [v, e, i]
            cab = f"for (int {e} : {v})", f"for {e} in {v}:"
        elif a.random() < .25:
            n = self.nuevo("numero", -2)
            self.fijas += [n, i]
            self.hay.append({})
            dentro = [(f"{n}--;", f"{n} -= 1"), *self.ordenes(a.randint(1, 3), hondo + 1)]
            self.hay = self.hay[:-2]
            self.vueltas, f, _ = antes
            del self.fijas[f:]
            return [(f"int {n} = {TRES};", f"{n} = {TRES}"), (f"while ({n} > 0)", f"while {n} > 0:", dentro)]
        else:
            self.fijas.append(i)
            self.hay[-1][i] = "numero"
            if v:
                self.fijas.append(v)
                self.indices.append((i, v))
            cab = a.choice([(f"for (int {i} = 0; {i} < {TRES}; {i}++)", f"for {i} in range({TRES}):"), (f"for (int {i} = {TRES - 1}; {i} >= 0; {i}--)", f"for {i} in range({TRES - 1}, -1, -1):")])
        dentro = self.ordenes(a.randint(1, 3), hondo + 1)
        if a.random() < .3:
            c, sale = self.condicion(), a.choice(["break", "continue"])
            dentro.insert(a.randint(0, len(dentro)), (f"if ({c[0]}) {sale};", f"if {c[1]}: {sale}"))
        self.hay.pop()
        self.vueltas, f, x = antes
        del self.fijas[f:], self.indices[x:]
        return (*cab, dentro)

    def lambda_(self):
        """auto f = [&](int x) {…};  y  def f(x): nonlocal …: dentro se cambia lo de fuera."""
        antes, self.vueltas, self.en_lambda = self.vueltas, 9, True
        fuera = [n for b in self.hay for n, t in b.items() if t == "numero" and n not in self.fijas]
        nombre = f"cambia{len(self.usados)}"
        self.usados.add(nombre)
        self.hay.append({})
        x = self.nuevo("numero")
        self.fijas.append(x)
        dentro = self.ordenes(self.azar.randint(1, 3), 1)
        self.fijas.pop()
        self.hay.pop()
        self.vueltas, self.en_lambda = antes, False
        arg = self.numero(0)
        return [(f"auto {nombre} = [&](int {x})", f"def {nombre}({x}):", [("", f"nonlocal {', '.join(fuera)}")] * bool(fuera) + dentro, ";"), (f"{nombre}({arg[0]});", f"{nombre}({arg[1]})")]

    def funcion(self):
        """Una función pura, que recibe copias y devuelve algo, o una que cambia lo que se le pasa por referencia."""
        a, pura = self.azar, self.azar.random() < .5
        nombre = ("calcula" if pura else "toca") + str(len(self.funciones) + 1)
        antes, self.usados = self.usados, {n for n in self.usados if n.startswith(("cambia", "calcula", "toca"))}
        self.hay, self.vueltas = [{}], 9
        tipos = ["numero" if pura else a.choice(["lista", "tabla", "punto"]), *a.sample(["numero", "lista", "tabla", "punto"], a.randint(0, 2))]
        nombres = [self.nuevo(t, 0) for t in tipos]
        dentro = self.ordenes(a.randint(1, 3), 1) if not pura else [x for x in (self.escribe(), self.declara(), self.declara())]
        if pura:
            x = self.numero(1)
            dentro.append((f"return {self.cabe(x)[0]};", f"return {self.cabe(x)[1]}"))
        como = ["" if t == "numero" else "const {}&" if pura else "{}&" for t in tipos]
        cab = f"{'int' if pura else 'void'} {nombre}({', '.join((c.format(CPP[t]) if c else CPP[t]) + ' ' + n for c, t, n in zip(como, tipos, nombres))})", f"def {nombre}({', '.join(nombres)}):"
        self.funciones.append((nombre, tipos, pura and "print" not in str(dentro)))
        self.usados = antes | {nombre}
        return (*cab, dentro)

    # ── El programa ───────────────────────────────────────────────────────────
    def __call__(self):
        funciones = [self.funcion() for _ in range(self.azar.randint(0, 2))]
        self.hay, self.vueltas, self.fijas, self.indices = [{}], 1, [], []
        dentro = [self.declara() for _ in range(3)] + [self.orden() for _ in range(self.azar.randint(6, 12))]
        dentro += [self.escribe(n) for n in list(self.hay[0])]
        ordenes = [*funciones, ("int main()", "def main():", dentro)]
        return CABECERA[0] + "\n" + "\n".join(_en_cpp(ordenes)) + "\n", CABECERA[1] + "\n" + "\n".join(_en_python(ordenes)) + "\nmain()\n"


def _en_cpp(ordenes, sangria=""):
    for o in ordenes:
        if isinstance(o, list):
            yield from _en_cpp(o, sangria)
        elif len(o) == 2:
            if o[0]:
                yield sangria + o[0]
        else:
            yield f"{sangria}{o[0]} {{"
            yield from _en_cpp(o[2], sangria + "    ")
            yield f"{sangria}}}{''.join(o[3:])}"


def _en_python(ordenes, sangria=""):
    for o in ordenes:
        if isinstance(o, list):
            yield from _en_python(o, sangria)
        elif len(o) == 2:
            yield sangria + o[1]
        else:
            yield sangria + o[1]
            yield from _en_python(o[2], sangria + "    ")


if __name__ == "__main__":
    print(*Programa(int(sys.argv[1]))(), sep="\n")

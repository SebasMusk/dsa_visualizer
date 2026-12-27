"""avisos/bucles.py — por qué no acaba un bucle o una recursión: se ve en lo que cambia de una vuelta a otra.

Un programa que se pasa de tiempo está casi siempre en un bucle cuya condición no va a dejar de cumplirse: nada cambia de una vuelta a la siguiente,
no cambia lo que mira la condición, cambia hacia el otro lado o da vueltas por los mismos valores. O no es infinito, y es que le quedan mil
millones de vueltas. La traza dice en qué bucle estaba, cuántas llevaba y lo que valía todo (`salta`, en docs/formato_traza.md).
"""
from __future__ import annotations

import ast
import re
from typing import Any, Dict, List, Optional, Tuple

_TEXTO = r'"(?:\\.|[^"\\\n])*"|' + r"'(?:\\.|[^'\\\n])*'" + r"|//[^\n]*|/\*.*?\*/"
_ANTES = 400                                                              # cuántos pasos de los de antes del salto se miran, como mucho


def _num(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".") if abs(n) >= 10000 else f"{n:g}"


def _cierra(s: str, i: int) -> int:
    hondo = 0
    for j in range(i, len(s)):
        hondo += (s[j] in "([{") - (s[j] in ")]}")
        if hondo == 0:
            return j
    return -1


def _limpio(t: Dict[str, Any], linea: int = 1) -> str:
    """El programa de C++ desde esa línea, sin comentarios ni textos, letra a letra."""
    return re.sub(_TEXTO, lambda x: x[0][0] + " " * (len(x[0]) - 2) + x[0][-1] if x[0][0] in "'\"" else re.sub(r"[^\n]", " ", x[0]), "\n".join(t["codigo"][linea - 1:]), flags=re.S)


def condicion(t: Dict[str, Any], linea: int) -> Optional[str]:
    """La del while o el for que empieza en esa línea. "" si no tiene, como while (true), y None si no se sabe cuál es."""
    if t["lenguaje"] == "python":
        m = re.match(r"\s*while\b(.*?):(?:[^:\]]*)$", re.sub(r"#.*", "", t["codigo"][linea - 1]))
        c = m[1].strip() if m else None
        return "" if c in ("True", "1", "(True)") else c
    codigo = _limpio(t, linea)
    primera = codigo.split("\n")[0]
    if len(re.findall(r"\b(?:for|while|do)\b", primera)) != 1:
        return None
    m = re.search(r"\b(for|while)\s*(\()", codigo)
    if re.search(r"\bdo\b", primera):
        abre = codigo.find("{")
        m = re.compile(r"\}\s*(while)\s*(\()").match(codigo, _cierra(codigo, abre)) if abre >= 0 else None
    if not m or _cierra(codigo, m.start(2)) < 0:
        return None
    dentro = re.sub(r"\s+", " ", codigo[m.end():_cierra(codigo, m.start(2))]).strip()
    if m[1] == "for":
        partes = dentro.split(";")
        if len(partes) != 3:
            return None
        dentro = partes[1].strip()
    return "" if dentro in ("true", "1") else dentro


def _que_cuentan(t: Dict[str, Any]) -> List[Tuple[int, int, str, str]]:
    """Los for que van contando, de fuera adentro: (dónde empieza, dónde acaba, la variable, hasta dónde va)."""
    if t["lenguaje"] == "python":
        rs = [n for n in ast.walk(ast.parse("\n".join(t["codigo"]))) if isinstance(n, ast.For) and isinstance(n.target, ast.Name) and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Name) and n.iter.func.id == "range"]
        return sorted((n.lineno, n.end_lineno or n.lineno, n.target.id, ast.unparse(n.iter.args[min(1, len(n.iter.args) - 1)])) for n in rs if len(n.iter.args) < 3)      # type: ignore[union-attr]
    codigo, res = _limpio(t), []
    for m in re.finditer(r"\bfor\s*(\()", codigo):
        fin = _cierra(codigo, m.start(1))
        c = re.fullmatch(r"[^;]*?\b(\w+)\s*=[^;]*;\s*((?:1LL\s*\*\s*)?\1(?:\s*\*\s*\1)?)\s*<=?\s*([^;&|]+?)\s*;\s*(?:\1\s*\+\+|\+\+\s*\1|\1\s*\+=\s*\w+)\s*", codigo[m.end():fin])
        if c:
            k = re.compile(r"\s*").match(codigo, fin + 1).end()          # type: ignore[union-attr]
            acaba = _cierra(codigo, k) if codigo[k:k + 1] == "{" else _fin_de_frase(codigo, k)
            res.append((codigo.count("\n", 0, m.start()) + 1, codigo.count("\n", 0, max(acaba, k)) + 1, c[1], f"sqrt {c[3]}" if "*" in c[2].replace("1LL *", "").replace("1LL*", "") else c[3]))
    return res


def _fin_de_frase(codigo: str, i: int) -> int:
    """Dónde acaba una instrucción sin llaves."""
    m = re.compile(r"\s*(?:for|while|if)\s*(\()").match(codigo, i)
    if not m:
        return codigo.find(";", i)
    k = re.compile(r"\s*").match(codigo, _cierra(codigo, m.start(1)) + 1).end()      # type: ignore[union-attr]
    return _cierra(codigo, k) if codigo[k:k + 1] == "{" else _fin_de_frase(codigo, k)


def _entero(t: Dict[str, Any], linea: int) -> str:
    """Ese bucle de C++, desde su paréntesis hasta el final. Vacío si no se encuentra."""
    codigo = _limpio(t, linea)
    m = re.search(r"\b(?:for|while|do)\b", codigo)
    abre = codigo.find("{" if m and m[0] == "do" else "(", m.end()) if m else -1
    if abre < 0:
        return ""
    k = _cierra(codigo, abre)
    if codigo[abre] == "(":
        i = re.compile(r"\s*").match(codigo, k + 1).end()                 # type: ignore[union-attr]
        k = _cierra(codigo, i) if codigo[i:i + 1] == "{" else _fin_de_frase(codigo, i)
    return codigo[abre:max(k, abre)]


def _de_python(t: Dict[str, Any], linea: int) -> List[Any]:
    return [x for x in ast.walk(ast.parse("\n".join(t["codigo"]))) if isinstance(x, (ast.For, ast.While)) and x.lineno == linea]


def _se_toca(t: Dict[str, Any], linea: int, n: str) -> bool:
    """¿Hay algo en ese bucle que le dé otro valor a esa variable, aunque puede que no se llegue a hacer?"""
    if t["lenguaje"] == "python":
        return any(isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store) and x.id == n.split(".")[0] for b in _de_python(t, linea) for x in ast.walk(b))
    x, dentro = re.escape(n), _entero(t, linea)
    return not dentro or re.search(rf"\b{x}\s*(?:\+\+|--|(?:[-+*/%&|^]|<<|>>)?=(?!=))|(?:\+\+|--|>>|&)\s*{x}\b", dentro) is not None


def _los_suyos(t: Dict[str, Any], i: int) -> List[Dict[str, Any]]:
    """Los pasos que son del bucle del que se salta algo en el paso `i`, y de las funciones a las que llama: los de justo antes."""
    ps, linea = t["pasos"], t["pasos"][i]["salta"][0]
    hasta = max((b.end_lineno or linea for b in _de_python(t, linea)), default=linea) if t["lenguaje"] == "python" else linea + _entero(t, linea).count("\n")
    nivel, j = ps[i].get("nivel", 0), i
    while j and i - j < _ANTES and (ps[j - 1].get("nivel", 0) > nivel or not ps[j - 1]["linea"] or linea <= ps[j - 1]["linea"] <= hasta):      # la 0: al acabar una vuelta
        j -= 1
    return ps[j:i]


def _numero(x: str, vale: Dict[str, Any], t: Dict[str, Any]) -> Optional[float]:
    """Lo que vale un trozo de la condición, si es un número, una variable, una constante o el tamaño de algo."""
    x = re.sub(r"^\(\s*(?:int|long long|ll|double)\s*\)\s*", "", x.strip())
    if x.startswith("sqrt "):
        n = _numero(x[5:], vale, t)
        return int(max(n, 0) ** .5) if n is not None else None
    if m := re.fullmatch(r"\(?\s*([^()<]+?)\s*<<\s*([^()<]+?)\s*\)?", x):
        n, k = _numero(m[1], vale, t), _numero(m[2], vale, t)
        return int(n) << int(k) if n is not None and k is not None and 0 <= k < 64 else None
    if m := re.fullmatch(r"(.+?)\s*([+-])\s*(\d+)", x):
        n = _numero(m[1], vale, t)
        return n + int(m[2] + m[3]) if n is not None else None
    if re.fullmatch(r"-?\d[\d'_]*(?:LL|ll|L|ULL)?", x):
        return int(re.sub(r"[^\d-]", "", x))
    if m := re.fullmatch(r"(\d+)\s*\*\*\s*(\d{1,2})", x):
        return int(m[1]) ** int(m[2])
    if re.fullmatch(r"-?\d+(?:\.\d+)?(?:e\d+)?", x):
        return float(x)
    clave = _clave(x, vale)
    v = vale[clave] if clave else t.get("constantes", {}).get(x)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return v
    if isinstance(v, str) and re.fullmatch(r"-?\d{16,}", v):              # un long long que no cabe en un número de JavaScript
        return int(v)
    m = re.fullmatch(r"len\((\w+)\)|([\w.]+)\.(?:size|length)\(\)", x)
    clave = _clave(m[1] or m[2], vale) if m else None
    lista = vale[clave] if clave else None
    return len(lista) if isinstance(lista, str) or isinstance(lista, list) and len(lista) == t["variables"].get(clave, {}).get("n", len(lista)) else None


def _clave(n: str, vale: Dict[str, Any]) -> Optional[str]:
    """Cómo se llama en la traza. De un puntero a un nodo, uno de sus campos: p.v."""
    n = n.replace("->", ".")
    return next((x for x in (n, n + "[]", "this." + n) if x in vale), None) or next((x for x in vale if x.startswith(n + ".")), None)


def _se_repite(valores: List[Any]) -> int:
    """Cada cuántos se repiten los últimos. 0 si no."""
    for k in range(1, len(valores) // 2 + 1):
        if valores[-k:] == valores[-2 * k:-k] and (k > 1 or valores[-3:-2] == valores[-1:]):
            return k
    return 0


def _y(cosas: List[str]) -> str:
    return " y ".join([", ".join(cosas[:-1]), cosas[-1]]) if len(cosas) > 1 else cosas[0]


class _Bucle:
    """El bucle en el que estaba al acabársele el tiempo."""

    def __init__(self, t: Dict[str, Any], linea: int, vueltas: int, antes: Dict[str, Any], luego: Dict[str, Any], pasos: List[Dict[str, Any]], salto: Dict[str, Any]) -> None:
        self.t, self.linea, self.vueltas, self.antes, self.luego, self.pasos = t, linea, vueltas, antes, luego, pasos
        self.cond = condicion(t, linea)
        self.pasan: Dict[str, List[Any]] = {}                             # lo que ha ido valiendo cada una en las vueltas que se han visto
        iguales = sum(x == [linea, True] for x in salto.get("si", [])) if t["lenguaje"] == "python" else 0
        for p in pasos if iguales < 3 else []:                            # si no, en las últimas que se han visto no ha cambiado nada
            for n, v in p.get("cambia", {}).items():
                self.pasan.setdefault(n, []).append(v)
        # En C++, al cortarlo, lo que estaba en un registro se ve como estaba antes: si iba cambiando, es que ha seguido cambiando. Eso, por las últimas vueltas: a lo mejor
        # las primeras sí hacían algo.
        self.ultimos = pasos[-12:]
        self.cambian = {n for n, v in luego.items() if antes.get(n) != v or iguales < 3 and any(p["cambia"][n] != v for p in self.ultimos if n in p.get("cambia", {}))}
        nombres = re.findall(r"[A-Za-z_]\w*(?:(?:\.|->)[A-Za-z_]\w*\b(?!\s*\())*", re.sub(r"\b(?:int|long|ll|double|not|and|or|len|true|false|size_t|nullptr|NULL|None)\b", " ", self.cond or ""))
        self.clave = {n: k for n in dict.fromkeys(nombres) if (k := _clave(n, luego))}      # las variables que mira la condición, y cómo se llaman en la traza
        self.cortas = [n for n, k in self.clave.items() if k.endswith(n.replace("->", ".")) and (isinstance(luego[k], (int, float)) or isinstance(luego[k], str) and len(luego[k]) < 20)]

    def vale(self, n: str) -> str:
        return f"{n} = {self.luego[self.clave[n]]}"

    def quieto(self) -> Optional[str]:
        """Nada cambia, o no cambia lo que mira la condición."""
        if self.cond == "":
            return f"este bucle no acaba: solo se sale con un break o un return, y en {_num(self.vueltas)} vueltas no ha llegado a ninguno"
        if not self.cambian and self.t["pasos"][-1]["salida"] == self.t["pasos"][-3]["salida"]:
            otras = [f"{n} = {v}" for n, v in self.luego.items() if isinstance(v, (int, float)) and "." not in n]
            con = [self.vale(n) for n in self.cortas] or otras
            return "este bucle no acaba: cada vuelta lo deja todo como estaba" + (f", con {_y(con[:3])}" if con else "") + self.se_queda_fuera(self.cortas)
        if self.cond is None:
            return None
        llama = re.search(r"\w\s*\((?!\s*\))", re.sub(r"\b(?:len|int|abs|min|max|and|or|not)\s*\(", " ", self.cond))      # lo que diga una función suya, no se sabe
        # Si se han visto varias vueltas enteras, no han cambiado. Si no, hay que mirar el programa.
        seguro = any(sum(p["linea"] == self.linea or any(x[0] == self.linea for x in p.get("si", ())) for p in ps) > 2 and not any(k in p.get("cambia", {}) for p in ps for k in self.clave.values()) for ps in (self.ultimos, self.pasos))
        if self.clave and not llama and not any(k in self.cambian for k in self.clave.values()) and (seguro or not any(_se_toca(self.t, self.linea, n) for n in self.clave)):
            n, *otras = self.clave
            return "este bucle no acaba: la condición mira " + (f"{_y([n, *otras])}, y dentro no cambian" if otras else f"{n}, y dentro no cambia" + (f": siempre vale {self.luego[self.clave[n]]}" if n in self.cortas else "")) + self.se_queda_fuera([n, *otras])
        return None

    def se_queda_fuera(self, nombres: List[str]) -> str:
        """Lo que cambia la condición está justo detrás del bucle: le falta sangría o, en C++, las llaves."""
        codigo, py = self.t["codigo"], self.t["lenguaje"] == "python"
        fin = max((b.end_lineno or self.linea for b in _de_python(self.t, self.linea)), default=self.linea) if py else self.linea + _entero(self.t, self.linea).count("\n")
        k = next((k for k in range(fin + 1, len(codigo) + 1) if codigo[k - 1].split("#" if py else "//")[0].strip(" \t}")), 0)
        l = codigo[k - 1].split("#" if py else "//")[0] if k else ""
        x = "|".join(map(re.escape, nombres))
        if not re.match(rf"\s*(?:(?:{x})\s*(?:\+\+|--|(?:[-+*/%&|^]|<<|>>|//)?=(?!=))|(?:\+\+|--)\s*(?:{x})\s*;)", l) or py and len(l) - len(l.lstrip()) != len(codigo[self.linea - 1]) - len(codigo[self.linea - 1].lstrip()):
            return ""
        sin_llaves = not py and "{" not in _entero(self.t, self.linea)
        return f". La línea {k}, que {'la cambia' if len(nombres) == 1 else 'cambia algo de eso'}, queda fuera del bucle" + (": ¿le falta sangría?" if py else ": sin llaves, solo se repite una línea" if sin_llaves else ": ¿iba antes de la llave?")

    def crece(self) -> Optional[str]:
        """Una cola que no se vacía, o una lista que se alarga mientras se recorre."""
        c = self.cond
        if c is None:
            m = re.match(r"\s*for\b.*\bin\s+([A-Za-z_][\w.]*)\s*:", self.t["codigo"][self.linea - 1]) if self.t["lenguaje"] == "python" else None
            tam = self.t["variables"].get(m[1], {}).get("n", 0) if m else 0
            return f"este bucle no acaba: {m[1]} crece mientras se recorre, y ya tiene {_num(tam)}. Recorre una copia: for … in {m[1]}[:]" if m and tam > 1000 and m[1] in self.cambian else None
        for n, k in self.clave.items():
            tam, x = self.t["variables"].get(k, {}).get("n", 0), re.escape(n)
            if isinstance(self.luego[k], list) and tam > 5000 and re.search(rf"^(?:!\s*{x}\.empty\(\)|(?:len\()?{x}\)?(?:\.size\(\))?)\s*(?:$|&|and|>\s*0|!=\s*0)", c):
                return f"este bucle no acaba: {n} crece más deprisa de lo que se vacía, y ha llegado a tener {_num(tam)}. ¿Falta marcar lo que ya ha pasado por ahí?"
            if isinstance(self.luego[k], list) and tam > 1000 and re.search(rf"<=?\s*(?:\(\s*\w+\s*\)\s*)?(?:len\({x}\)|{x}\.size\(\))", c):
                return f"este bucle no acaba: {n} crece mientras se recorre, y ya tiene {_num(tam)}"
        return None

    def compara(self) -> Optional[str]:
        """i < n, con i cada vez más lejos de n, o tan lejos que no llega."""
        trozos = re.split(r"&&|\band\b", self.cond or "")
        for trozo in trozos:
            m = re.fullmatch(r"\s*\(?\s*([^<>=!()]+(?:\(\))?)\s*(<=|>=|<(?!<)|>(?!>)|!=)\s*((?:[^<>=!]|<<)+?)\s*\)?\s*", trozo)
            for a, op, b in ((m[1].strip(), m[2], m[3].strip()), (m[3].strip(), {"<": ">", ">": "<", "<=": ">=", ">=": "<="}.get(m[2], m[2]), m[1].strip())) if m else ():
                cuadrado = re.fullmatch(r"(?:1LL\s*\*\s*)?([\w.]+)\s*\*\s*\1", a)
                a = cuadrado[1] if cuadrado else a
                de, hasta, tope = _numero(a, self.antes, self.t), _numero(a, self.luego, self.t), _numero(b, self.luego, self.t)
                if de is None or hasta is None or tope is None or self.clave.get(a) not in self.cambian or _numero(b, self.antes, self.t) != tope:
                    continue
                ve = self.pasan.get(self.clave[a], [])
                if len(ve) > 2 and all(isinstance(x, (int, float)) for x in ve) and not (all(x < y for x, y in zip(ve, ve[1:])) or all(x > y for x, y in zip(ve, ve[1:]))):
                    continue                                              # unas veces sube y otras baja: no se sabe adónde va
                if de == hasta:                                           # estaba en un registro: según iba
                    hasta = round(de + self.vueltas * (ve[-1] - ve[0]) / (len(ve) - 1)) if len(ve) > 2 and len(set(ve)) == len(ve) else de
                tope = max(tope, 0) ** .5 if cuadrado else tope
                paso = (hasta - de) / self.vueltas
                if op != "!=" and (op[0] == "<") == (paso > 0) and paso:
                    if abs(tope - hasta) / abs(paso) > 1000 and len(trozos) == 1:
                        return f"este bucle no es infinito, pero da demasiadas vueltas: {a} va por {_num(hasta)} y tiene que llegar a {_num(int(tope))}"
                elif paso and self.vueltas >= 1000 and op != "!=":
                    return f"este bucle no acaba: la condición es {trozo.strip()}, y {a} va hacia {'arriba' if paso > 0 else 'abajo'}: ya va por {_num(hasta)}"
                elif paso and self.vueltas >= 1000 and (paso > 0) == (hasta > tope):
                    return f"este bucle no acaba: {a} se ha pasado de {_num(tope)} sin llegar a valer eso, y ya va por {_num(hasta)}. ¿{'<' if paso > 0 else '>'} en lugar de !=?"
        return None

    def da_vueltas(self) -> Optional[str]:
        """Los mismos valores una y otra vez."""
        for n, k in self.clave.items():
            pasa = self.pasan.get(k, [])
            cada = _se_repite(pasa) if self.luego[k] in pasa else 0
            if cada and k.startswith(n.replace("->", ".") + "."):
                return f"este bucle no acaba: {n} vuelve una y otra vez a los mismos nodos. ¿Dan la vuelta?"
            if cada:
                ve = [str(x) for x in pasa[-cada:]] if all(isinstance(x, (int, float)) for x in pasa[-cada:]) and cada < 9 else []
                return f"este bucle no acaba: {n} vuelve una y otra vez a los mismos valores" + (f", {', '.join(ve)}…" if ve else "")
        return None

    def lento(self) -> Optional[Dict[str, Any]]:
        """De los for que cuentan en los que está, el de más fuera al que le falta casi todo; si a ninguno, el de más fuera."""
        otro, ahora = None, self.t["error"]["linea"]
        for de, hasta, i, tope in _que_cuentan(self.t):
            if not de <= self.linea <= hasta:
                continue
            n, fin = _numero(i, self.luego, self.t), _numero(tope, self.luego, self.t)
            if n is None or fin is None:
                return None
            if de == self.linea and self.antes.get(_clave(i, self.antes) or "") == n:      # estaba en un registro
                n += self.vueltas
            if n < fin and not de <= ahora <= hasta:
                return _en_otra(ahora, de, i, n, fin)
            if de != self.linea and self.vueltas > 1000 * max(fin - n, 1):      # le quedan cinco vueltas, y el de dentro lleva un millón: es el de dentro
                continue
            if fin - n > max(50, 2 * n):
                return {"linea": de, "mensaje": f"este bucle no es infinito, pero da demasiadas vueltas: {i} va por {_num(n)} y tiene que llegar a {_num(fin)}"}
            if n < fin and not otro:
                otro = {"linea": de, "mensaje": f"a este bucle no le ha dado tiempo a acabar: {i} va por {_num(n)} y tiene que llegar a {_num(fin)}"}
        return otro

    def va_por(self) -> str:
        seguras = [self.vale(n) for n in self.cortas if self.clave[n] not in self.cambian or self.antes.get(self.clave[n]) != self.luego[self.clave[n]]]
        return f"este bucle va por la vuelta {_num(self.vueltas)} y no ha acabado" + (f", con {_y(seguras[:3])}" if seguras else "")


def _en_otra(ahora: int, de: int, i: str, n: float, fin: float) -> Dict[str, Any]:
    """Se le ha acabado el tiempo dentro de una función a la que llama el bucle: puede que sea ella la que no acaba."""
    return {"linea": ahora, "mensaje": f"se ha acabado el tiempo aquí, en la vuelta con {i} = {_num(n)} del bucle de la línea {de}, que tiene que llegar a {_num(fin)}"}


def de_uno_de_fuera(t: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Estaba dentro de una función, y de lo que no se ve solo ha llegado por dónde iba el for que la llama."""
    ps, vale = t["pasos"], {}
    for p in ps:
        for n in p.get("quita", []):
            vale.pop(n, None)
        vale.update(p.get("cambia", {}))
    ultimo = next((p for p in reversed(ps[:-1]) if not p.get("nivel")), None)
    for de, hasta, i, tope in _que_cuentan(t) if ultimo else ():
        if de <= max(ultimo["linea"], ultimo.get("tras", 0)) <= hasta and not de <= t["error"]["linea"] <= hasta and i in ps[-1].get("cambia", {}):
            n, fin = _numero(i, vale, t), _numero(tope, vale, t)
            return _en_otra(t["error"]["linea"], de, i, n, fin) if n is not None and fin is not None and n < fin else None
    return None


def del_bucle(t: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """{"linea", "mensaje"} con por qué no acaba, o None si no se sabe."""
    ps = t["pasos"]
    i = next((i for i in range(len(ps) - 1, -1, -1) if "salta" in ps[i]), -1)
    if i < 0 or len(ps) - i > 3:                                          # no estaba en ese bucle cuando se le acabó el tiempo
        return None
    antes: Dict[str, Any] = {}
    for p in ps[:i]:
        antes.update(p.get("cambia", {}))
        for n in p.get("quita", []):
            antes.pop(n, None)
    b = _Bucle(t, *ps[i]["salta"], antes, {**antes, **ps[i].get("cambia", {})}, _los_suyos(t, i), ps[i])
    dice = b.quieto() or b.crece() or b.compara() or b.da_vueltas() if b.vueltas >= 1000 else None
    if not dice or "no es infinito" in dice:
        lento = b.lento()
        if lento:
            return lento
    dice = dice or (b.va_por() if b.cond is not None and b.vueltas >= 1000 else None)
    return {"linea": b.linea, "mensaje": dice} if dice else None


def de_la_entrada(t: Dict[str, Any], dice: Dict[str, Any]) -> bool:
    """Con la entrada acabada, while (n != 0) cin >> n no acaba por eso, y ya se dice. Si lo que mira la condición no se lee dentro, es otra cosa."""
    c = condicion(t, dice["linea"])
    dentro = "\n".join(t["codigo"][dice["linea"] - 1:dice["linea"] + 60])
    return not c or any(re.search(rf">>\s*{n}\b|&\s*{n}\b|\b{n}\b[^=\n]*=[^=].*(?:input|readline)\b", dentro) for n in re.findall(r"[A-Za-z_]\w*", c))


def de_la_recursion(t: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Con la pila llena: una llamada que vuelve a hacer la misma, o una en la que algo no para de bajar."""
    pila: List[str] = []
    linea = t["error"]["linea"]
    for p in t["pasos"]:
        q = p.get("llamada")
        if q and q["tipo"] == "entra":
            pila.append(q["texto"])
            linea = p.get("tras") or linea                                # donde se la llama
        elif q and pila:
            pila.pop()
    if len(pila) < 100:
        return None
    k = next((k for k in range(1, 21) if pila[-k - 1:-1] == pila[-2 * k - 1:-k - 1]), 0)
    if k:
        una = pila[-1] if len(pila[-1]) < 40 else pila[-1].split("(")[0] + "(…)"
        return {"linea": linea, "mensaje": f"la llamada {una} hace otra vez {una}, igual que ella, y no para nunca" if k == 1 else f"la llamada {una} acaba haciendo otra vez {una}, y no para nunca: ¿falta marcar lo que ya se ha visitado?"}
    partes = [re.fullmatch(r"(\w[\w.]*)\((.*)\)", x) for x in pila[-40:]]
    if any(m is None or m[1] != partes[-1][1] for m in partes):           # type: ignore[index, union-attr]
        return None
    for n in re.findall(r"(\w+)=-?\d+", partes[-1][2]):                   # type: ignore[index]
        v = [re.search(rf"\b{n}=(-?\d+)", m[2]) for m in partes]          # type: ignore[index]
        if all(v) and (baja := all(int(a[1]) > int(b[1]) for a, b in zip(v, v[1:]))) and int(v[-1][1]) < 0:      # type: ignore[index]
            return {"linea": linea, "mensaje": f"la función {partes[-1][1]} se llama a sí misma con {n} cada vez más {'pequeño' if baja else 'grande'}, y ya va por {n} = {v[-1][1]}: ¿falta el caso en el que para?"}      # type: ignore[index]
    return None


def repite_cuentas(t: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """fib(n) = fib(n - 1) + fib(n - 2) sin guardar nada: la misma llamada, con la misma respuesta, muchas veces."""
    veces: Dict[str, int] = {}
    da: Dict[str, str] = {}
    for p in t["pasos"]:
        q = p.get("llamada")
        if q and q["tipo"] == "sale" and " → " in q["texto"]:
            una, res = q["texto"].split(" → ", 1)
            if da.setdefault(una, res) != res:                            # depende de algo más que de lo que recibe
                return None
            veces[una] = veces.get(una, 0) + 1
    una = max(veces, key=lambda x: (veces[x], len(x)), default="")
    otras = sum(v > 7 for v in veces.values())
    if otras < 3 or len(una) > 60:
        return None
    f = una.split("(")[0]
    linea = next((i for i, l in enumerate(t["codigo"], 1) if re.search(rf"\bdef\s+{re.escape(f.split('.')[-1])}\b|^[\w<>:,&* ]+\b{re.escape(f.split('::')[-1])}\s*\([^;]*$", l)), t["error"]["linea"])
    return {"linea": linea, "mensaje": f"no acaba a tiempo porque repite cuentas: {una} se ha calculado ya {veces[una]} veces, solo en lo que se ve. Guarda cada resultado la primera vez que salga"}


def por_que_no_acaba(t: Dict[str, Any]) -> None:
    """Si se ha pasado de tiempo o ha llenado la pila y se ve por qué, lo dice en el error."""
    e = t["error"]
    que = (e or {}).get("tipo")
    if que in ("timeout", "TimeoutError", "output"):
        dice = del_bucle(t)
        if "falta" in t.get("lectura", {}) and (not dice or de_la_entrada(t, dice)):
            return
        dice = dice or de_la_recursion(t) or repite_cuentas(t) or de_uno_de_fuera(t)
    elif que in ("pila", "honda", "RecursionError"):
        dice = de_la_recursion(t)
    else:
        return
    if dice:
        e.update(linea=dice["linea"], mensaje=dice["mensaje"][0].upper() + dice["mensaje"][1:])
        t["pasos"][-1].update(linea=dice["linea"], error=e["mensaje"])

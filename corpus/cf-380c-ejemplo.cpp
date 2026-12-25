/* ---
titulo: Paréntesis que casan en cada tramo
problema: https://codeforces.com/problemset/problem/380/C
original: Sereja and Brackets
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  t: segmentos  # hijos1 structs
entrada: |
  ())(()()
  3
  1 8
  2 5
  4 7
salida: |
  6
  0
  2
--- */
// De cada tramo basta con tres números: cuántas parejas hay hechas, cuántos ( quedan sin cerrar y cuántos ) sin abrir. Al juntar dos tramos, los que se quedaron abiertos en el primero
// casan con los que sobran en el segundo.
#include <bits/stdc++.h>
using namespace std;

struct Tramo {
    int parejas = 0, abiertos = 0, sueltos = 0;
};

Tramo junta(Tramo a, Tramo b) {
    int casan = min(a.abiertos, b.sueltos);
    return {a.parejas + b.parejas + casan, a.abiertos + b.abiertos - casan, a.sueltos + b.sueltos - casan};
}

int main() {
    string s;
    int q;
    cin >> s >> q;
    int n = 1;
    while (n < (int)s.size()) n *= 2;
    vector<Tramo> t(2 * n);
    for (int i = 0; i < (int)s.size(); i++) (s[i] == '(' ? t[n + i].abiertos : t[n + i].sueltos) = 1;
    for (int v = n - 1; v > 0; v--) t[v] = junta(t[2 * v], t[2 * v + 1]);
    while (q--) {
        int l, r;
        cin >> l >> r;
        Tramo izq, der;                                 // el orden importa: lo de la izquierda, por la izquierda
        for (l += n - 1, r += n; l < r; l /= 2, r /= 2) {
            if (l % 2) izq = junta(izq, t[l++]);
            if (r % 2) der = junta(t[--r], der);
        }
        cout << 2 * junta(izq, der).parejas << "\n";
    }
}

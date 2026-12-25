/* ---
titulo: Cuadrados con el borde de una sola letra
problema: https://cses.fi/problemset/task/3417
original: Border Subgrid Count I
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list seguidos textos
  baja: rejilla  # 2d dos_indices list seguidos
  der: rejilla  # 2d dos_indices list
  sube: rejilla  # 2d dos_indices list
  izq: rejilla  # 2d dos_indices list
  cuantos: lista  # 1d cuenta list
  t: fenwick  # 1d cuenta list lowbit1
  dejan: cubetas  # 2d_desigual fila_crece filas_ajenas list recorre_fila
entrada: |
  3 2
  AAA
  ABA
  AAA
salida: |
  9
  1
--- */
// En una diagonal, un cuadrado es una pareja de casillas: su primera esquina y su última. La primera llega hacia la derecha y hacia abajo hasta un sitio; la última, hacia la
// izquierda y arriba hasta otro. Se avanza por la diagonal con un Fenwick de las primeras que aún llegan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    using Tabla = vector<vector<int>>;
    Tabla baja(n + 1, vector<int>(n + 1)), der = baja, sube = baja, izq = baja;     // cuántas iguales seguidas hay hacia cada lado
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            sube[i][j] = i && g[i - 1][j] == g[i][j] ? sube[i - 1][j] + 1 : 1;
            izq[i][j] = j && g[i][j - 1] == g[i][j] ? izq[i][j - 1] + 1 : 1;
        }
    for (int i = n - 1; i >= 0; i--)
        for (int j = n - 1; j >= 0; j--) {
            baja[i][j] = i + 1 < n && g[i + 1][j] == g[i][j] ? baja[i + 1][j] + 1 : 1;
            der[i][j] = j + 1 < n && g[i][j + 1] == g[i][j] ? der[i][j + 1] + 1 : 1;
        }
    vector<long long> cuantos(k);
    for (int d = 1 - n; d < n; d++) {           // las casillas (i, i + d)
        int i0 = max(0, -d), largo = n - abs(d);
        vector<int> t(largo + 1);
        vector<vector<int>> dejan(largo + 1);   // las primeras esquinas que ya no llegan a la casilla q
        auto pon = [&](int p, int x) { for (p++; p <= largo; p += p & -p) t[p] += x; };
        auto hasta = [&](int p) { int s = 0; for (; p > 0; p -= p & -p) s += t[p]; return s; };
        for (int q = 0; q < largo; q++) {
            int i = i0 + q, j = i + d;
            for (int p : dejan[q]) pon(p, -1);
            pon(q, 1);
            dejan[q + min(baja[i][j], der[i][j])].push_back(q);
            int lado = min(sube[i][j], izq[i][j]);
            cuantos[g[i][j] - 'A'] += hasta(q + 1) - hasta(q - lado + 1);
        }
    }
    for (long long x : cuantos) cout << x << "\n";
}

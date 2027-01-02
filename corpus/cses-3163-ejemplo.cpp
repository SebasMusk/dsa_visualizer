/* ---
titulo: Cuántos valores entre c y d hay en un tramo
problema: https://cses.fi/problemset/task/3163
original: Range Interval Queries
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  x: lista  # 1d list
  res: lista  # 1d cuenta list
  orden: lista  # 1d list ordena
  en: cubetas  # 2d_desigual fila_crece filas_ajenas list recorre_fila
entrada: |
  6 3
  3 7 1 9 4 3
  1 6 3 5
  2 4 1 7
  3 3 2 9
salida: |
  3
  2
  0
--- */
// Cuántos hay hasta b menos cuántos hay hasta a - 1. Así cada consulta son dos preguntas sobre prefijos: se recorre el array
// una vez, metiendo cada valor en un Fenwick, y al pasar por cada posición se contestan las suyas. Los valores, numerados de menor a mayor.
#include <bits/stdc++.h>
using namespace std;

vector<int> bit;

void suma(int i) { for (; i < (int)bit.size(); i += i & -i) bit[i]++; }
int hasta(int i) {
    int total = 0;
    for (; i > 0; i -= i & -i) total += bit[i];
    return total;
}

int main() {
    int n, q;
    cin >> n >> q;
    vector<int> x(n + 1), res(q);
    for (int i = 1; i <= n; i++) cin >> x[i];
    vector<int> orden(x.begin() + 1, x.end());
    sort(orden.begin(), orden.end());
    auto numero = [&](int v) { return upper_bound(orden.begin(), orden.end(), v) - orden.begin(); };      // cuántos no pasan de v
    vector<vector<array<int, 4>>> en(n + 1);     // en cada posición: (consulta, signo, c, d)
    for (int k = 0; k < q; k++) {
        int a, b, c, d;
        cin >> a >> b >> c >> d;
        en[a - 1].push_back({k, -1, c, d});
        en[b].push_back({k, 1, c, d});
    }
    bit.resize(n + 1);
    for (int i = 1; i <= n; i++) {
        suma(numero(x[i]));
        for (auto [k, signo, c, d] : en[i]) res[k] += signo * (hasta(numero(d)) - hasta(numero(c - 1)));
    }
    for (int v : res) cout << v << "\n";
}

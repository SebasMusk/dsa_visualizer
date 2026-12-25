/* ---
titulo: Ventana que se desliza: el mínimo
problema: https://cses.fi/problemset/task/3221
original: Sliding Window Minimum
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  cola: cola  # 2d crece deque mengua parejas
entrada: |
  8 3
  5 3 4 17
salida: |
  2
--- */
// Si entra un número más pequeño, los mayores que él que ya estaban no volverán a ser el mínimo mientras dure: se quitan. Queda una cola que
// sube, con el mínimo delante.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    long long x, a, b, c;
    cin >> n >> k >> x >> a >> b >> c;
    deque<pair<long long, int>> cola;           // (valor, posición)
    long long res = 0;
    for (int i = 0; i < n; i++) {
        while (!cola.empty() && cola.back().first >= x) cola.pop_back();
        cola.push_back({x, i});
        if (cola.front().second <= i - k) cola.pop_front();     // se ha quedado fuera de la ventana
        if (i >= k - 1) res ^= cola.front().first;
        x = (a * x + b) % c;
    }
    cout << res << "\n";
}

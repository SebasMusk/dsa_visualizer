/* ---
titulo: Los menos colores posibles
problema: https://cses.fi/problemset/task/3308
original: Graph Coloring
tema: grafos
nivel: 3
autor: ejemplo
vistas:
  vecinos: lista  # 1d list
  libre: lista  # 1d list no_enteros
  dp: lista  # 1d list
  grupo: lista  # 1d list
  color: lista  # 1d list
entrada: |
  4 4
  1 2
  2 3
  1 3
  3 4
salida: |
  3
  3 1 2 1
--- */
// dp[mask]: cuántos colores hacen falta para los nodos de mask. El último color se lo lleva un grupo sin aristas entre ellos, y se prueba con todos los grupos que hay
// dentro de mask.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> vecinos(n);
    while (m--) {
        int a, b;
        cin >> a >> b;
        vecinos[a - 1] |= 1 << (b - 1);
        vecinos[b - 1] |= 1 << (a - 1);
    }
    vector<bool> libre(1 << n, true);           // ¿ninguno es vecino de otro?
    for (int mask = 1; mask < 1 << n; mask++) {
        int u = __builtin_ctz(mask), resto = mask & (mask - 1);
        libre[mask] = libre[resto] && !(vecinos[u] & resto);
    }
    vector<int> dp(1 << n, n + 1), grupo(1 << n);
    dp[0] = 0;
    for (int mask = 1; mask < 1 << n; mask++)
        for (int g = mask; g; g = (g - 1) & mask)
            if (libre[g] && dp[mask ^ g] + 1 < dp[mask]) {
                dp[mask] = dp[mask ^ g] + 1;
                grupo[mask] = g;
            }
    vector<int> color(n);
    int todos = (1 << n) - 1, k = 0;
    for (int mask = todos; mask; mask ^= grupo[mask]) {
        k++;
        for (int u = 0; u < n; u++) if (grupo[mask] >> u & 1) color[u] = k;
    }
    cout << k << "\n";
    for (int c : color) cout << c << " ";
    cout << "\n";
}

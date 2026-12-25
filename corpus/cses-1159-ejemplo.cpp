/* ---
titulo: La mochila con varias copias de cada cosa
problema: https://cses.fi/problemset/task/1159
original: Book Shop II
tema: dp
nivel: 2
autor: ejemplo
vistas:
  precio: lista  # 1d list
  paginas: lista  # 1d list
  copias: lista  # 1d list
  dp: lista  # 1d list
entrada: |
  4 9
  3 2 5 4
  5 3 8 7
  1 5 1 2
salida: |
  15
--- */
// Comprar hasta k copias de un libro es elegir entre paquetes de 1, 2, 4… copias y uno con las que sobren: con ellos sale cualquier cantidad. Y con los paquetes es la mochila de
// siempre.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> precio(n), paginas(n), copias(n);
    for (auto& v : precio) cin >> v;
    for (auto& v : paginas) cin >> v;
    for (auto& v : copias) cin >> v;
    vector<int> dp(x + 1);
    for (int i = 0; i < n; i++)
        for (int p = 1; copias[i] > 0; p *= 2) {
            int k = min(p, copias[i]);                  // un paquete de k copias
            copias[i] -= k;
            int cuesta = k * precio[i], gana = k * paginas[i];
            for (int c = x; c >= cuesta; c--) dp[c] = max(dp[c], dp[c - cuesta] + gana);
        }
    cout << dp[x] << "\n";
}

/* ---
titulo: Partir una lista para que los cuadrados sumen poco
problema: https://cses.fi/problemset/task/2086
original: Subarray Squares
tema: dp
nivel: 3
autor: ejemplo
vistas:
  p: lista  # 1d cuenta list
  dp: lista  # 1d list no_enteros
  sig: lista  # 1d list no_enteros
  cola: rectas  # crece deque mengua parejas rectas structs
entrada: |
  6 3
  4 1 3 2 5 1
salida: |
  86
--- */
// (p[i] - p[j])² = p[i]² - 2·p[j]·p[i] + p[j]²: para cada corte j, una recta en p[i]. Hace falta la más baja en cada punto; como las pendientes
// bajan y los puntos avanzan, las que quedan atrás no vuelven a servir y basta con una cola.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long k, b;
    long long en(long long x) const { return k * x + b; }
};

int main() {
    int n, trozos;
    cin >> n >> trozos;
    vector<long long> p(n + 1), dp(n + 1, 1e18);
    for (int i = 1; i <= n; i++) {
        cin >> p[i];
        p[i] += p[i - 1];
    }
    dp[0] = 0;
    while (trozos--) {
        vector<long long> sig(n + 1, 1e18);
        deque<Recta> cola;
        for (int i = 1; i <= n; i++) {
            if (dp[i - 1] < 1e18) {
                Recta r = {-2 * p[i - 1], dp[i - 1] + p[i - 1] * p[i - 1]};
                while (cola.size() > 1) {       // ¿la última sigue haciendo falta entre la penúltima y la nueva?
                    Recta u = cola.back(), v = cola[cola.size() - 2];
                    if ((r.b - v.b) * (v.k - u.k) > (u.b - v.b) * (v.k - r.k)) break;
                    cola.pop_back();
                }
                cola.push_back(r);
            }
            while (cola.size() > 1 && cola[1].en(p[i]) <= cola[0].en(p[i])) cola.pop_front();
            if (!cola.empty()) sig[i] = cola[0].en(p[i]) + p[i] * p[i];
        }
        dp = sig;
    }
    cout << dp[n] << "\n";
}

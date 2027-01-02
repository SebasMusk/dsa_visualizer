/* ---
titulo: Las k sumas más pequeñas
problema: https://cses.fi/problemset/task/3108
original: K Subset Sums I
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list ordena seguidos
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  4 7
  5 -2 3 1
salida: |
  -2 -1 0 1 1 2 3
--- */
// La más pequeña de todas lleva solo los negativos. Meter un positivo o sacar un negativo la sube lo que valga sin signo: es lo mismo que con todos positivos. Ordenados, de cada suma
// salen dos: añadir el siguiente, o cambiar el último que lleva por el siguiente. Una cola de prioridad las da en orden.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<long long> x(n);
    long long menor = 0;
    for (auto& v : x) {
        cin >> v;
        if (v < 0) menor += v;
        v = abs(v);
    }
    sort(x.begin(), x.end());
    cout << menor << " ";
    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<pair<long long, int>>> pq;      // {suma, último que lleva}
    pq.push({menor + x[0], 0});
    for (int veces = 1; veces < k; veces++) {
        auto [s, i] = pq.top();
        pq.pop();
        cout << s << " ";
        if (i + 1 < n) {
            pq.push({s + x[i + 1], i + 1});
            pq.push({s + x[i + 1] - x[i], i + 1});
        }
    }
    cout << "\n";
}

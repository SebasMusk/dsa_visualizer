/* ---
titulo: Rellenar siempre el hueco más largo
problema: https://codeforces.com/problemset/problem/1353/D
original: Constructing the Array
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  pq: prioridad  # 2d heap mengua parejas
entrada: |
  1
  8
salida: |
  5 3 6 1 7 2 4 8
--- */
// En la cola de prioridad están los huecos: sale el más largo y, si empatan, el de más a la izquierda. El número va en medio, y a los lados quedan dos huecos más pequeños.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n;
        cin >> n;
        vector<int> a(n);
        priority_queue<pair<int, int>> pq;              // {largo, -dónde empieza}
        pq.push({n, 0});
        for (int i = 1; i <= n; i++) {
            auto [largo, menos] = pq.top();
            pq.pop();
            int ini = -menos, fin = ini + largo - 1, m = (ini + fin) / 2;
            a[m] = i;
            if (m > ini) pq.push({m - ini, -ini});
            if (m < fin) pq.push({fin - m, -(m + 1)});
        }
        for (int x : a) cout << x << " ";
        cout << "\n";
    }
}

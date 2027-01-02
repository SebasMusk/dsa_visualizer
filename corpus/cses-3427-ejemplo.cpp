/* ---
titulo: La más alta de muchas rectas, en cada x
problema: https://cses.fi/problemset/task/3427
original: Line Segments Trace I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  v: rectas  # ordena parejas rectas structs
  pila: rectas  # crece mengua parejas rectas seguidos structs
entrada: |
  4 5
  8 3
  1 6
  5 5
  0 10
salida: |
  8 7 6 6 8 10
--- */
// Vistas desde arriba, las rectas que asoman forman una curva: de izquierda a derecha, cada vez con más pendiente. Se añaden por
// pendiente, quitando de la pila las que la nueva deja tapadas, y luego se recorre la curva una sola vez.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long k, b;                             // y = k · x + b
    long long en(long long x) const { return k * x + b; }
};

bool sobra(Recta p, Recta q, Recta r) {         // ¿r alcanza a p antes que q?
    return (p.b - r.b) * (q.k - p.k) <= (p.b - q.b) * (r.k - p.k);
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<Recta> v(n), pila;
    for (auto& [k, b] : v) {
        long long y;
        cin >> b >> y;
        k = (y - b) / m;
    }
    sort(v.begin(), v.end(), [](const Recta& p, const Recta& q) { return p.k != q.k ? p.k < q.k : p.b < q.b; });
    for (const Recta& r : v) {
        if (!pila.empty() && pila.back().k == r.k) pila.pop_back();
        while (pila.size() > 1 && sobra(pila[pila.size() - 2], pila.back(), r)) pila.pop_back();
        pila.push_back(r);
    }
    int i = 0;
    for (int x = 0; x <= m; x++) {
        while (i + 1 < (int)pila.size() && pila[i + 1].en(x) >= pila[i].en(x)) i++;
        cout << pila[i].en(x) << " ";
    }
    cout << "\n";
}

/* ---
titulo: La plaza libre más apartada: un árbol k-d
problema: https://cses.fi/problemset/task/3306
original: Nearest Campsites I
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  t: aristas  # crece structs
  ocupadas: lista  # 2d parejas tuple_list
entrada: |
  6 2
  2 3
  5 4
  9 6
  4 7
  8 1
  7 2
  6 6
  1 1
salida: |
  3
--- */
// Un árbol k-d parte los puntos por la mitad, una vez por la x y otra por la y. Para buscar el más cercano se baja primero por el lado del que pregunta, y en el otro solo se entra
// si su rectángulo queda más cerca que el mejor hasta ahora.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int x, y;
    int x1, x2, y1, y2;                         // el rectángulo que ocupan los suyos
    int izq = -1, der = -1;
};
vector<Nodo> t;

int monta(vector<pair<int, int>>& p, int a, int b, bool por_x) {
    if (a >= b) return -1;
    int m = (a + b) / 2;
    nth_element(p.begin() + a, p.begin() + m, p.begin() + b, [&](auto& u, auto& v) { return por_x ? u.first < v.first : u.second < v.second; });
    Nodo n{p[m].first, p[m].second, p[a].first, p[a].first, p[a].second, p[a].second};
    for (int i = a; i < b; i++) {
        n.x1 = min(n.x1, p[i].first), n.x2 = max(n.x2, p[i].first);
        n.y1 = min(n.y1, p[i].second), n.y2 = max(n.y2, p[i].second);
    }
    int yo = t.size();
    t.push_back(n);
    int izq = monta(p, a, m, !por_x), der = monta(p, m + 1, b, !por_x);
    t[yo].izq = izq, t[yo].der = der;
    return yo;
}

int al_rectangulo(int u, int x, int y) {
    if (u == -1) return INT_MAX;
    return max({t[u].x1 - x, 0, x - t[u].x2}) + max({t[u].y1 - y, 0, y - t[u].y2});
}

void busca(int u, int x, int y, int& mejor) {
    if (al_rectangulo(u, x, y) >= mejor) return;
    mejor = min(mejor, abs(t[u].x - x) + abs(t[u].y - y));
    int a = t[u].izq, b = t[u].der;
    if (al_rectangulo(b, x, y) < al_rectangulo(a, x, y)) swap(a, b);
    busca(a, x, y, mejor);
    busca(b, x, y, mejor);
}

int main() {
    int n, m, res = 0;
    cin >> n >> m;
    vector<pair<int, int>> ocupadas(n);
    for (auto& [x, y] : ocupadas) cin >> x >> y;
    int raiz = monta(ocupadas, 0, n, true);
    while (m--) {
        int x, y, mejor = INT_MAX;
        cin >> x >> y;
        busca(raiz, x, y, mejor);
        res = max(res, mejor);
    }
    cout << res << "\n";
}

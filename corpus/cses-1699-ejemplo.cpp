/* ---
titulo: Los vuelos justos para cumplir todas las peticiones
problema: https://cses.fi/problemset/task/1699
original: Flight Route Requests
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  padre: bosque  # 1d al_padre busca_raiz comprime identidad list raiz_igual
  llegan: lista  # 1d cuenta list
  q: cola  # 1d deque mengua
  puesta: lista  # 1d list no_enteros
  vuelta: lista  # 1d list no_enteros
entrada: |
  6 5
  1 2
  2 3
  3 1
  4 5
  4 6
salida: |
  5
--- */
// Las ciudades que aparecen juntas en alguna petición forman grupos. En un grupo de k, si las peticiones no dan vueltas basta ponerlas en fila: k - 1 vuelos. Si dan
// alguna vuelta, en círculo: k.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> ady(n + 1);
    vector<int> padre(n + 1), llegan(n + 1);
    iota(padre.begin(), padre.end(), 0);
    auto raiz = [&](int u) {
        while (padre[u] != u) u = padre[u] = padre[padre[u]];
        return u;
    };
    while (m--) {
        int a, b;
        cin >> a >> b;
        if (a == b) continue;
        ady[a].push_back(b);
        llegan[b]++;
        padre[raiz(a)] = raiz(b);
    }
    queue<int> q;
    vector<bool> puesta(n + 1);
    for (int u = 1; u <= n; u++) if (!llegan[u]) q.push(u);
    while (!q.empty()) {                        // en orden, mientras se pueda; las que se quedan sin poner están en una vuelta
        int u = q.front();
        q.pop();
        puesta[u] = true;
        for (int v : ady[u]) if (--llegan[v] == 0) q.push(v);
    }
    vector<bool> vuelta(n + 1);
    for (int u = 1; u <= n; u++) if (!puesta[u]) vuelta[raiz(u)] = true;
    int vuelos = n;
    for (int u = 1; u <= n; u++) if (raiz(u) == u && !vuelta[u]) vuelos--;
    cout << vuelos << "\n";
}

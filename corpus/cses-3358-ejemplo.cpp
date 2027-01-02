/* ---
titulo: Repartir un grafo sin ciclos en dos caminos
problema: https://cses.fi/problemset/task/3358
original: Split into Two Paths
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  llegan: lista  # 1d cuenta list
  orden: lista  # 1d crece list
  puesto: lista  # 1d list
  q: cola  # 1d deque mengua
  desde: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  seguido: lista  # 1d identidad list
  dp: lista  # 1d list raiz_negativa
  camino: cubetas  # 2d_desigual fila_crece list no_nodos parejas por_filas
entrada: |
  5 5
  1 3
  3 4
  2 5
  1 4
  5 4
salida: |
  YES
  3 1 3 4
  2 2 5
--- */
// En orden topológico, los dos caminos avanzan. dp[v]: los de antes se pueden repartir de forma que un camino acabe en v y el otro en el justo anterior. Para llegar a v
// desde un u de más atrás, los de en medio tienen que ir todos seguidos por el otro.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> ady(n + 1);
    vector<int> llegan(n + 1), orden = {0}, puesto(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        llegan[b]++;
    }
    queue<int> q;
    for (int u = 1; u <= n; u++) if (!llegan[u]) q.push(u);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        puesto[u] = orden.size();
        orden.push_back(u);
        for (int v : ady[u]) if (--llegan[v] == 0) q.push(v);
    }
    vector<vector<int>> desde(n + 2);           // desde[v]: los puestos con arista a v; el 0 (camino vacío) la tiene a todos
    vector<int> seguido(n + 2);                 // hasta dónde se puede retroceder desde v de uno en uno
    for (int v = 1; v <= n + 1; v++) desde[v].push_back(0);
    for (int u = 1; u <= n; u++) for (int v : ady[orden[u]]) desde[puesto[v]].push_back(u);
    seguido[1] = 1;
    for (int v = 2; v <= n; v++) {
        seguido[v] = v;
        for (int u : desde[v]) if (u == v - 1) seguido[v] = seguido[v - 1];
    }
    vector<int> dp(n + 1, -1);                  // de qué puesto venía el camino que acaba en v
    dp[1] = 0;
    for (int v = 2; v <= n; v++)
        for (int u : desde[v]) if (u < v - 1 && dp[u + 1] >= 0 && seguido[v - 1] <= u + 1) dp[v] = u;
    int ultimo = 0;
    for (int v = 1; v <= n; v++) if (dp[v] >= 0 && seguido[n] <= v) ultimo = v;
    if (!ultimo) {
        cout << "NO\n";
        return 0;
    }
    vector<int> camino[2];
    int cual = 0, hasta = n;                    // de atrás adelante: de `ultimo` a `hasta` van seguidos por uno
    for (int v = ultimo; v > 0; cual ^= 1) {
        for (int i = hasta; i >= v; i--) camino[cual].push_back(orden[i]);
        hasta = v - 1;
        v = v == 1 ? 0 : dp[v] + 1;
    }
    cout << "YES\n";
    for (auto& c : camino) {
        cout << c.size() << " ";
        for (int i = c.size() - 1; i >= 0; i--) cout << c[i] << " ";
        cout << "\n";
    }
}

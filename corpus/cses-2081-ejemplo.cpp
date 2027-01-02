/* ---
titulo: Caminos de entre a y b pasos: del pequeño al grande
problema: https://cses.fi/problemset/task/2081
original: Fixed-Length Paths II
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  g: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  mio: cola  # 1d cuenta deque
  suyo: cola  # 1d crece deque seguidos
entrada: |
  6 2 3
  1 2
  2 3
  3 4
  3 5
  1 6
salida: |
  8
--- */
// Cada nodo guarda cuántos tiene debajo a cada distancia, acumulado. Al juntar dos hijos, se recorre el que llega menos hondo
// y se pega en el otro: en total cada nodo se copia una vez. En la deque, bajar un nivel es poner uno delante.
#include <bits/stdc++.h>
using namespace std;

int n, k1, k2;
vector<vector<int>> g;
long long caminos;

deque<int> dfs(int u, int padre) {              // d[i]: cuántos hay a distancia i o más
    deque<int> mio = {1};
    for (int v : g[u]) {
        if (v == padre) continue;
        deque<int> suyo = dfs(v, u);
        suyo.push_front(suyo[0]);               // desde u están todos un paso más lejos
        if (suyo.size() > mio.size()) swap(mio, suyo);
        auto desde = [&](int d) { return d < (int)mio.size() ? mio[max(d, 0)] : 0; };
        for (int i = 0; i < (int)suyo.size(); i++) {
            int justo = suyo[i] - (i + 1 < (int)suyo.size() ? suyo[i + 1] : 0);      // los que están a distancia i
            caminos += (long long)justo * (desde(k1 - i) - (k2 - i + 1 < 0 ? mio[0] : desde(k2 - i + 1)));
        }
        for (int i = 0; i < (int)suyo.size(); i++) mio[i] += suyo[i];
    }
    return mio;
}

int main() {
    cin >> n >> k1 >> k2;
    g.resize(n + 1);
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        g[a].push_back(b);
        g[b].push_back(a);
    }
    dfs(1, 0);
    cout << caminos << "\n";
}

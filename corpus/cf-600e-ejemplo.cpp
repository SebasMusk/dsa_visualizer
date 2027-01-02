/* ---
titulo: Los colores que más salen en cada subárbol
problema: https://codeforces.com/problemset/problem/600/E
original: Lomsat gelral
tema: arboles
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  color: lista  # 1d list
  res: lista  # 1d list
  mia.hay: mapa  # clase:Cuenta cuenta map mapa
  suya.hay: mapa  # clase:Cuenta cuenta map mapa
entrada: |
  6
  2 3 3 1 2 3
  1 2
  1 3
  2 4
  2 5
  3 6
salida: |
  3 6 3 1 2 3
--- */
// Cada nodo lleva cuántas veces sale cada color en su subárbol. Al juntar lo de un hijo se vuelca siempre el mapa pequeño en el grande: así, cada color se mueve pocas veces.
#include <bits/stdc++.h>
using namespace std;

struct Cuenta {
    map<int, int> hay;
    int veces = 0;                                      // cuánto sale el que más
    long long suma = 0;                                 // y lo que suman todos los que salen eso

    void mete(int c, int k) {
        hay[c] += k;
        if (hay[c] > veces) {
            veces = hay[c];
            suma = 0;
        }
        if (hay[c] == veces) suma += c;
    }
};

vector<vector<int>> ady;
vector<int> color;
vector<long long> res;

Cuenta dfs(int u, int padre) {
    Cuenta mia;
    mia.mete(color[u], 1);
    for (int v : ady[u]) {
        if (v == padre) continue;
        Cuenta suya = dfs(v, u);
        if (suya.hay.size() > mia.hay.size()) swap(mia, suya);
        for (auto [c, k] : suya.hay) mia.mete(c, k);
    }
    res[u] = mia.suma;
    return mia;
}

int main() {
    int n;
    cin >> n;
    ady.resize(n + 1);
    color.resize(n + 1);
    res.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> color[u];
    for (int i = 1; i < n; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
        ady[b].push_back(a);
    }
    dfs(1, 0);
    for (int u = 1; u <= n; u++) cout << res[u] << " ";
    cout << "\n";
}

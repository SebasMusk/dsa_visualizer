/* ---
titulo: Por qué ciudades hay que pasar siempre
problema: https://cses.fi/problemset/task/1703
original: Critical Cities
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  ady: grafo  # 2d_desigual fila_crece list recorre_fila vecinos
  sitio: lista  # 1d list raiz_negativa
  visto: lista  # 1d list no_enteros
  padre: lista  # 1d list salta
  q: cola  # 1d deque mengua
  camino: lista  # 1d crece list revuelve
  res: lista  # 1d crece list ordena
entrada: |
  6 7
  1 3
  3 2
  3 4
  2 5
  4 5
  5 6
  4 2
salida: |
  4
  1 3 5 6
--- */
// Se coge un camino cualquiera de 1 a n; las obligatorias están en él. Se avanza explorando los rodeos: hasta dónde del camino se puede llegar saltándose un trozo. Si
// al llegar a una ciudad nadie ha pasado de ella, es obligatoria.
#include <bits/stdc++.h>
using namespace std;

int n, m, lejos;
vector<vector<int>> ady;
vector<int> sitio;                              // en qué puesto del camino está cada una, o -1
vector<bool> visto;

void rodea(int u) {
    visto[u] = true;
    for (int v : ady[u]) {
        if (sitio[v] >= 0) lejos = max(lejos, sitio[v]);
        else if (!visto[v]) rodea(v);
    }
}

int main() {
    cin >> n >> m;
    ady.resize(n + 1);
    while (m--) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(b);
    }
    vector<int> padre(n + 1);
    queue<int> q;
    padre[1] = -1;
    q.push(1);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : ady[u]) if (!padre[v]) padre[v] = u, q.push(v);
    }
    vector<int> camino;
    for (int u = n; u != -1; u = padre[u]) camino.push_back(u);
    reverse(camino.begin(), camino.end());
    sitio.assign(n + 1, -1);
    visto.resize(n + 1);
    for (int i = 0; i < (int)camino.size(); i++) sitio[camino[i]] = i;
    vector<int> res;
    for (int i = 0; i < (int)camino.size(); i++) {
        if (lejos <= i) res.push_back(camino[i]);
        rodea(camino[i]);
    }
    sort(res.begin(), res.end());
    cout << res.size() << "\n";
    for (int u : res) cout << u << " ";
    cout << "\n";
}

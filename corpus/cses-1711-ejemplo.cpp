/* ---
titulo: Muchos viajes sin repetir ningún puente
problema: https://cses.fi/problemset/task/1711
original: Distinct Routes
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  aristas: tabla  # crece de_un_grafo parejas structs
  ady: grafo  # 2d_desigual cubetas fila_crece list no_nodos recorre_fila vecinos
  visto: lista  # 1d list no_enteros
  camino: lista  # 1d crece list
entrada: |
  6 7
  1 2
  1 3
  2 6
  3 4
  3 5
  4 6
  5 6
salida: |
  2
  3
  1 2 6
  4
  1 3 4 6
--- */
// Cada arista se usa una vez: cuántos caminos caben a la vez es un flujo con capacidad 1. Después se sigue el flujo desde
// el 1, gastando cada arista por la que pasa, y van saliendo los caminos.
#include <bits/stdc++.h>
using namespace std;

struct Arista {
    int a, queda;
};

int n, m;
vector<Arista> aristas;
vector<vector<int>> ady;
vector<bool> visto;

bool empuja(int u) {
    if (u == n) return true;
    visto[u] = true;
    for (int i : ady[u]) {
        int v = aristas[i].a;
        if (aristas[i].queda && !visto[v] && empuja(v)) {
            aristas[i].queda--;
            aristas[i ^ 1].queda++;
            return true;
        }
    }
    return false;
}

int main() {
    cin >> n >> m;
    ady.resize(n + 1);
    for (int i = 0; i < m; i++) {
        int a, b;
        cin >> a >> b;
        ady[a].push_back(aristas.size());
        aristas.push_back({b, 1});
        ady[b].push_back(aristas.size());
        aristas.push_back({a, 0});
    }
    int caminos = 0;
    while (true) {
        visto.assign(n + 1, false);
        if (!empuja(1)) break;
        caminos++;
    }
    cout << caminos << "\n";
    while (caminos--) {
        vector<int> camino = {1};
        while (camino.back() != n) {
            for (int i : ady[camino.back()])
                if (i % 2 == 0 && !aristas[i].queda) {      // por aquí pasa flujo, y aún no se ha contado
                    aristas[i].queda = 1;
                    camino.push_back(aristas[i].a);
                    break;
                }
        }
        cout << camino.size() << "\n";
        for (int u : camino) cout << u << " ";
        cout << "\n";
    }
}

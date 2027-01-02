/* ---
titulo: El grafo en tres arrays: cabeza, siguiente y destino
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  dist: lista  # 1d list
  cola: cola  # 1d deque mengua
entrada: |
  6 6
  1 2
  1 3
  2 4
  3 4
  4 5
  5 6
salida: |
  0 1 1 2 3 4
--- */
// Las aristas de cada vértice forman una lista enlazada: cabeza[u] es la primera, siguiente[i] la que va detrás de la i
// y destino[i], a dónde lleva. Son tres arrays de tamaño fijo: es la manera más rápida de guardar un grafo.
#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int cabeza[N], siguiente[2 * N], destino[2 * N], aristas;
int dist[N];

void une(int u, int v) {
    destino[++aristas] = v;
    siguiente[aristas] = cabeza[u];
    cabeza[u] = aristas;
}

int main() {
    int n, m;
    cin >> n >> m;
    while (m--) {
        int a, b;
        cin >> a >> b;
        une(a, b);
        une(b, a);
    }
    memset(dist, -1, sizeof dist);
    queue<int> cola;
    cola.push(1);
    dist[1] = 0;
    while (!cola.empty()) {
        int u = cola.front();
        cola.pop();
        for (int i = cabeza[u]; i; i = siguiente[i]) {
            int v = destino[i];
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                cola.push(v);
            }
        }
    }
    for (int u = 1; u <= n; u++) cout << dist[u] << " ";
    cout << "\n";
}

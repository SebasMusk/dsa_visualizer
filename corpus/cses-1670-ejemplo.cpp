/* ---
titulo: Ordenar una rejilla de 3 por 3 intercambiando vecinos
problema: https://cses.fi/problemset/task/1670
original: Swap Game
tema: grafos
nivel: 2
autor: ejemplo
vistas:
  dist: mapa  # map mapa
  q: cola  # deque mengua textos
  v: texto  # entre_si intercambia str texto
entrada: |
  2 1 3
  4 5 6
  7 9 8
salida: |
  2
--- */
// Cada manera de colocar los números es un nodo, y cada intercambio, una arista. Un BFS desde la del principio encuentra la ordenada en los menos cambios posibles.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, meta = "123456789";
    for (int i = 0; i < 9; i++) {
        char c;
        cin >> c;
        s += c;
    }
    unordered_map<string, int> dist;
    queue<string> q;
    dist[s] = 0;
    q.push(s);
    while (!dist.count(meta)) {
        string u = q.front();
        q.pop();
        for (int i = 0; i < 9; i++)
            for (int j : {i + 1, i + 3}) {              // con el de la derecha y con el de abajo
                if (j == i + 1 ? i % 3 == 2 : i >= 6) continue;
                string v = u;
                swap(v[i], v[j]);
                if (dist.count(v)) continue;
                dist[v] = dist[u] + 1;
                q.push(v);
            }
    }
    cout << dist[meta] << "\n";
}

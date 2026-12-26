/* ---
titulo: Ventana sin repetidos
problema: https://cses.fi/problemset/task/1141
original: Playlist
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  k: lista  # 1d list
  vistos: lista  # 1d crece set
entrada: |
  8
  1 2 1 3 2 7 4 2
salida: |
  5
--- */
// La ventana crece por la derecha. Si la que entra ya estaba dentro, se van quitando por la izquierda
// hasta que deje de estar. Ningún puntero vuelve atrás, así que en total son 2n pasos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> k(n);
    for (int& x : k) cin >> x;
    set<int> vistos;
    int izq = 0, mejor = 0;
    for (int der = 0; der < n; der++) {
        while (vistos.count(k[der])) {
            vistos.erase(k[izq]);
            izq++;
        }
        vistos.insert(k[der]);
        mejor = max(mejor, der - izq + 1);
    }
    cout << mejor << "\n";
}

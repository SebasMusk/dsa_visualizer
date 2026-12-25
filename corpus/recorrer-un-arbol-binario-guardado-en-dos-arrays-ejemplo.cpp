/* ---
titulo: Recorrer un árbol binario guardado en dos arrays
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  izq: lista  # 1d list salta
  der: lista  # 1d list salta
  orden: lista  # 1d crece list
entrada: |
  7
  2 3
  4 5
  0 6
  0 0
  7 0
  0 0
  0 0
salida: |
  4 2 7 5 1 3 6
--- */
// Los nodos van numerados, y dos arrays dicen qué hijos tiene cada uno: no hacen falta punteros. Primero todo lo de la izquierda, luego el nodo y luego lo de la derecha.
#include <bits/stdc++.h>
using namespace std;

int izq[100], der[100];     // hijos de cada nodo; 0 si no tiene
vector<int> orden;

void recorre(int u) {
    if (!u) return;
    recorre(izq[u]);
    orden.push_back(u);
    recorre(der[u]);
}

int main() {
    int n;
    cin >> n;
    for (int u = 1; u <= n; u++) cin >> izq[u] >> der[u];
    recorre(1);
    for (int u : orden) cout << u << " ";
    cout << "\n";
}

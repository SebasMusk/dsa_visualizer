/* ---
titulo: Tabla hash con listas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  tabla: cubetas  # 2d_desigual cubetas fila_crece filas_ajenas list no_nodos recorre_fila
entrada: |
  10
  mete 15
  mete 22
  mete 8
  mete 3
  mete 10
  busca 22
  mete 41
  busca 29
  mete 22
  mete 6
salida: |
  sí
  no
--- */
// La función h dice en qué lista mirar. Dos claves distintas pueden caer en la misma: por eso hay listas.
#include <bits/stdc++.h>
using namespace std;

const int M = 7;
vector<int> tabla[M];

int h(int x) { return x % M; }

bool esta(int x) {
    for (int y : tabla[h(x)])
        if (y == x) return true;
    return false;
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        string orden;
        int x;
        cin >> orden >> x;
        if (orden == "busca") cout << (esta(x) ? "sí" : "no") << "\n";
        else if (!esta(x)) tabla[h(x)].push_back(x);
    }
}

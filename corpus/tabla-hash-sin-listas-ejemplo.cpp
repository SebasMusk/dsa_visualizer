/* ---
titulo: Tabla hash sin listas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  tabla: lista  # 1d list
entrada: |
  9
  mete 25
  mete 14
  mete 36
  mete 4
  busca 36
  mete 15
  busca 47
  mete 3
  busca 14
salida: |
  sí
  no
  sí
--- */
// Si el sitio de x está ocupado, se prueba el siguiente, y el siguiente… hasta encontrarlo o dar con un
// hueco.
#include <bits/stdc++.h>
using namespace std;

const int M = 11, LIBRE = -1;
vector<int> tabla(M, LIBRE);

int sitio(int x) {
    int i = x % M;
    while (tabla[i] != LIBRE && tabla[i] != x) i = (i + 1) % M;
    return i;
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        string orden;
        int x;
        cin >> orden >> x;
        if (orden == "mete") tabla[sitio(x)] = x;
        else cout << (tabla[sitio(x)] == x ? "sí" : "no") << "\n";
    }
}

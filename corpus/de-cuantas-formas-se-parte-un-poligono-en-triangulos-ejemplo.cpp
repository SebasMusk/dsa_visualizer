/* ---
titulo: De cuántas formas se parte un polígono en triángulos
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d cuenta list
entrada: |
  7
salida: |
  42
--- */
// El triángulo que se apoya en un lado fijo tiene la punta en cualquier otro vértice, y deja un polígono a
// cada lado. Se prueban todas las puntas y se multiplica lo que sale de cada uno: son los números de
// Catalan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> formas(n + 1);
    formas[2] = 1;                              // con dos lados no hay nada que partir: una manera
    for (int lados = 3; lados <= n; lados++)
        for (int i = 2; i < lados; i++) formas[lados] += formas[i] * formas[lados + 1 - i];
    cout << formas[n] << "\n";
}

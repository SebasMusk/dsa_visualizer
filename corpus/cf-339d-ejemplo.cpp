/* ---
titulo: Un torneo de OR y XOR que cambia
problema: https://codeforces.com/problemset/problem/339/D
original: Xenia and Bit Operations
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  arbol: segmentos  # 1d hijos1 list
entrada: |
  3 3
  1 6 3 5 2 4 0 7
  1 4
  6 1
  3 3
salida: |
  1
  5
  5
--- */
// Los números son las hojas, y cada piso los junta de dos en dos, con OR o con XOR por turnos.
// Al cambiar una hoja solo hay que rehacer lo que tiene encima.
#include <bits/stdc++.h>
using namespace std;

vector<int> arbol;

void junta(int v, bool con_or) {
    int a = arbol[2 * v], b = arbol[2 * v + 1];
    arbol[v] = con_or ? a | b : a ^ b;
}

int main() {
    int n, m;
    cin >> n >> m;
    int hojas = 1 << n;
    arbol.resize(2 * hojas);
    for (int i = 0; i < hojas; i++) cin >> arbol[hojas + i];
    bool con_or = true;
    for (int piso = hojas / 2; piso >= 1; piso /= 2) {
        for (int v = piso; v < 2 * piso; v++) junta(v, con_or);
        con_or = !con_or;
    }
    while (m--) {
        int p, b;
        cin >> p >> b;
        int v = hojas + p - 1;
        arbol[v] = b;
        con_or = true;
        while (v > 1) {
            v /= 2;
            junta(v, con_or);
            con_or = !con_or;
        }
        cout << arbol[1] << "\n";
    }
}

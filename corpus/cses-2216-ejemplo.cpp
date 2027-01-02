/* ---
titulo: Recoger los números en orden
problema: https://cses.fi/problemset/task/2216
original: Collecting Numbers
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  donde: lista  # 1d list
entrada: |
  6
  4 2 1 5 3 6
salida: |
  3
--- */
// Hace falta otra vuelta cada vez que el siguiente número está a la izquierda del anterior.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> donde(n + 1);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        donde[x] = i;
    }
    int vueltas = 1;
    for (int x = 2; x <= n; x++)
        if (donde[x] < donde[x - 1]) vueltas++;
    cout << vueltas << "\n";
}

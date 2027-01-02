/* ---
titulo: Quién gana con estos movimientos
problema: https://cses.fi/problemset/task/1729
original: Stick Game
tema: combinatoria
nivel: 1
autor: ejemplo
vistas:
  quita: lista  # 1d list
  gana: lista  # 1d list no_enteros
entrada: |
  10 3
  1 3 4
salida: |
  WLWWWWLWLW
--- */
// gana[i]: con i palos, ¿gana el que mueve? Sí, si alguna jugada deja al otro en una posición perdedora.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> quita(k);
    for (int& p : quita) cin >> p;
    vector<bool> gana(n + 1);
    for (int i = 1; i <= n; i++)
        for (int p : quita)
            if (p <= i && !gana[i - p]) gana[i] = true;
    for (int i = 1; i <= n; i++) cout << (gana[i] ? 'W' : 'L');
    cout << "\n";
}

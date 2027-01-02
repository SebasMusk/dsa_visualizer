/* ---
titulo: Una moneda en cada casilla
problema: https://cses.fi/problemset/task/2180
original: Coin Arrangement
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  arriba: lista  # 1d list
  abajo: lista  # 1d list
entrada: |
  5
  0 3 0 1 0
  2 0 1 1 2
salida: |
  4
--- */
// De izquierda a derecha, lo que sobra o falta en cada fila se pasa a la columna siguiente. Pero si en una
// fila sobra y en la otra falta, sale más barato pasarlo de fila.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> arriba(n), abajo(n);
    for (int& v : arriba) cin >> v;
    for (int& v : abajo) cin >> v;
    long long pasos = 0, x = 0, y = 0;          // x, y: lo que sobra arriba y abajo
    for (int i = 0; i < n; i++) {
        x += arriba[i] - 1;
        y += abajo[i] - 1;
        long long k = min(abs(x), abs(y));
        if (x > 0 && y < 0) {
            pasos += k;
            x -= k;
            y += k;
        } else if (x < 0 && y > 0) {
            pasos += k;
            x += k;
            y -= k;
        }
        pasos += abs(x) + abs(y);
    }
    cout << pasos << "\n";
}

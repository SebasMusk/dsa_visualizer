/* ---
titulo: Partir en tramos sin repetidos
problema: https://cses.fi/problemset/task/3190
original: Distinct Values Splits
tema: dp
nivel: 2
autor: ejemplo
vistas:
  formas: lista  # 1d list
  ultimo: mapa  # map mapa
entrada: |
  6
  3 1 3 5 1 2
salida: |
  22
--- */
// formas[i]: maneras de partir los i primeros. El último tramo puede empezar en cualquier sitio desde el que no haya repetidos hasta i: es una ventana, y se lleva sumada.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<long long> formas(n + 1);
    formas[0] = 1;
    map<int, int> ultimo;                       // dónde salió cada número por última vez
    int desde = 1;                              // el primer sitio en el que puede empezar el tramo
    long long ventana = 1;                      // formas[desde-1] + … + formas[i-1]
    for (int i = 1; i <= n; i++) {
        int x;
        cin >> x;
        while (desde <= ultimo[x]) {
            ventana = (ventana - formas[desde - 1] + MOD) % MOD;
            desde++;
        }
        ultimo[x] = i;
        formas[i] = ventana;
        ventana = (ventana + formas[i]) % MOD;
    }
    cout << formas[n] << "\n";
}

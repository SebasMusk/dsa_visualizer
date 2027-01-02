/* ---
titulo: Tramos que suman x
problema: https://cses.fi/problemset/task/1661
original: Subarray Sums II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  veces: mapa  # cuenta map mapa
entrada: |
  6 7
  2 -1 3 5 -2 4
salida: |
  3
--- */
// El tramo (i, j] suma x si pre[j] - x == pre[i]: se cuentan las sumas ya vistas en un map.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    long long x;
    cin >> n >> x;
    map<long long, int> veces;
    veces[0] = 1;                           // el tramo que empieza en el primero
    long long suma = 0, total = 0;
    for (int i = 0; i < n; i++) {
        int a;
        cin >> a;
        suma += a;
        if (veces.count(suma - x)) total += veces[suma - x];
        veces[suma]++;
    }
    cout << total << "\n";
}

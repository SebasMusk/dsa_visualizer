/* ---
titulo: Tramos que suman tanto como miden
problema: https://codeforces.com/problemset/problem/1398/C
original: Good Subarrays
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  cifras: texto  # str texto
  veces: mapa  # cuenta map mapa
entrada: |
  2
  6
  120201
  5
  10111
salida: |
  11
  7
--- */
// Si a cada cifra se le resta 1, esos tramos pasan a sumar 0: empiezan y acaban con la misma suma
// acumulada. Basta con contar cuántas veces ha salido ya cada suma.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n;
        string cifras;
        cin >> n >> cifras;
        map<int, int> veces;
        veces[0] = 1;
        int acumulada = 0;
        long long tramos = 0;
        for (char c : cifras) {
            acumulada += c - '0' - 1;
            tramos += veces[acumulada];
            veces[acumulada]++;
        }
        cout << tramos << "\n";
    }
}

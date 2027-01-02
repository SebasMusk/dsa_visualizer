/* ---
titulo: Ventana que se desliza: cuántos distintos
problema: https://cses.fi/problemset/task/3222
original: Sliding Window Distinct Values
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d list
  veces: mapa  # cuenta map mapa
entrada: |
  8 3
  1 2 3 2 5 2 4 4
salida: |
  3 2 3 2 3 2
--- */
// Se apunta cuántas veces está cada número en la ventana. Solo cambia la cuenta cuando uno llega a 1 o
// vuelve a 0.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    map<int, int> veces;
    int distintos = 0;
    for (int i = 0; i < n; i++) {
        veces[v[i]]++;
        if (veces[v[i]] == 1) distintos++;
        if (i >= k) {
            int sale = v[i - k];
            veces[sale]--;
            if (veces[sale] == 0) distintos--;
        }
        if (i >= k - 1) cout << distintos << " ";
    }
    cout << "\n";
}

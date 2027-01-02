/* ---
titulo: Trozos con como mucho k valores distintos
problema: https://cses.fi/problemset/task/2428
original: Distinct Values Subarrays II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  dentro: mapa  # cuenta map mapa
entrada: |
  7 2
  1 2 1 3 3 1 2
salida: |
  17
--- */
// Al alargar el trozo por la derecha puede sobrar algún valor: se acorta por la izquierda hasta que vuelva a haber k.
// Todos los que empiezan entre i y j, acabando en j, valen.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    map<int, int> dentro;                       // cuántos hay de cada uno en el trozo
    long long total = 0;
    int i = 0;
    for (int j = 0; j < n; j++) {
        dentro[a[j]]++;
        while ((int)dentro.size() > k) {
            if (--dentro[a[i]] == 0) dentro.erase(a[i]);
            i++;
        }
        total += j - i + 1;
    }
    cout << total << "\n";
}

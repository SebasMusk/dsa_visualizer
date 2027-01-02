/* ---
titulo: Trozos sin nada repetido
problema: https://cses.fi/problemset/task/3420
original: Distinct Values Subarrays
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  ultima: mapa  # map mapa
entrada: |
  6
  1 2 1 3 2 2
salida: |
  12
--- */
// Para cada final, el trozo válido más largo empieza justo detrás de la última vez que salió algo de lo
// que hay dentro. Todos los que acaban ahí y empiezan más tarde también valen: se suman de golpe.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    map<int, int> ultima;
    int empieza = 0;
    long long total = 0;
    for (int i = 0; i < n; i++) {
        if (ultima.count(a[i])) empieza = max(empieza, ultima[a[i]] + 1);
        ultima[a[i]] = i;
        total += i - empieza + 1;
    }
    cout << total << "\n";
}

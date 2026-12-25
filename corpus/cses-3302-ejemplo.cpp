/* ---
titulo: Cuántos grupos tienen justo esa media
problema: https://cses.fi/problemset/task/3302
original: Subsets with Fixed Average
tema: dp
nivel: 2
autor: ejemplo
vistas:
  suben: lista  # 1d list
  bajan: lista  # 1d list
entrada: |
  6 4
  2 5 4 3 7 6
salida: |
  9
--- */
// Se le quita la media a cada número: ahora hay que contar los grupos que suman cero. Con los positivos por un lado y los negativos por otro, para cada suma se juntan los grupos de unos y
// de otros; y los que eran iguales a la media doblan las maneras.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n, a;
    cin >> n >> a;
    vector<long long> suben(1, 1), bajan(1, 1);         // cuántos grupos suman s
    long long iguales = 1;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        x -= a;
        if (x == 0) {
            iguales = iguales * 2 % MOD;
            continue;
        }
        vector<long long>& f = x > 0 ? suben : bajan;
        x = abs(x);
        f.resize(f.size() + x);
        for (int s = f.size() - 1; s >= x; s--) f[s] = (f[s] + f[s - x]) % MOD;
    }
    long long total = 0;
    for (size_t s = 0; s < min(suben.size(), bajan.size()); s++) total = (total + suben[s] * bajan[s]) % MOD;
    cout << (total * iguales - 1 + MOD) % MOD << "\n";
}

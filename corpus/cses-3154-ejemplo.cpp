/* ---
titulo: Un sistema de ecuaciones, módulo un primo
problema: https://cses.fi/problemset/task/3154
original: System of Linear Equations
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a[]: rejilla  # 2d dos_indices entre_si filas_enteras intercambia list recorre_fila
  manda: lista  # 1d crece list
  res: lista  # 1d list
entrada: |
  3 3
  1 2 1 8
  1 1 0 3
  2 3 1 11
salida: |
  1000000005 5 0
--- */
// Eliminación de Gauss. En cada columna se busca una fila que tenga algo, se deja en 1 y se usa para poner a cero esa columna en
// las demás. Si al final alguna fila dice 0 = algo, no hay solución; las incógnitas que sobran valen 0.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long inverso(long long a) {
    long long r = 1;
    for (long long b = MOD - 2; b; b /= 2) {
        if (b % 2) r = r * a % MOD;
        a = a * a % MOD;
    }
    return r;
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<long long>> a(n, vector<long long>(m + 1));
    for (auto& fila : a) for (auto& x : fila) cin >> x;
    vector<int> manda;                          // en la fila i, qué incógnita está despejada
    for (int c = 0; c < m && (int)manda.size() < n; c++) {
        int f = manda.size(), p = f;
        while (p < n && !a[p][c]) p++;
        if (p == n) continue;
        swap(a[f], a[p]);
        long long q = inverso(a[f][c]);
        for (auto& x : a[f]) x = x * q % MOD;
        for (int i = 0; i < n; i++) {
            if (i == f || !a[i][c]) continue;
            long long z = a[i][c];
            for (int j = 0; j <= m; j++) a[i][j] = (a[i][j] - z * a[f][j] % MOD + MOD) % MOD;
        }
        manda.push_back(c);
    }
    for (int i = manda.size(); i < n; i++)
        if (a[i][m]) {
            cout << -1 << "\n";
            return 0;
        }
    vector<long long> res(m);
    for (int i = 0; i < (int)manda.size(); i++) res[manda[i]] = a[i][m];
    for (long long x : res) cout << x << " ";
    cout << "\n";
}

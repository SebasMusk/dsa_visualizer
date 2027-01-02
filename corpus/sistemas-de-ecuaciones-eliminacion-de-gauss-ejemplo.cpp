/* ---
titulo: Sistemas de ecuaciones: eliminación de Gauss
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a[]: rejilla  # 2d dos_indices entre_si filas_enteras intercambia list recorre_fila
  donde: lista  # 1d list
entrada: |
  3 3
  2 1 1 4
  1 3 2 5
  1 0 2 6
salida: |
  4 2 1
--- */
// Con cada columna se busca una fila que la tenga (el pivote), se deja a 1 y se borra de todas las demás.
// Aquí módulo 7; en el juez, 10^9 + 7.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 7;

int inverso(int a) {
    int r = 1;
    for (int i = 0; i < MOD - 2; i++) r = r * a % MOD;
    return r;
}

int main() {
    int n, m;
    cin >> n >> m;
    vector<vector<int>> a(n, vector<int>(m + 1));
    for (auto& fila : a)
        for (int& x : fila) cin >> x, x %= MOD;
    vector<int> donde(m, -1);               // en qué fila está el pivote de cada columna
    int f = 0;
    for (int c = 0; c < m && f < n; c++) {
        int p = f;
        while (p < n && a[p][c] == 0) p++;
        if (p == n) continue;
        swap(a[f], a[p]);
        int inv = inverso(a[f][c]);
        for (int& x : a[f]) x = x * inv % MOD;
        for (int i = 0; i < n; i++) {
            if (i == f || a[i][c] == 0) continue;
            int quita = a[i][c];
            for (int j = c; j <= m; j++) a[i][j] = (a[i][j] + (MOD - quita) * a[f][j]) % MOD;
        }
        donde[c] = f++;
    }
    for (int i = f; i < n; i++) {
        if (a[i][m] == 0) continue;
        cout << -1 << "\n";                 // 0 = algo que no es 0: no tiene solución
        return 0;
    }
    for (int c = 0; c < m; c++) cout << (donde[c] == -1 ? 0 : a[donde[c]][m]) << " ";
    cout << "\n";
}

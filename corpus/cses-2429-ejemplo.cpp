/* ---
titulo: Completar un tablero con una A y una B por fila y columna
problema: https://cses.fi/problemset/task/2429
original: Grid Completion
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  fila: rejilla  # 2d dos_indices list
  col: rejilla  # 2d dos_indices list
  faltan: lista  # 1d list
  choca: lista  # 1d cuenta list
  c: rejilla  # 2d dos_indices list
  fact: lista  # 1d list
entrada: |
  4
  .A..
  ....
  B..A
  ....
salida: |
  6
--- */
// Poner las A que faltan es una permutación, y las B, otra. Lo que sale mal son choques: una A donde ya había una B, una B donde había una A, o las dos nuevas en la misma casilla. Se
// restan las que tienen un choque seguro, se suman las de dos…
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<vector<int>> fila(2, vector<int>(n)), col = fila;        // ¿tiene ya su A? ¿y su B?
    int faltan[2] = {n, n};
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (g[i][j] != '.') {
                int c = g[i][j] - 'A';
                fila[c][i] = col[c][j] = 1;
                faltan[c]--;
            }
    int choca[2] = {0, 0}, filas = 0, cols = 0;         // casillas con la otra letra donde esta aún podría caer; filas y columnas sin ninguna
    for (int i = 0; i < n; i++) {
        filas += !fila[0][i] && !fila[1][i];
        cols += !col[0][i] && !col[1][i];
        for (int j = 0; j < n; j++) {
            if (g[i][j] == '.') continue;
            int otra = g[i][j] == 'A' ? 1 : 0;
            choca[otra] += !fila[otra][i] && !col[otra][j];
        }
    }
    vector<vector<long long>> c(n + 1, vector<long long>(n + 1));
    vector<long long> fact(n + 1, 1);
    for (int i = 0; i <= n; i++) {
        if (i) fact[i] = fact[i - 1] * i % MOD;
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    long long total = 0;
    for (int k = 0; k <= min(filas, cols); k++) {       // k casillas en las que caen las dos nuevas
        long long maneras = c[filas][k] * c[cols][k] % MOD * fact[k] % MOD;
        for (int l : {0, 1}) {
            long long s = 0;
            for (int i = 0; i <= choca[l] && i + k <= faltan[l]; i++) {
                long long x = c[choca[l]][i] * fact[faltan[l] - i - k] % MOD;
                s = (s + (i % 2 ? MOD - x : x)) % MOD;
            }
            maneras = maneras * s % MOD;
        }
        total = (total + (k % 2 ? MOD - maneras : maneras)) % MOD;
    }
    cout << total << "\n";
}

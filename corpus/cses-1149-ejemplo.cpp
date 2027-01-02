/* ---
titulo: Cuántas cadenas distintas salen quitando letras
problema: https://cses.fi/problemset/task/1149
original: Distinct Subsequences
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  antes: mapa  # map mapa
entrada: |
  abacba
salida: |
  47
--- */
// Detrás de cada una de las que había se puede poner la letra nueva, o no: el doble. Pero las que ya
// acababan en esa letra salen repetidas, y son tantas como había antes de la última vez que apareció.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    string s;
    cin >> s;
    map<char, long long> antes;             // letra → cuántas había justo antes de su última aparición
    long long total = 1;                    // la vacía
    for (char c : s) {
        long long repetidas = antes[c];
        antes[c] = total;
        total = (2 * total - repetidas + MOD) % MOD;
    }
    cout << (total - 1 + MOD) % MOD << "\n";        // sin contar la vacía
}

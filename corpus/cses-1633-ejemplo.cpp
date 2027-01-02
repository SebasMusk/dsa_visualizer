/* ---
titulo: De cuántas maneras suman n unos dados
problema: https://cses.fi/problemset/task/1633
original: Dice Combinations
tema: dp
nivel: 1
autor: ejemplo
vistas:
  formas: lista  # 1d list
entrada: |
  8
salida: |
  125
--- */
// La última tirada puede ser un 1, un 2… o un 6: se suman las maneras de llegar a lo que falta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int MOD = 1e9 + 7;
    int n;
    cin >> n;
    vector<int> formas(n + 1);
    formas[0] = 1;
    for (int s = 1; s <= n; s++)
        for (int dado = 1; dado <= 6 && dado <= s; dado++)
            formas[s] = (formas[s] + formas[s - dado]) % MOD;
    cout << formas[n] << "\n";
}

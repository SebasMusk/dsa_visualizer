/* ---
titulo: Múltiplos de algún primo: inclusión-exclusión
problema: https://cses.fi/problemset/task/2185
original: Prime Multiples
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  primo: lista  # 1d list
entrada: |
  20 3
  2 5 3
salida: |
  14
--- */
// Se suman los múltiplos de cada primo, se restan los de cada pareja (contados dos veces), se suman los de cada trío…
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    int k;
    cin >> n >> k;
    vector<long long> primo(k);
    for (auto& p : primo) cin >> p;
    long long total = 0;
    for (int grupo = 1; grupo < (1 << k); grupo++) {
        long long quedan = n;                               // n / (el producto de los del grupo), dividiendo por uno cada vez: así no se desborda
        for (int i = 0; i < k; i++)
            if (grupo >> i & 1) quedan /= primo[i];
        if (__builtin_popcount(grupo) % 2) total += quedan;
        else total -= quedan;
    }
    cout << total << "\n";
}

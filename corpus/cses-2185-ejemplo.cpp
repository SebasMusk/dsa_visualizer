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
        long long producto = 1;
        for (int i = 0; i < k; i++)
            if (grupo >> i & 1) producto *= primo[i];       // en el juez hay que parar si pasa de n
        if (__builtin_popcount(grupo) % 2) total += n / producto;
        else total -= n / producto;
    }
    cout << total << "\n";
}

/* ---
titulo: Casi primos: justo dos primos distintos
problema: https://codeforces.com/problemset/problem/26/A
original: Almost Prime
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  primos: lista  # 1d cuenta list
entrada: |
  24
salida: |
  10
--- */
// Como la criba, pero en vez de tachar, cada primo suma 1 a sus múltiplos: queda cuántos primos dividen a cada número.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> primos(n + 1);
    for (int p = 2; p <= n; p++)
        if (primos[p] == 0)
            for (int m = p; m <= n; m += p) primos[m]++;
    cout << count(primos.begin(), primos.end(), 2) << "\n";
}

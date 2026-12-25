/* ---
titulo: El mayor de n caramelos, de media
problema: https://cses.fi/problemset/task/1727
original: Candy Lottery
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  2 6
salida: |
  4.472222
--- */
// P(máximo ≤ x) = (x / k)^n, porque todos tienen que serlo. Restando dos seguidas sale P(máximo = x).
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    double media = 0;
    for (int x = 1; x <= k; x++) {
        double hasta = pow(1.0 * x / k, n), antes = pow(1.0 * (x - 1) / k, n);
        double p = hasta - antes;
        media += x * p;
    }
    printf("%.6f\n", media);
}

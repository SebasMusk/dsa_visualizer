/* ---
titulo: Probabilidad de que n dados sumen entre a y b
problema: https://cses.fi/problemset/task/1725
original: Dice Probability
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  p: lista  # 1d list no_enteros
  nuevo: lista  # 1d cuenta list no_enteros
entrada: |
  2 9 10
salida: |
  0.194444
--- */
// p[s]: probabilidad de llevar s. Cada dado reparte la de cada suma entre las seis siguientes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, a, b;
    cin >> n >> a >> b;
    vector<double> p = {1.0};
    for (int dado = 0; dado < n; dado++) {
        vector<double> nuevo(p.size() + 6);
        for (int s = 0; s < (int)p.size(); s++)
            for (int cara = 1; cara <= 6; cara++) nuevo[s + cara] += p[s] / 6;
        p = nuevo;
    }
    double total = 0;
    for (int s = a; s <= b; s++) total += p[s];
    printf("%.6f\n", total);
}

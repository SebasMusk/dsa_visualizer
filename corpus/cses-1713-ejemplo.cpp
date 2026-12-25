/* ---
titulo: Cuántos divisores tiene
problema: https://cses.fi/problemset/task/1713
original: Counting Divisors
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  x: lista  # 1d list
  divisores: lista  # 1d cuenta list
entrada: |
  4
  16
  17
  18
  36
salida: |
  5
  2
  6
  9
--- */
// Al revés: en vez de buscar los divisores de cada número, cada d se apunta en todos sus múltiplos. Son N/1 + N/2 + N/3 + … vueltas: unas N·log N.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> x(n);
    for (int& v : x) cin >> v;
    int mayor = *max_element(x.begin(), x.end());
    vector<int> divisores(mayor + 1);           // cuántos se han encontrado ya
    for (int d = 1; d <= mayor; d++)
        for (int m = d; m <= mayor; m += d) divisores[m]++;
    for (int v : x) cout << divisores[v] << "\n";
}

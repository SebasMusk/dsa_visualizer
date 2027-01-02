/* ---
titulo: Todos los palos igual de largos
problema: https://cses.fi/problemset/task/1074
original: Stick Lengths
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  p: lista  # 1d list ordena
entrada: |
  5
  2 3 1 5 2
salida: |
  5
--- */
// El que menos cuesta alcanzar es el del medio: moverse de la mediana aleja de la mitad o más.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> p(n);
    for (int& x : p) cin >> x;
    sort(p.begin(), p.end());
    int medio = p[n / 2];
    long long coste = 0;
    for (int x : p) coste += abs(x - medio);
    cout << coste << "\n";
}

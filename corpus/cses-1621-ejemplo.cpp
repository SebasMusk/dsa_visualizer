/* ---
titulo: Cuántos distintos
problema: https://cses.fi/problemset/task/1621
original: Distinct Numbers
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  vistos: lista  # 1d crece set
entrada: |
  8
  3 1 4 1 5 9 3 1
salida: |
  5
--- */
// Un set no guarda repetidos: basta con meterlos todos y ver cuántos hay.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    set<int> vistos;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        vistos.insert(x);
    }
    cout << vistos.size() << "\n";
}

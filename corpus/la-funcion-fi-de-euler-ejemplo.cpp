/* ---
titulo: La función fi de Euler
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  fi: lista  # 1d identidad list raiz_igual
entrada: |
  16
salida: |
  1 1 2 2 4 2 6 4 6 4 10 4 12 6 8 8
--- */
// fi(n): cuántos números hasta n no comparten ningún primo con n. En una criba, cada primo p quita 1 de cada p.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> fi(n + 1);
    iota(fi.begin(), fi.end(), 0);
    for (int p = 2; p <= n; p++) {
        if (fi[p] != p) continue;           // no es primo: ya lo ha tocado otro
        for (int m = p; m <= n; m += p) fi[m] -= fi[m] / p;
    }
    for (int i = 1; i <= n; i++) cout << fi[i] << " ";
    cout << "\n";
}

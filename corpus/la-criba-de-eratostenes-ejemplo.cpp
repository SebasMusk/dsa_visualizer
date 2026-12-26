/* ---
titulo: La criba de Eratóstenes
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  es_primo: lista  # 1d list no_enteros
entrada: |
  30
salida: |
  2 3 5 7 11 13 17 19 23 29
--- */
// De cada primo se tachan sus múltiplos. Se empieza en p·p: los menores ya los ha tachado un primo más
// pequeño.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<bool> es_primo(n + 1, true);
    es_primo[0] = es_primo[1] = false;
    for (int p = 2; p * p <= n; p++)
        if (es_primo[p])
            for (int m = p * p; m <= n; m += p) es_primo[m] = false;
    for (int x = 2; x <= n; x++)
        if (es_primo[x]) cout << x << " ";
    cout << "\n";
}

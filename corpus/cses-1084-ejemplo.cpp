/* ---
titulo: Pisos y solicitantes
problema: https://cses.fi/problemset/task/1084
original: Apartments
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  quiere: lista  # 1d list ordena
  piso: lista  # 1d list ordena
entrada: |
  5 4 5
  60 45 80 60 72
  30 60 75 84
salida: |
  3
--- */
// Con las dos listas ordenadas, dos punteros: avanza el que se queda corto.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, k;
    cin >> n >> m >> k;
    vector<int> quiere(n), piso(m);
    for (int& x : quiere) cin >> x;
    for (int& x : piso) cin >> x;
    sort(quiere.begin(), quiere.end());
    sort(piso.begin(), piso.end());
    int i = 0, j = 0, dados = 0;
    while (i < n && j < m) {
        if (piso[j] < quiere[i] - k) j++;   // demasiado pequeño para todos los que quedan
        else if (piso[j] > quiere[i] + k) i++;
        else dados++, i++, j++;
    }
    cout << dados << "\n";
}

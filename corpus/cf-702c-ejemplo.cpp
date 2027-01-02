/* ---
titulo: Antenas para todos los pueblos
problema: https://codeforces.com/problemset/problem/702/C
original: Cellular Network
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  pueblo: lista  # 1d list
  antena: lista  # 1d list seguidos
entrada: |
  6 3
  1 4 6 10 15 16
  3 9 13
salida: |
  3
--- */
// Todo viene ordenado, así que la antena más cercana a cada pueblo nunca queda antes que la del anterior: j solo avanza.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> pueblo(n), antena(m);
    for (int& x : pueblo) cin >> x;
    for (int& x : antena) cin >> x;
    int radio = 0, j = 0;
    for (int i = 0; i < n; i++) {
        while (j + 1 < m && abs(antena[j + 1] - pueblo[i]) <= abs(antena[j] - pueblo[i])) j++;
        radio = max(radio, abs(antena[j] - pueblo[i]));
    }
    cout << radio << "\n";
}

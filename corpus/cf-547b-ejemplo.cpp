/* ---
titulo: El mejor mínimo para cada tamaño de grupo
problema: https://codeforces.com/problemset/problem/547/B
original: Mike and Feet
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  mejor: lista  # 1d list seguidos
entrada: |
  7
  2 5 4 6 3 7 1
salida: |
  7 4 4 3 3 2 1
--- */
// Cada uno es el más bajo en un tramo que llega hasta el primer menor de cada lado: los dos salen con una pila.
// Si su tramo mide t, su altura sirve para los grupos de t, y también para los más pequeños.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n), izq(n, -1), der(n, n), pila, mejor(n + 2);
    for (int& x : a) cin >> x;
    for (int i = 0; i < n; i++) {
        while (!pila.empty() && a[pila.back()] >= a[i]) {
            der[pila.back()] = i;
            pila.pop_back();
        }
        if (!pila.empty()) izq[i] = pila.back();
        pila.push_back(i);
    }
    for (int i = 0; i < n; i++) {
        int t = der[i] - izq[i] - 1;
        mejor[t] = max(mejor[t], a[i]);
    }
    for (int t = n - 1; t >= 1; t--) mejor[t] = max(mejor[t], mejor[t + 1]);
    for (int t = 1; t <= n; t++) cout << mejor[t] << " ";
}

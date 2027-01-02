/* ---
titulo: Ordenar contando
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  cuenta: lista  # 1d cuenta list
  ordenada: lista  # 1d crece list
entrada: |
  9
  3 1 4 1 5 2 3 5 3
salida: |
  1 1 2 3 3 3 4 5 5
--- */
// Si los números son pequeños no hace falta comparar: basta con contar cuántos hay de cada uno.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    vector<int> cuenta(*max_element(a.begin(), a.end()) + 1);
    for (int x : a) cuenta[x]++;
    vector<int> ordenada;
    for (int x = 0; x < (int)cuenta.size(); x++)
        for (int k = 0; k < cuenta[x]; k++) ordenada.push_back(x);
    for (int x : ordenada) cout << x << " ";
    cout << "\n";
}

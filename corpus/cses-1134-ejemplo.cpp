/* ---
titulo: Del código de Prüfer al árbol
problema: https://cses.fi/problemset/task/1134
original: Prüfer Code
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  codigo: lista  # 1d list
  veces: lista  # 1d cuenta list
  hojas: lista  # 1d crece set
entrada: |
  6
  3 1 3 5
salida: |
  2 3
  4 1
  1 3
  3 5
  5 6
--- */
// Cada nodo sale en el código tantas veces como vecinos tiene, menos una. Así se sabe quiénes son hojas: la menor va unida al primero del código. Se quitan
// las dos cosas, y puede que aparezca una hoja nueva.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> codigo(n - 2), veces(n + 1);
    for (int& x : codigo) {
        cin >> x;
        veces[x]++;
    }
    set<int> hojas;
    for (int u = 1; u <= n; u++) if (!veces[u]) hojas.insert(u);
    for (int x : codigo) {
        int hoja = *hojas.begin();
        hojas.erase(hojas.begin());
        cout << hoja << " " << x << "\n";
        if (--veces[x] == 0) hojas.insert(x);
    }
    cout << *hojas.begin() << " " << *hojas.rbegin() << "\n";       // las dos últimas, entre sí
}

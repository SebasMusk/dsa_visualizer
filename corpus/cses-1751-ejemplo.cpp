/* ---
titulo: Cuántos planetas se visitan
problema: https://cses.fi/problemset/task/1751
original: Planets Cycles
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  sig: funcional  # 1d al_padre leida list salta todos_saltan
  cuenta: lista  # 1d list
  paso: lista  # 1d list
  viaje: pila  # 1d crece list mengua solo_el_final
entrada: |
  8
  2 4 3 5 2 3 6 7
salida: |
  4 3 1 3 3 2 3 4
--- */
// Siguiendo las flechas siempre se acaba en un ciclo. Todos los de un ciclo cuentan lo que mide;
// los que caen en él, uno más que el siguiente.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> sig, cuenta, paso;              // paso: en qué momento de este viaje se ha pisado

int main() {
    cin >> n;
    sig.resize(n + 1);
    cuenta.resize(n + 1);
    paso.resize(n + 1);
    for (int u = 1; u <= n; u++) cin >> sig[u];
    for (int s = 1; s <= n; s++) {
        if (cuenta[s]) continue;
        vector<int> viaje;
        int u = s;
        while (!paso[u]) {
            viaje.push_back(u);
            paso[u] = viaje.size();
            u = sig[u];
        }
        if (!cuenta[u]) {                   // el viaje se ha mordido la cola en u: ciclo nuevo
            int largo = viaje.size() - paso[u] + 1;
            for (int i = 0; i < largo; i++) {
                cuenta[viaje.back()] = largo;
                viaje.pop_back();
            }
        }
        while (!viaje.empty()) {
            int v = viaje.back();
            viaje.pop_back();
            cuenta[v] = cuenta[sig[v]] + 1;
        }
    }
    for (int u = 1; u <= n; u++) cout << cuenta[u] << " ";
    cout << "\n";
}

/* ---
titulo: Ordenar en dos rondas de intercambios a la vez
problema: https://cses.fi/problemset/task/1698
original: Swap Round Sorting
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  x: funcional  # 1d leida list salta todos_saltan
  rondas: rejilla  # 2d fila_crece filas_ajenas recorre_fila weighted_adj
  visto: lista  # 1d list no_enteros
  ciclo: lista  # 1d crece list
entrada: |
  7
  4 7 3 6 2 1 5
salida: |
  2
  2
  1 6
  2 5
  2
  4 6
  7 5
--- */
// Una permutación son ciclos, y girar un ciclo un puesto es lo mismo que darle la vuelta dos veces: cada vuelta son intercambios que no se pisan. Por eso siempre bastan dos rondas; y una,
// si cada uno está en el sitio del otro.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> x(n + 1);
    for (int i = 1; i <= n; i++) cin >> x[i];
    vector<pair<int, int>> rondas[2];
    vector<bool> visto(n + 1);
    bool de_dos = true;                         // ¿son todos los ciclos de uno o de dos?
    for (int i = 1; i <= n; i++) {
        vector<int> ciclo;
        for (int j = i; !visto[j]; j = x[j]) {
            visto[j] = true;
            ciclo.push_back(j);
        }
        int k = ciclo.size();
        if (k > 2) de_dos = false;
        for (int a = 0, b = k - 1; a < b; a++, b--) rondas[0].push_back({ciclo[a], ciclo[b]});
        for (int a = 1, b = k - 1; a < b; a++, b--) rondas[1].push_back({ciclo[a], ciclo[b]});
    }
    int cuantas = rondas[0].empty() ? 0 : de_dos ? 1 : 2;
    cout << cuantas << "\n";
    for (int i = 0; i < cuantas; i++) {
        cout << rondas[i].size() << "\n";
        for (auto [a, b] : rondas[i]) cout << a << " " << b << "\n";
    }
}

/* ---
titulo: Cuatro maneras de ordenar, y cuánto cuesta cada una
problema: https://cses.fi/problemset/task/1162
original: Sorting Methods
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
  p: funcional  # 1d leida list salta todos_saltan
  bit: fenwick  # 1d cuenta list lowbit1
  fin: lista  # 1d crece list
  visto: lista  # 1d list no_enteros
entrada: |
  6
  3 5 1 6 2 4
salida: |
  7 3 3 4
--- */
// Cambiando vecinos, hay que deshacer cada inversión. Cambiando dos cualesquiera, n menos los ciclos. Moviendo uno a donde sea, se quedan quietos los de la subsecuencia creciente
// más larga. Y mandándolos al principio, los últimos que ya estén en orden: n, n-1, n-2…
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> p(n + 1), bit(n + 1), fin;
    vector<bool> visto(n + 1);
    for (int i = 1; i <= n; i++) cin >> p[i];

    long long inversiones = 0;
    for (int i = 1; i <= n; i++) {
        int menores = 0;                                // de los que tiene delante
        for (int k = p[i]; k > 0; k -= k & -k) menores += bit[k];
        for (int k = p[i]; k <= n; k += k & -k) bit[k]++;
        inversiones += i - 1 - menores;
    }
    int ciclos = 0;
    for (int i = 1; i <= n; i++) {
        if (visto[i]) continue;
        ciclos++;
        for (int j = i; !visto[j]; j = p[j]) visto[j] = true;
    }
    for (int i = 1; i <= n; i++) {                      // fin[k]: en qué acaba la mejor de k + 1
        auto it = lower_bound(fin.begin(), fin.end(), p[i]);
        if (it == fin.end()) fin.push_back(p[i]);
        else *it = p[i];
    }
    int quietos = 0;
    for (int i = n; i >= 1; i--)
        if (p[i] == n - quietos) quietos++;
    cout << inversiones << " " << n - ciclos << " " << n - fin.size() << " " << n - quietos << "\n";
}

/* ---
titulo: Películas para k amigos
problema: https://cses.fi/problemset/task/1632
original: Movie Festival II
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  peli: lista  # 2d ordena parejas tuple_list
  libre: lista  # 1d crece set
entrada: |
  6 2
  1 5
  8 10
  3 6
  2 9
  6 8
  4 7
salida: |
  4
--- */
// Por orden de final, como con uno solo. De los amigos que ya estén libres va el que se liberó más tarde: los que llevan
// más rato sin hacer nada sirven también para las que empiezan antes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<pair<int, int>> peli(n);             // (final, principio)
    for (auto& [fin, ini] : peli) cin >> ini >> fin;
    sort(peli.begin(), peli.end());
    multiset<int> libre;                        // cuándo acaba lo que está viendo cada uno
    for (int i = 0; i < k; i++) libre.insert(0);
    int vistas = 0;
    for (auto [fin, ini] : peli) {
        auto it = libre.upper_bound(ini);
        if (it == libre.begin()) continue;      // todos están ocupados
        libre.erase(prev(it));
        libre.insert(fin);
        vistas++;
    }
    cout << vistas << "\n";
}

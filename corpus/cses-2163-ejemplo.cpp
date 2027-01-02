/* ---
titulo: Josefo con un set que sabe contar
problema: https://cses.fi/problemset/task/2163
original: Josephus Problem II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  corro: lista  # 1d crece set
entrada: |
  7 2
salida: |
  3 6 2 7 5 1 4
--- */
// El tree de pb_ds es un set que además dice quién está en la posición k. Así no hay que ir pasando de uno en uno.
#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
using namespace std;
using namespace __gnu_pbds;

typedef tree<int, null_type, less<int>, rb_tree_tag, tree_order_statistics_node_update> Set;

int main() {
    int n, k;
    cin >> n >> k;
    Set corro;
    for (int i = 1; i <= n; i++) corro.insert(i);
    int pos = 0;
    while (!corro.empty()) {
        pos = (pos + k) % corro.size();
        auto fuera = corro.find_by_order(pos);
        cout << *fuera << " ";
        corro.erase(fuera);
    }
}

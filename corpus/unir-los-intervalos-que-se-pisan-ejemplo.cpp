/* ---
titulo: Unir los intervalos que se pisan
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  intervalos: intervalos  # 2d intervalos ordena parejas tuple_list
  unidos: intervalos  # 2d crece intervalos parejas tuple_list
entrada: |
  6
  8 10
  1 3
  2 6
  15 18
  9 12
  17 20
salida: |
  1 6
  8 12
  15 20
--- */
// Ordenados por dónde empiezan, cada uno o empieza dentro del último, y lo alarga, o ya queda aparte.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> intervalos(n);
    for (auto& [l, r] : intervalos) cin >> l >> r;
    sort(intervalos.begin(), intervalos.end());
    vector<pair<int, int>> unidos;
    for (auto [l, r] : intervalos) {
        if (!unidos.empty() && l <= unidos.back().second) unidos.back().second = max(unidos.back().second, r);
        else unidos.push_back({l, r});
    }
    for (auto [l, r] : unidos) cout << l << " " << r << "\n";
}

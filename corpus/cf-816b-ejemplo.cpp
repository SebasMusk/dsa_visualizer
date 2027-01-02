/* ---
titulo: Temperaturas que gustan a bastantes: diferencias
problema: https://codeforces.com/problemset/problem/816/B
original: Karen and Coffee
tema: rangos
nivel: 2
autor: ejemplo
vistas:
  recetas: lista  # 2d parejas tuple_list
  preguntas: lista  # 2d parejas tuple_list
  admiten: lista  # 1d cuenta list
  buenas: lista  # 1d list
entrada: |
  3 2 3
  2 6
  4 9
  7 8
  1 5
  4 8
  9 10
salida: |
  2
  5
  0
--- */
// Cada receta suma 1 donde empieza su rango y resta 1 donde acaba. Al acumular sale cuántas admiten cada temperatura,
// y con otra suma acumulada, cuántas temperaturas buenas hay en cualquier tramo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k, q, tope = 0;
    cin >> n >> k >> q;
    vector<pair<int, int>> recetas(n), preguntas(q);
    for (auto& [a, b] : recetas) cin >> a >> b, tope = max(tope, b);
    for (auto& [a, b] : preguntas) cin >> a >> b, tope = max(tope, b);
    vector<int> admiten(tope + 2), buenas(tope + 1);
    for (auto [a, b] : recetas) {
        admiten[a]++;
        admiten[b + 1]--;
    }
    for (int t = 1; t <= tope; t++) {
        admiten[t] += admiten[t - 1];
        buenas[t] = buenas[t - 1] + (admiten[t] >= k);
    }
    for (auto [a, b] : preguntas) cout << buenas[b] - buenas[a - 1] << "\n";
}

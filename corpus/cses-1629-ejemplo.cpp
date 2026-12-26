/* ---
titulo: Cuántas películas enteras
problema: https://cses.fi/problemset/task/1629
original: Movie Festival
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  pelis: intervalos  # 2d intervalos ordena parejas tuple_list
entrada: |
  7
  3 5
  4 9
  5 8
  1 4
  8 10
  6 7
  9 12
salida: |
  3
--- */
// De las que se pueden ver, la que antes acaba: es la que más sitio deja a las demás.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> pelis(n);
    for (auto& [fin, inicio] : pelis) cin >> inicio >> fin;
    sort(pelis.begin(), pelis.end());       // por hora de fin
    int libre = 0, vistas = 0;
    for (auto [fin, inicio] : pelis) {
        if (inicio >= libre) {
            vistas++;
            libre = fin;
        }
    }
    cout << vistas << "\n";
}

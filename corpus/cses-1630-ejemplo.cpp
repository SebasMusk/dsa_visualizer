/* ---
titulo: Tareas y fechas de entrega
problema: https://cses.fi/problemset/task/1630
original: Tasks and Deadlines
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  tareas: lista  # 2d ordena parejas tuple_list
entrada: |
  4
  6 10
  2 12
  5 9
  3 8
salida: |
  6
--- */
// Las fechas dan igual: lo que se pierde es la suma de las horas de fin, y es mínima haciendo antes las
// cortas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<int, int>> tareas(n);
    for (auto& [dura, entrega] : tareas) cin >> dura >> entrega;
    sort(tareas.begin(), tareas.end());
    long long hora = 0, premio = 0;
    for (auto [dura, entrega] : tareas) {
        hora += dura;
        premio += entrega - hora;
    }
    cout << premio << "\n";
}

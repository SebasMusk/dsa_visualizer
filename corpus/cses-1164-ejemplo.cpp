/* ---
titulo: Habitaciones de hotel
problema: https://cses.fi/problemset/task/1164
original: Room Allocation
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  clientes: rejilla  # 2d dos_indices list ordena
  ocupadas: prioridad  # 2d heap mengua parejas
  habitacion: lista  # 1d list
entrada: |
  6
  1 2
  2 4
  4 4
  5 9
  3 6
  7 8
salida: |
  3
  1 2 3 2 1 3
--- */
// Por orden de llegada. Si la habitación que antes se queda libre ya lo está, se aprovecha; si no, hace falta otra.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<array<int, 3>> clientes(n);
    for (int i = 0; i < n; i++) {
        cin >> clientes[i][0] >> clientes[i][1];
        clientes[i][2] = i;
    }
    sort(clientes.begin(), clientes.end());
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> ocupadas;     // cuándo se va, habitación
    vector<int> habitacion(n);
    int total = 0;
    for (auto [llega, sale, i] : clientes) {
        if (!ocupadas.empty() && ocupadas.top().first < llega) {
            habitacion[i] = ocupadas.top().second;
            ocupadas.pop();
        } else habitacion[i] = ++total;
        ocupadas.push({sale, habitacion[i]});
    }
    cout << total << "\n";
    for (int h : habitacion) cout << h << " ";
    cout << "\n";
}

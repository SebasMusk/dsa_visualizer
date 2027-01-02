/* ---
titulo: Repartir tareas con el menor coste: el algoritmo húngaro
problema: https://cses.fi/problemset/task/2129
original: Task Assignment
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  fila: lista  # 1d cuenta list
  col: lista  # 1d list
  de: lista  # 1d list
  falta: lista  # 1d list
  antes: lista  # 1d al_padre list salta
  hecha: lista  # 1d list no_enteros
entrada: |
  3
  4 2 8
  4 3 7
  3 1 6
salida: |
  12
  2 1
  1 2
  3 3
--- */
// Entran los empleados de uno en uno. Cada fila y cada columna tienen un precio, y solo se usan casillas que cuestan justo la suma de los dos. Si el
// nuevo no encuentra hueco, se busca como en Dijkstra a quién mover, cambiando los precios lo mínimo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<vector<int>> c(n + 1, vector<int>(n + 1));
    for (int i = 1; i <= n; i++) for (int j = 1; j <= n; j++) cin >> c[i][j];
    vector<int> fila(n + 1), col(n + 1);        // los precios
    vector<int> de(n + 1);                      // de quién es la tarea j; la 0 es la del que acaba de llegar
    for (int i = 1; i <= n; i++) {
        vector<int> falta(n + 1, INT_MAX), antes(n + 1);        // cuánto falta para poder usar j, y desde qué tarea se llega
        vector<bool> hecha(n + 1);
        int j = 0;
        de[0] = i;
        while (de[j]) {                         // hasta dar con una tarea libre
            hecha[j] = true;
            int sig = 0, menos = INT_MAX;
            for (int k = 1; k <= n; k++) {
                if (hecha[k]) continue;
                int x = c[de[j]][k] - fila[de[j]] - col[k];
                if (x < falta[k]) falta[k] = x, antes[k] = j;
                if (falta[k] < menos) menos = falta[k], sig = k;
            }
            for (int k = 0; k <= n; k++) {
                if (hecha[k]) fila[de[k]] += menos, col[k] -= menos;
                else falta[k] -= menos;
            }
            j = sig;
        }
        while (j) {                             // cada uno pasa a la tarea a la que se llegó desde la suya
            de[j] = de[antes[j]];
            j = antes[j];
        }
    }
    int total = 0;
    for (int j = 1; j <= n; j++) total += c[de[j]][j];
    cout << total << "\n";
    for (int j = 1; j <= n; j++) cout << de[j] << " " << j << "\n";
}

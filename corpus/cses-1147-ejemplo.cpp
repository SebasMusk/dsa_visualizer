/* ---
titulo: El rectángulo libre más grande del bosque
problema: https://cses.fi/problemset/task/1147
original: Maximum Building I
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  alto: lista  # 1d list
  pila: pila  # 1d mengua stack
entrada: |
  4 6
  ...*..
  .*....
  ......
  *...*.
salida: |
  8
--- */
// Fila a fila, cuánto se puede subir desde cada columna sin dar con un árbol. Con esas alturas, el rectángulo más grande que se apoya en la fila sale con una pila.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto& fila : g) cin >> fila;
    vector<int> alto(m + 1);                            // la última, siempre a cero, vacía la pila
    int mejor = 0;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) alto[j] = g[i][j] == '.' ? alto[j] + 1 : 0;
        stack<int> pila;
        for (int j = 0; j <= m; j++) {
            while (!pila.empty() && alto[pila.top()] >= alto[j]) {
                int h = alto[pila.top()];
                pila.pop();
                int izq = pila.empty() ? 0 : pila.top() + 1;
                mejor = max(mejor, h * (j - izq));
            }
            pila.push(j);
        }
    }
    cout << mejor << "\n";
}

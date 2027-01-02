/* ---
titulo: Cuántos sitios hay para un edificio de cada tamaño
problema: https://cses.fi/problemset/task/1148
original: Maximum Building II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  sitios: rejilla  # 2d cuenta dos_indices list seguidos
  alto: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
entrada: |
  3 4
  ..*.
  ....
  .*..
salida: |
  10 5 2 1
  6 2 0 0
  2 0 0 0
--- */
// Fila a fila, una pila da los huecos que no se pueden ensanchar: uno de w columnas que vale para las alturas de menor + 1 a h. Se apunta al principio y al final de esas alturas, y las
// sumas acumuladas hacen lo demás: en un hueco de w columnas, un edificio de ancho a cabe en w - a + 1 sitios.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<string> g(n);
    for (auto& fila : g) cin >> fila;
    vector<vector<long long>> sitios(n + 2, vector<long long>(m + 2));
    vector<int> alto(m + 2);                            // con un cero en cada punta
    for (int i = 0; i < n; i++) {
        for (int j = 1; j <= m; j++) alto[j] = g[i][j - 1] == '.' ? alto[j] + 1 : 0;
        vector<int> pila = {0};
        for (int j = 1; j <= m + 1; j++) {
            while (alto[pila.back()] > alto[j]) {
                int h = alto[pila.back()];
                pila.pop_back();
                int ancho = j - pila.back() - 1, menor = max(alto[pila.back()], alto[j]);
                sitios[h][ancho]++;
                sitios[menor][ancho]--;
            }
            pila.push_back(j);
        }
    }
    for (int h = n; h >= 1; h--)                        // lo que vale para una altura, vale para las menores
        for (int a = 1; a <= m; a++) sitios[h][a] += sitios[h + 1][a];
    for (int h = 1; h <= n; h++)
        for (int vez = 0; vez < 2; vez++)
            for (int a = m; a >= 1; a--) sitios[h][a] += sitios[h][a + 1];
    for (int h = 1; h <= n; h++) {
        for (int a = 1; a <= m; a++) cout << sitios[h][a] << " ";
        cout << "\n";
    }
}

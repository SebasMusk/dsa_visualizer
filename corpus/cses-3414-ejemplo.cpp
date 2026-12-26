/* ---
titulo: Rectángulos de una sola letra
problema: https://cses.fi/problemset/task/3414
original: Filled Subgrid Count II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  alto: lista  # 1d list
  cuantos: lista  # 1d cuenta list
  pila: pila  # 1d crece list mengua solo_el_final
  acaban: lista  # 1d list
entrada: |
  4 2
  AABB
  AAAB
  AAAB
  BAAA
salida: |
  40
  9
--- */
// Fila a fila, cuánto sube la misma letra en cada columna. Los rectángulos que acaban en una casilla son los que acababan en la última columna más baja, alargados, más los
// que tienen justo su altura. Esa columna más baja la dice una pila.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    vector<int> alto(n);
    vector<long long> cuantos(k);
    for (int i = 0; i < n; i++) {
        vector<int> pila;                       // columnas de este trozo de fila, cada vez más altas
        vector<long long> acaban(n);
        int empieza = 0;
        for (int j = 0; j < n; j++) {
            alto[j] = i && g[i - 1][j] == g[i][j] ? alto[j] + 1 : 1;
            if (j && g[i][j] != g[i][j - 1]) {  // cambia la letra
                pila.clear();
                empieza = j;
            }
            while (!pila.empty() && alto[pila.back()] >= alto[j]) pila.pop_back();
            if (pila.empty()) acaban[j] = (long long)alto[j] * (j - empieza + 1);
            else acaban[j] = acaban[pila.back()] + (long long)alto[j] * (j - pila.back());
            pila.push_back(j);
            cuantos[g[i][j] - 'A'] += acaban[j];
        }
    }
    for (long long x : cuantos) cout << x << "\n";
}

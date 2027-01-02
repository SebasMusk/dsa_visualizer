/* ---
titulo: Bajar de montaña en montaña
problema: https://cses.fi/problemset/task/3314
original: Mountain Range
tema: dp
nivel: 3
autor: ejemplo
vistas:
  alto: lista  # 1d list
  izq: lista  # 1d list
  der: lista  # 1d list
  pila: pila  # 1d crece list mengua solo_el_final
  orden: lista  # 1d identidad list ordena
  st: segmentos  # 1d hijos1 list
entrada: |
  8
  20 15 17 35 25 40 12 19
salida: |
  5
--- */
// Desde una se llega a todas las que tiene a cada lado hasta la primera igual o más alta. De más baja a más alta, cada una
// mira la mejor ruta que hay en su tramo: para eso, un árbol de segmentos con el máximo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> alto(n), izq(n), der(n), pila;
    for (int& h : alto) cin >> h;
    for (int i = 0; i < n; i++) {               // hasta dónde se ve por cada lado
        while (!pila.empty() && alto[pila.back()] < alto[i]) pila.pop_back();
        izq[i] = pila.empty() ? 0 : pila.back() + 1;
        pila.push_back(i);
    }
    pila.clear();
    for (int i = n - 1; i >= 0; i--) {
        while (!pila.empty() && alto[pila.back()] < alto[i]) pila.pop_back();
        der[i] = pila.empty() ? n - 1 : pila.back() - 1;
        pila.push_back(i);
    }
    vector<int> orden(n), st(2 * n);
    iota(orden.begin(), orden.end(), 0);
    sort(orden.begin(), orden.end(), [&](int a, int b) { return alto[a] < alto[b]; });
    for (int i : orden) {
        int mejor = 0;
        for (int l = izq[i] + n, r = der[i] + n + 1; l < r; l /= 2, r /= 2) {
            if (l % 2) mejor = max(mejor, st[l++]);
            if (r % 2) mejor = max(mejor, st[--r]);
        }
        int p = i + n;
        st[p] = mejor + 1;
        for (p /= 2; p >= 1; p /= 2) st[p] = max(st[2 * p], st[2 * p + 1]);
    }
    cout << *max_element(st.begin(), st.end()) << "\n";
}

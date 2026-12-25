/* ---
titulo: El cartel más grande de la valla
problema: https://cses.fi/problemset/task/1142
original: Advertisement
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  h: barras  # 1d crece list
  pila: pila  # 1d mengua stack
entrada: |
  8
  4 1 5 3 3 2 4 1
salida: |
  10
--- */
// Pila con alturas crecientes. Al llegar una más baja, las de arriba ya no pueden crecer: se cierra su rectángulo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> h(n);
    for (auto& x : h) cin >> x;
    h.push_back(0);                         // al final, para vaciar la pila
    stack<int> pila;
    long long mejor = 0;
    for (int i = 0; i <= n; i++) {
        while (!pila.empty() && h[pila.top()] >= h[i]) {
            long long alto = h[pila.top()];
            pila.pop();
            int izq = pila.empty() ? 0 : pila.top() + 1;
            mejor = max(mejor, alto * (i - izq));
        }
        pila.push(i);
    }
    cout << mejor << "\n";
}

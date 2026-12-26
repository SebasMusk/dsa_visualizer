/* ---
titulo: Todos los subconjuntos
tema: completa
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  elegidos: lista  # 1d crece list mengua
entrada: |
  3
  4 7 9
salida: |
  []
  [9]
  [7]
  [7, 9]
  [4]
  [4, 9]
  [4, 7]
  [4, 7, 9]
--- */
// Cada elemento tiene dos caminos: quedarse fuera o entrar. Con n elementos, 2^n subconjuntos.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> a, elegidos;

void escribe() {
    cout << "[";
    for (int i = 0; i < (int)elegidos.size(); i++) cout << (i ? ", " : "") << elegidos[i];
    cout << "]\n";
}

void decide(int i) {
    if (i == n) {
        escribe();
        return;
    }
    decide(i + 1);                  // sin a[i]
    elegidos.push_back(a[i]);
    decide(i + 1);                  // con a[i]
    elegidos.pop_back();            // y se deja todo como estaba
}

int main() {
    cin >> n;
    a.resize(n);
    for (int& x : a) cin >> x;
    decide(0);
}

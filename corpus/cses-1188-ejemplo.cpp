/* ---
titulo: La racha más larga, cambiando bits
problema: https://cses.fi/problemset/task/1188
original: Bit Inversions
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  cortes: lista  # 1d crece set
  largos: lista  # 1d crece set
entrada: |
  00110100
  4
  4 5 1 7
salida: |
  2 2 2 3
--- */
// Se guardan los cortes, que son los sitios donde el bit cambia, y lo que mide cada racha. Al cambiar un bit, los dos cortes que tiene a los lados aparecen o desaparecen.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    int m;
    cin >> s >> m;
    int n = s.size();
    set<int> cortes = {0, n};
    multiset<int> largos = {n};
    auto alterna = [&](int p) {                         // quita el corte de p o, si no lo hay, lo pone
        if (p == 0 || p == n) return;
        auto sig = cortes.upper_bound(p), ant = prev(cortes.lower_bound(p));
        int entero = *sig - *ant, izq = p - *ant, der = *sig - p;
        if (cortes.erase(p)) {
            largos.erase(largos.find(izq));
            largos.erase(largos.find(der));
            largos.insert(entero);
        } else {
            cortes.insert(p);
            largos.erase(largos.find(entero));
            largos.insert(izq);
            largos.insert(der);
        }
    };
    for (int i = 1; i < n; i++)
        if (s[i] != s[i - 1]) alterna(i);
    while (m--) {
        int x;
        cin >> x;
        alterna(x - 1);
        alterna(x);
        cout << *largos.rbegin() << " ";
    }
    cout << "\n";
}

/* ---
titulo: Ordenar por mezcla
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  aux: lista  # 1d crece list
entrada: |
  8
  5 2 9 1 7 3 8 4
salida: |
  1 2 3 4 5 7 8 9
--- */
// Se parte en dos, se ordena cada mitad (de la misma manera) y se mezclan: siempre sale el menor de los dos primeros. Como solo se parte log n veces, cuesta n · log n.
#include <bits/stdc++.h>
using namespace std;

void ordena(vector<int>& v, int l, int r) {
    if (r - l <= 1) return;
    int m = (l + r) / 2;
    ordena(v, l, m);
    ordena(v, m, r);
    vector<int> aux;
    int i = l, j = m;
    while (i < m || j < r) {
        if (j == r || (i < m && v[i] <= v[j])) aux.push_back(v[i++]);
        else aux.push_back(v[j++]);
    }
    for (int k = l; k < r; k++) v[k] = aux[k - l];
}

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    ordena(a, 0, n);
    for (int x : a) cout << x << " ";
    cout << "\n";
}

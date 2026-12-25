/* ---
titulo: Cuántos distintos hay desde aquí hasta el final
problema: https://codeforces.com/problemset/problem/368/B
original: Sereja and Suffixes
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  distintos: lista  # 1d list
  vistos: lista  # 1d crece set
entrada: |
  8 3
  4 1 7 1 4 2 7 2
  1
  4
  7
salida: |
  4
  4
  2
--- */
// De derecha a izquierda se van metiendo en un set: su tamaño al pasar por i es la respuesta para i.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> a(n + 1), distintos(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    set<int> vistos;
    for (int i = n; i >= 1; i--) {
        vistos.insert(a[i]);
        distintos[i] = vistos.size();
    }
    while (m--) {
        int l;
        cin >> l;
        cout << distintos[l] << "\n";
    }
}

/* ---
titulo: Búsqueda binaria
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  10 21
  1 3 4 8 10 13 17 21 21 30
salida: |
  Está en la posición 7
--- */
// La primera posición con a[i] >= x. En cada paso se descarta la mitad de lo que queda.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& y : a) cin >> y;
    int l = 0, r = n;                       // la respuesta está en [l, r]
    while (l < r) {
        int m = (l + r) / 2;
        if (a[m] >= x) r = m;
        else l = m + 1;
    }
    if (l < n && a[l] == x) cout << "Está en la posición " << l << "\n";
    else cout << "No está\n";
}

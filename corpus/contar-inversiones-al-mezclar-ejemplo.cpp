/* ---
titulo: Contar inversiones al mezclar
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  junto: lista  # 1d crece list
entrada: |
  6
  5 2 6 1 3 4
salida: |
  8
--- */
// Parejas mal colocadas. Al mezclar dos mitades ordenadas, si gana una de la derecha adelanta a todas las que quedan a la izquierda.
#include <bits/stdc++.h>
using namespace std;

vector<int> a;

long long ordena(int l, int r) {            // a[l..r), y cuántas inversiones tenía
    if (r - l < 2) return 0;
    int m = (l + r) / 2;
    long long inv = ordena(l, m) + ordena(m, r);
    vector<int> junto;
    int i = l, j = m;
    while (i < m || j < r) {
        if (j == r || (i < m && a[i] <= a[j])) junto.push_back(a[i++]);
        else {
            junto.push_back(a[j++]);
            inv += m - i;
        }
    }
    copy(junto.begin(), junto.end(), a.begin() + l);
    return inv;
}

int main() {
    int n;
    cin >> n;
    a.resize(n);
    for (int& x : a) cin >> x;
    long long total = ordena(0, n);
    cout << total << "\n";
}

/* ---
titulo: Quitar el k-ésimo
problema: https://cses.fi/problemset/task/1749
original: List Removals
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  bit: fenwick  # 1d list lowbit1
entrada: |
  6
  2 6 1 4 2 9
  3 1 3 1 1 1
salida: |
  1 2 2 6 4 9
--- */
// Un Fenwick cuenta cuántos quedan. Bajando por potencias de 2 se encuentra el k-ésimo sin búsqueda binaria.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n + 1), bit(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    for (int i = 1; i <= n; i++) bit[i] = i & -i;       // al principio están todos
    for (int vez = 0; vez < n; vez++) {
        int k, pos = 0;
        cin >> k;
        for (int salto = 1 << __lg(n); salto > 0; salto /= 2) {
            if (pos + salto <= n && bit[pos + salto] < k) {
                pos += salto;
                k -= bit[pos];
            }
        }
        pos++;
        cout << a[pos] << " ";
        for (int i = pos; i <= n; i += i & -i) bit[i]--;
    }
    cout << "\n";
}

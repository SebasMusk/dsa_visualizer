/* ---
titulo: Ventana que se desliza: las inversiones
problema: https://cses.fi/problemset/task/3223
original: Sliding Window Inversions
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: fenwick  # 1d cuenta list lowbit1
  v: lista  # 1d list
  orden: lista  # 1d list ordena
entrada: |
  6 4
  5 2 8 3 9 1
salida: |
  3 1 4
--- */
// Un Fenwick dice cuántos hay en la ventana menores o iguales que x. Al entrar uno por la derecha se le suman los mayores que él; al salir por la
// izquierda se le restan los menores.
#include <bits/stdc++.h>
using namespace std;

vector<int> t;

void pon(int i, int x) {
    for (; i < (int)t.size(); i += i & -i) t[i] += x;
}
int hasta(int i) {
    int s = 0;
    for (; i > 0; i -= i & -i) s += t[i];
    return s;
}

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    vector<int> orden = v;
    sort(orden.begin(), orden.end());
    for (int& x : v) x = lower_bound(orden.begin(), orden.end(), x) - orden.begin() + 1;      // solo importa quién es mayor que quién
    t.resize(n + 1);
    long long inversiones = 0;
    for (int i = 0; i < n; i++) {
        inversiones += min(i, k) - hasta(v[i]);
        pon(v[i], 1);
        if (i >= k) {
            pon(v[i - k], -1);
            inversiones -= hasta(v[i - k] - 1);
        }
        if (i >= k - 1) cout << inversiones << " ";
    }
    cout << "\n";
}

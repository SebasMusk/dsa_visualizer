/* ---
titulo: La suma de todas las distancias de Manhattan
problema: https://cses.fi/problemset/task/3411
original: All Manhattan Distances
tema: geometria
nivel: 2
autor: ejemplo
vistas:
  xs: lista  # 1d list
  ys: lista  # 1d list
  v: lista  # 1d list ordena
entrada: |
  4
  2 1
  0 3
  5 2
  1 -1
salida: |
  29
--- */
// Las x y las y van por separado. Con las x ordenadas, a la que está en el sitio i se le restan las i de
// antes: suma i · x menos lo que suman ellas.
#include <bits/stdc++.h>
using namespace std;

long long separadas(vector<long long> v) {
    sort(v.begin(), v.end());
    long long total = 0, antes = 0;
    for (int i = 0; i < (int)v.size(); i++) {
        total += i * v[i] - antes;
        antes += v[i];
    }
    return total;
}

int main() {
    int n;
    cin >> n;
    vector<long long> xs(n), ys(n);
    for (int i = 0; i < n; i++) cin >> xs[i] >> ys[i];
    cout << separadas(xs) + separadas(ys) << "\n";
}

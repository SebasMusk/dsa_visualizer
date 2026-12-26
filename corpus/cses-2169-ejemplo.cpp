/* ---
titulo: Cuántos intervalos tiene dentro cada uno
problema: https://cses.fi/problemset/task/2169
original: Nested Ranges Count
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  bit: fenwick  # 1d cuenta list lowbit1
  v: rejilla  # 2d dos_indices list ordena
  fines: lista  # 1d list ordena
  contiene: lista  # 1d list
  dentro: lista  # 1d list
entrada: |
  5
  1 6
  2 4
  4 8
  3 6
  7 9
salida: |
  2 0 0 0 0
  0 1 0 1 0
--- */
// Ordenados por dónde empiezan (y si empatan, primero el largo), dentro de uno solo puede haber de los que van detrás: los
// que acaban antes o a la vez. Se cuentan con un Fenwick sobre los finales. De ellos solo importa el orden: se numeran.
#include <bits/stdc++.h>
using namespace std;

vector<int> bit;

void suma(int i) { for (; i < (int)bit.size(); i += i & -i) bit[i]++; }
int cuantos(int i) {                            // cuántos hay en 1..i
    int total = 0;
    for (; i > 0; i -= i & -i) total += bit[i];
    return total;
}

int main() {
    int n;
    cin >> n;
    vector<array<int, 3>> v(n);
    vector<int> fines(n);
    for (int i = 0; i < n; i++) {
        cin >> v[i][0] >> v[i][1];
        v[i][2] = i;
        fines[i] = v[i][1];
    }
    sort(fines.begin(), fines.end());
    for (auto& r : v) r[1] = lower_bound(fines.begin(), fines.end(), r[1]) - fines.begin() + 1;
    sort(v.begin(), v.end(), [](auto& a, auto& b) { return a[0] != b[0] ? a[0] < b[0] : a[1] > b[1]; });
    vector<int> contiene(n), dentro(n);
    bit.assign(n + 1, 0);
    for (int k = n - 1; k >= 0; k--) {
        contiene[v[k][2]] = cuantos(v[k][1]);
        suma(v[k][1]);
    }
    bit.assign(n + 1, 0);
    for (int k = 0; k < n; k++) {
        dentro[v[k][2]] = k - cuantos(v[k][1] - 1);     // los de antes, menos los que acaban antes que él
        suma(v[k][1]);
    }
    for (int x : contiene) cout << x << " ";
    cout << "\n";
    for (int x : dentro) cout << x << " ";
    cout << "\n";
}

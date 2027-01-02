/* ---
titulo: Los más grandes, donde más se pregunta
problema: https://codeforces.com/problemset/problem/276/C
original: Little Girl and Maximum Sum
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list ordena
  veces: lista  # 1d cuenta list mengua ordena
entrada: |
  5 3
  4 1 7 2 5
  1 3
  2 4
  3 3
salida: |
  37
--- */
// Con una lista de diferencias se cuenta en cuántas preguntas entra cada sitio. El que más entra se queda el número más grande, el siguiente, el segundo…
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, q;
    cin >> n >> q;
    vector<long long> a(n), veces(n + 1);
    for (auto& x : a) cin >> x;
    while (q--) {
        int l, r;
        cin >> l >> r;
        veces[l - 1]++;
        veces[r]--;
    }
    for (int i = 1; i < n; i++) veces[i] += veces[i - 1];
    veces.pop_back();
    sort(a.begin(), a.end());
    sort(veces.begin(), veces.end());
    long long total = 0;
    for (int i = 0; i < n; i++) total += a[i] * veces[i];
    cout << total << "\n";
}

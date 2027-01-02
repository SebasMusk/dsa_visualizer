/* ---
titulo: Cuántas inversiones se esperan
problema: https://cses.fi/problemset/task/1728
original: Inversion Probability
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  r: lista  # 1d list
entrada: |
  3
  4 2 6
salida: |
  0.958333
--- */
// La media de una suma es la suma de las medias: se mira cada pareja por separado. Para a en 1..x y b en 1..y, se cuentan los casos en
// que a > b y se dividen entre todos. Sale siempre algo entre xy, y con millones de sumas un double basta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> r(n);
    for (int& x : r) cin >> x;
    long double total = 0;
    for (int j = 0; j < n; j++)
        for (int i = 0; i < j; i++) {
            int ganan = 0;
            for (int a = 1; a <= r[i]; a++) ganan += min(a - 1, r[j]);
            total += (long double)ganan / (r[i] * r[j]);
        }
    printf("%.6Lf\n", total);
}

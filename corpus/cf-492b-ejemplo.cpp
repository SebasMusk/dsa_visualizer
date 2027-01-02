/* ---
titulo: Farolas que alumbran toda la calle
problema: https://codeforces.com/problemset/problem/492/B
original: Vanya and Lanterns
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  farolas: lista  # 1d list ordena
entrada: |
  6 20
  14 2 9 17 5 14
salida: |
  3
--- */
// El hueco entre dos farolas lo alumbran a medias; el de cada punta de la calle, una sola.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    double calle;
    cin >> n >> calle;
    vector<double> farolas(n);
    for (double& x : farolas) cin >> x;
    sort(farolas.begin(), farolas.end());
    double radio = max(farolas[0], calle - farolas[n - 1]);
    for (int i = 1; i < n; i++) radio = max(radio, (farolas[i] - farolas[i - 1]) / 2);
    cout << setprecision(12) << radio << "\n";
}

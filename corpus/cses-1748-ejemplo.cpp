/* ---
titulo: Cuántas subsecuencias crecientes hay
problema: https://cses.fi/problemset/task/1748
original: Increasing Subsequence II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  valores: lista  # 1d list ordena
  s: fenwick  # 1d list lowbit1
entrada: |
  6
  20 10 40 30 10 50
salida: |
  19
--- */
// Las que acaban en x son x sola más todas las que acababan en algo menor. Un Fenwick suma «las que acaban en menores».
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    vector<int> valores = a;
    sort(valores.begin(), valores.end());
    valores.erase(unique(valores.begin(), valores.end()), valores.end());
    vector<int> s(valores.size() + 1);
    int total = 0;
    for (int x : a) {
        int puesto = lower_bound(valores.begin(), valores.end(), x) - valores.begin() + 1;
        int acaban = 1;
        for (int i = puesto - 1; i > 0; i -= i & -i) acaban = (acaban + s[i]) % MOD;
        for (int i = puesto; i < (int)s.size(); i += i & -i) s[i] = (s[i] + acaban) % MOD;
        total = (total + acaban) % MOD;
    }
    cout << total << "\n";
}

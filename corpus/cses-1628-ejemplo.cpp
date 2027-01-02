/* ---
titulo: Encontrarse a mitad de camino
problema: https://cses.fi/problemset/task/1628
original: Meet in the Middle
tema: completa
nivel: 3
autor: ejemplo
vistas:
  izq: lista  # 1d list
  der: lista  # 1d list
  s: lista  # 1d crece list
  a: lista  # 1d fija list
  b: lista  # 1d list ordena
entrada: |
  6 8
  1 2 3 2 5 4
salida: |
  6
--- */
// 2^40 subconjuntos son demasiados, pero 2^20 de cada mitad no: para cada suma s de una, se cuentan las x - s de la otra.
#include <bits/stdc++.h>
using namespace std;

vector<long long> sumas(const vector<long long>& a) {
    vector<long long> s = {0};
    for (long long x : a) {
        int k = s.size();
        for (int i = 0; i < k; i++) s.push_back(s[i] + x);
    }
    return s;
}

int main() {
    int n;
    long long x;
    cin >> n >> x;
    vector<long long> izq(n / 2), der(n - n / 2);
    for (auto& y : izq) cin >> y;
    for (auto& y : der) cin >> y;
    vector<long long> a = sumas(izq), b = sumas(der);
    sort(b.begin(), b.end());
    long long total = 0;
    for (long long s : a)
        total += upper_bound(b.begin(), b.end(), x - s) - lower_bound(b.begin(), b.end(), x - s);
    cout << total << "\n";
}

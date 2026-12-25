/* ---
titulo: Repartir una lista en k tramos
problema: https://cses.fi/problemset/task/1085
original: Array Division
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  5 3
  2 4 7 3 5
salida: |
  8
--- */
// Se busca la respuesta: ¿se puede sin que ningún tramo pase de m? Si se puede con m, también con más.
#include <bits/stdc++.h>
using namespace std;

int n, k;
vector<int> a;

bool cabe(long long m) {
    int tramos = 1;
    long long suma = 0;
    for (int x : a) {
        if (suma + x > m) tramos++, suma = 0;
        suma += x;
    }
    return tramos <= k;
}

int main() {
    cin >> n >> k;
    a.resize(n);
    for (int& x : a) cin >> x;
    long long lo = *max_element(a.begin(), a.end()), hi = accumulate(a.begin(), a.end(), 0LL);
    while (lo < hi) {
        long long mid = (lo + hi) / 2;
        if (cabe(mid)) hi = mid;
        else lo = mid + 1;
    }
    cout << lo << "\n";
}

/* ---
titulo: Números con justo tres divisores
problema: https://codeforces.com/problemset/problem/230/B
original: T-primes
tema: numeros
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
  primo: lista  # 1d list no_enteros
entrada: |
  6
  4 5 81 1 121 25
salida: |
  YES
  NO
  NO
  NO
  YES
  YES
--- */
// Solo los tienen los cuadrados de los primos: 1, p y p². Con una criba hasta la raíz del mayor basta para
// todos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    int tope = sqrtl(*max_element(a.begin(), a.end()));
    vector<bool> primo(tope + 1, true);
    for (long long p = 2; p * p <= tope; p++)
        if (primo[p])
            for (long long m = p * p; m <= tope; m += p) primo[m] = false;
    for (long long x : a) {
        long long raiz = sqrtl(x);
        cout << (x > 1 && raiz * raiz == x && primo[raiz] ? "YES" : "NO") << "\n";
    }
}

/* ---
titulo: Cuántas cadenas salen reordenando letras
problema: https://cses.fi/problemset/task/1715
original: Creating Strings II
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  fact: lista  # 1d list
  veces: mapa  # cuenta map mapa
entrada: |
  aabac
salida: |
  20
--- */
// n! órdenes, pero cambiar entre sí dos letras iguales no hace nada: se divide por el factorial de cada
// cantidad.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

long long potencia(long long a, long long b) {
    long long r = 1;
    for (; b > 0; b /= 2, a = a * a % MOD)
        if (b % 2) r = r * a % MOD;
    return r;
}

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<long long> fact(n + 1, 1);
    for (int i = 1; i <= n; i++) fact[i] = fact[i - 1] * i % MOD;
    map<char, int> veces;
    for (char letra : s) veces[letra]++;
    long long total = fact[n];
    for (auto [letra, c] : veces) total = total * potencia(fact[c], MOD - 2) % MOD;
    cout << total << "\n";
}

/* ---
titulo: Buscar un patrón con hashing
problema: https://cses.fi/problemset/task/1753
original: String Matching
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  patron: texto  # str texto
  h: lista  # 1d list seguidos
  pot: lista  # 1d list seguidos
entrada: |
  saippuakauppias
  pp
salida: |
  2
--- */
// Un hash polinómico: h[i] resume las i primeras letras. El de cualquier trozo sale con una resta,
// así que comparar dos trozos cuesta lo mismo que comparar dos números.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7, B = 131;     // en un concurso, una base al azar

int main() {
    string s, patron;
    cin >> s >> patron;
    int n = s.size(), m = patron.size();
    vector<long long> h(n + 1), pot(n + 1, 1);
    for (int i = 0; i < n; i++) {
        h[i + 1] = (h[i] * B + s[i]) % MOD;
        pot[i + 1] = pot[i] * B % MOD;
    }
    long long busco = 0;
    for (char c : patron) busco = (busco * B + c) % MOD;
    int veces = 0;
    for (int i = 0; i + m <= n; i++) {
        long long trozo = (h[i + m] - h[i] * pot[m] % MOD + MOD) % MOD;
        if (trozo == busco) veces++;
    }
    cout << veces << "\n";
}

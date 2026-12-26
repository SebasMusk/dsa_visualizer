/* ---
titulo: Los k menores xor de un subconjunto
problema: https://cses.fi/problemset/task/3192
original: K Subset Xors
tema: bits
nivel: 3
autor: ejemplo
vistas:
  base: lista  # 1d crece list ordena
entrada: |
  4 9
  6 3 5 8
salida: |
  0 0 3 3 5 5 6 6 8
--- */
// Con una base en la que cada bit alto lo tiene uno solo, el i-ésimo valor sale de leer i en binario: qué elementos de la base se usan. Y cada uno
// se repite 2^(n - r) veces, porque los que no entraron en la base se pueden poner o no.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<int> base;                           // de menor a mayor
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        for (int j = base.size() - 1; j >= 0; j--) x = min(x, x ^ base[j]);
        if (!x) continue;
        for (int& b : base) b = min(b, b ^ x);  // los demás se quedan sin el bit alto de x
        base.push_back(x);
        sort(base.begin(), base.end());
    }
    int sobran = n - base.size();
    long long veces = sobran < 20 ? 1 << sobran : k;
    for (int i = 0; k > 0; i++) {
        int x = 0;
        for (int j = 0; j < (int)base.size(); j++) if (i >> j & 1) x ^= base[j];
        for (int v = 0; v < veces && k > 0; v++, k--) cout << x << " ";
    }
    cout << "\n";
}

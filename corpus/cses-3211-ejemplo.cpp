/* ---
titulo: Cuántos xor distintos se pueden sacar
problema: https://cses.fi/problemset/task/3211
original: Number of Subset Xors
tema: bits
nivel: 2
autor: ejemplo
vistas:
  base: lista  # 1d crece list ordena
entrada: |
  4
  6 3 5 8
salida: |
  8
--- */
// Se guarda una base: números que no se consiguen unos con otros, cada uno con un bit más alto distinto.
// Un número nuevo se reduce con ellos; si queda algo, entra. Con r en la base salen 2^r valores.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> base;                           // de mayor a menor
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        for (int b : base) x = min(x, x ^ b);   // le quita el bit alto de b, si lo tiene
        if (x == 0) continue;
        base.push_back(x);
        sort(base.rbegin(), base.rend());
    }
    cout << (1 << base.size()) << "\n";
}

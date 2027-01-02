/* ---
titulo: Quitar cifras, con números enormes
problema: https://cses.fi/problemset/task/2174
original: Removing Digits II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  memo: mapa  # grupos map mapa_listas
entrada: |
  123
salida: |
  22
--- */
// Siempre conviene quitar la cifra más grande. Con números enormes no se puede ir de una en una, pero lo
// que se tarda en gastar las cifras de la derecha solo depende de cuáles son y de la mayor que tengan
// delante, y eso se repite muchas veces.
#include <bits/stdc++.h>
using namespace std;

map<tuple<int, long long, int>, pair<long long, long long>> memo;

// Las k últimas cifras son x, y la mayor de delante, m. Cuántos pasos hasta tener que pedir a la de delante, y qué queda entonces.
pair<long long, long long> gasta(int k, long long x, int m) {
    if (k == 1) {
        if (m == 0) return {x > 0, 0};
        if (x < m) return {1, x - m + 10};
        return {2, 10 - m};                     // se queda en cero y al siguiente paso pide
    }
    if (memo.count({k, x, m})) return memo[{k, x, m}];
    long long pasos = 0, base = 1;
    for (int i = 1; i < k; i++) base *= 10;
    long long resto = x % base;
    for (int cifra = x / base; cifra >= 0; cifra--) {
        auto [p, queda] = gasta(k - 1, resto, max(m, cifra));
        pasos += p;
        resto = queda;
    }
    return memo[{k, x, m}] = {pasos, m > 0 ? 9 * base + resto : 0};
}

int main() {
    long long n;
    cin >> n;
    cout << gasta(to_string(n).size(), n, 0).first << "\n";
}

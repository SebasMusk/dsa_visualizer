/* ---
titulo: Tiradas de un dado que suman n, con n enorme
problema: https://cses.fi/problemset/task/1096
original: Throwing Dice
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  paso: rejilla  # 2d dos_indices list
  res: rejilla  # 2d dos_indices list
  c: rejilla  # 2d dos_indices list
entrada: |
  5
salida: |
  16
--- */
// f(n) = f(n-1) + … + f(n-6). Con las seis últimas en un vector, avanzar una es multiplicar por una matriz, y avanzar 10^18, por
// una potencia suya: cuadrado tras cuadrado.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;
using Matriz = array<array<long long, 6>, 6>;

Matriz por(const Matriz& a, const Matriz& b) {
    Matriz c{};
    for (int i = 0; i < 6; i++)
        for (int k = 0; k < 6; k++) {
            if (!a[i][k]) continue;             // al principio casi todo son ceros
            for (int j = 0; j < 6; j++) c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
        }
    return c;
}

int main() {
    long long n;
    cin >> n;
    Matriz paso{}, res{};
    for (int i = 0; i < 6; i++) {
        res[i][i] = 1;
        paso[0][i] = 1;                         // la nueva es la suma de las seis
        if (i) paso[i][i - 1] = 1;              // y las demás se corren un sitio
    }
    while (n) {
        if (n & 1) res = por(res, paso);
        paso = por(paso, paso);
        n >>= 1;
    }
    cout << res[0][0] << "\n";
}

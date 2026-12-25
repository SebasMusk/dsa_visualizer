/* ---
titulo: Fibonacci gigante: potencias de matrices
problema: https://cses.fi/problemset/task/1722
original: Fibonacci Numbers
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  r: rejilla  # 2d dos_indices list parejas
  base: rejilla  # 2d dos_indices list parejas
  c: rejilla  # 2d dos_indices list parejas
entrada: |
  10
salida: |
  55
--- */
// [[1, 1], [1, 0]]^n tiene a fib(n) en una esquina. La potencia, como con números: mirando n en binario.
#include <bits/stdc++.h>
using namespace std;

typedef vector<vector<long long>> Matriz;
const long long MOD = 1e9 + 7;

Matriz por(const Matriz& a, const Matriz& b) {
    Matriz c(2, vector<long long>(2));
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++)
            for (int k = 0; k < 2; k++)
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
    return c;
}

int main() {
    long long n;
    cin >> n;
    Matriz r = {{1, 0}, {0, 1}}, base = {{1, 1}, {1, 0}};
    for (; n > 0; n /= 2) {
        if (n % 2) r = por(r, base);
        base = por(base, base);
    }
    cout << r[0][1] << "\n";
}

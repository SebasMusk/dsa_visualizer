/* ---
titulo: Dónde está la pelota después de k rebotes y pasos
problema: https://cses.fi/problemset/task/3215
original: Bouncing Ball Steps
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  4 6 5
  4 6 17
  3 3 9
salida: |
  2 6 2
  2 4 7
  2 2 4
--- */
// De arriba abajo y de lado, la pelota va y viene por separado: la fila se repite cada 2(n - 1) pasos, y
// la columna cada 2(m - 1). Cambia de dirección cada vez que llega a un borde; si llega a los dos a la
// vez, en una esquina, se cuenta una sola vez.
#include <bits/stdc++.h>
using namespace std;

long long donde(long long k, long long largo) {
    k %= 2 * largo;
    return k <= largo ? k : 2 * largo - k;
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long n, m, k;
        cin >> n >> m >> k;
        long long a = n - 1, b = m - 1, juntos = a / gcd(a, b) * b;
        long long cambios = k / a + k / b - k / juntos;
        cout << donde(k, a) + 1 << " " << donde(k, b) + 1 << " " << cambios << "\n";
    }
}

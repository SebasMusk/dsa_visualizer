/* ---
titulo: Quién sale el número k del corro
problema: https://cses.fi/problemset/task/2164
original: Josephus Queries
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  4
  7 1
  7 3
  2 2
  11 9
salida: |
  2
  6
  1
  3
--- */
// En la primera ronda salen los pares: 2, 4, 6… Los que quedan forman otro corro más pequeño, y se vuelve
// a preguntar por él. Solo hay que traducir la posición de allí a la de aquí, que depende de si el último
// de la ronda fue par.
#include <bits/stdc++.h>
using namespace std;

int sale(int n, int k) {
    if (n == 1) return 1;
    if (k <= n / 2) return 2 * k;
    int quien = sale((n + 1) / 2, k - n / 2);   // entre los impares, el que hace ese número
    if (n % 2 == 0) return 2 * quien - 1;
    return quien > 1 ? 2 * quien - 3 : n;       // si sobra uno, empieza a contar él: todo se corre un sitio
}

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, k;
        cin >> n >> k;
        cout << sale(n, k) << "\n";
    }
}

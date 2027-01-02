/* ---
titulo: Euclides extendido
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  30 21
salida: |
  3 -2 3
--- */
// Además del mcd, busca x e y tales que a·x + b·y = mcd. Se sacan de las de la llamada siguiente.
#include <bits/stdc++.h>
using namespace std;

array<long long, 3> extendido(long long a, long long b) {
    if (b == 0) return {a, 1, 0};
    auto [d, x, y] = extendido(b, a % b);
    return {d, y, x - a / b * y};
}

int main() {
    long long a, b;
    cin >> a >> b;
    auto [d, x, y] = extendido(a, b);
    cout << d << " " << x << " " << y << "\n";
}

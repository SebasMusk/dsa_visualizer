/* ---
titulo: Cuadrículas distintas aunque se giren
problema: https://cses.fi/problemset/task/2210
original: Counting Grids
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  4
salida: |
  16456
--- */
// Burnside: el número de dibujos distintos es la media de los que no cambian con cada giro. Al girar, las
// casillas dan vueltas en grupos, y para que nada cambie cada grupo tiene que ser de un solo color.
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
    long long n;
    cin >> n;
    long long casillas = n * n;
    long long cuarto = (casillas + 3) / 4;  // grupos al girar un cuarto de vuelta: de cuatro en cuatro, y el centro
    long long media = (casillas + 1) / 2;   // con media vuelta: de dos en dos, y el centro
    long long total = 0;
    for (long long grupos : {casillas, cuarto, media, cuarto})
        total += potencia(2, grupos);       // cada grupo, del color que sea
    cout << total % MOD * potencia(4, MOD - 2) % MOD << "\n";
}

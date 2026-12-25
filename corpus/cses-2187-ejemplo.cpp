/* ---
titulo: Paréntesis que empiezan de una manera dada
problema: https://cses.fi/problemset/task/2187
original: Bracket Sequences II
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  s: texto  # str texto
entrada: |
  8
  (()(
salida: |
  3
--- */
// Ya hay `abre` abiertos sin cerrar, y quedan k por escribir. De todas las maneras de colocar los que faltan se quitan las que
// se cierran de más en algún momento: reflejando el camino desde ahí, son tantas como otro número combinatorio.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;
const int N = 20;                               // en el juez, 10^6
long long c[N + 1][N + 1];                      // allí, con factoriales e inversos

int main() {
    for (int i = 0; i <= N; i++) {
        c[i][0] = 1;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    int n;
    string s;
    cin >> n >> s;
    int abre = 0;
    for (char x : s) {
        abre += x == '(' ? 1 : -1;
        if (abre < 0) break;
    }
    int k = n - s.size(), faltan = (k - abre) / 2;      // cuántos hay que abrir todavía
    if (n % 2 || abre < 0 || k < abre) cout << 0 << "\n";
    else cout << (c[k][faltan] - (faltan ? c[k][faltan - 1] : 0) + MOD) % MOD << "\n";
}

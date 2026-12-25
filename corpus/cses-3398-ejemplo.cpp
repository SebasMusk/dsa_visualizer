/* ---
titulo: Cuántas veces hay que barajar para volver al principio
problema: https://cses.fi/problemset/task/3398
original: Permutation Rounds
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  p: funcional  # 1d leida list salta todos_saltan
  visto: lista  # 1d list no_enteros
  alta: mapa  # map mapa
entrada: |
  8
  3 1 2 5 4 7 8 6
salida: |
  6
--- */
// La permutación son ciclos, y cada uno vuelve a su sitio cada vez que se dan tantas vueltas como mide: hace falta el mínimo
// común múltiplo de todos. Como es enorme, se guarda por primos: de cada uno, la potencia más alta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> p(n + 1);
    for (int i = 1; i <= n; i++) cin >> p[i];
    vector<bool> visto(n + 1);
    map<int, int> alta;                         // primo → la mayor potencia suya que divide a algún ciclo
    for (int i = 1; i <= n; i++) {
        int largo = 0;
        for (int j = i; !visto[j]; j = p[j]) {
            visto[j] = true;
            largo++;
        }
        for (int d = 2; largo > 1; d++) {
            int q = 1;
            while (largo % d == 0) {
                largo /= d;
                q *= d;
            }
            if (q > 1) alta[d] = max(alta[d], q);
        }
    }
    long long veces = 1;
    for (auto [d, q] : alta) veces = veces * q % 1000000007;
    cout << veces << "\n";
}

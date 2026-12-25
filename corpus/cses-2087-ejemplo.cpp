/* ---
titulo: Escuelas cerca de las casas: divide y vencerás
problema: https://cses.fi/problemset/task/2087
original: Houses and Schools
tema: dp
nivel: 3
autor: ejemplo
vistas:
  ninos: lista  # 1d list
  camino: lista  # 1d list
  antes: lista  # 1d list
  mejor: lista  # 1d list no_enteros
entrada: |
  6 2
  2 7 1 4 6 4
salida: |
  11
--- */
// mejor[i]: lo mínimo que andan los niños de las casas 1..i si la última escuela está en i. Se añade una escuela cada vez.
// La penúltima escuela nunca va hacia atrás al crecer i: se resuelve la i del medio y cada mitad busca solo en su parte.
#include <bits/stdc++.h>
using namespace std;

const long long INF = 1e18;
vector<long long> ninos, camino, antes, mejor;

long long entre(int p, int i) {                // lo que andan los de en medio, cada uno a la más cercana de las dos
    int m = (p + i) / 2;
    long long a_p = camino[m] - camino[p] - p * (ninos[m] - ninos[p]);
    long long a_i = i * (ninos[i] - ninos[m]) - (camino[i] - camino[m]);
    return a_p + a_i;
}

void resuelve(int l, int r, int desde, int hasta) {
    if (l > r) return;
    int i = (l + r) / 2, elegida = desde;
    mejor[i] = INF;
    for (int p = desde; p <= min(i - 1, hasta); p++) {
        long long c = antes[p] + entre(p, i);
        if (c < mejor[i]) {
            mejor[i] = c;
            elegida = p;
        }
    }
    resuelve(l, i - 1, desde, elegida);
    resuelve(i + 1, r, elegida, hasta);
}

int main() {
    int n, k;
    cin >> n >> k;
    ninos.assign(n + 1, 0);
    camino.assign(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        long long c;
        cin >> c;
        ninos[i] = ninos[i - 1] + c;
        camino[i] = camino[i - 1] + c * i;
    }
    mejor.assign(n + 1, 0);
    for (int i = 1; i <= n; i++) mejor[i] = i * ninos[i] - camino[i];      // con una sola escuela
    for (int e = 2; e <= k; e++) {
        antes = mejor;
        resuelve(e, n, e - 1, n - 1);
    }
    long long total = INF;
    for (int i = k; i <= n; i++) total = min(total, mejor[i] + camino[n] - camino[i] - i * (ninos[n] - ninos[i]));
    cout << total << "\n";
}

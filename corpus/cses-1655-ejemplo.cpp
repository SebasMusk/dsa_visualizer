/* ---
titulo: El XOR más grande de un tramo
problema: https://cses.fi/problemset/task/1655
original: Maximum Xor Subarray
tema: bits
nivel: 3
autor: ejemplo
vistas:
  hijo: trie  # 2d crea_nodo dos_indices list parejas salta2
entrada: |
  4
  5 1 9 26
salida: |
  26
--- */
// Un trie con los bits de las sumas XOR anteriores: para la de ahora se busca, bit a bit, la más distinta.
#include <bits/stdc++.h>
using namespace std;

int hijo[200 * 5][2], nodos = 1;

void mete(int x) {
    int u = 0;
    for (int b = 4; b >= 0; b--) {
        int k = x >> b & 1;
        if (!hijo[u][k]) hijo[u][k] = nodos++;
        u = hijo[u][k];
    }
}

int mejor(int x) {
    int u = 0, r = 0;
    for (int b = 4; b >= 0; b--) {
        int k = x >> b & 1;
        if (hijo[u][!k]) r |= 1 << b, u = hijo[u][!k];      // por el bit contrario, si se puede
        else u = hijo[u][k];
    }
    return r;
}

int main() {
    int n, pre = 0, total = 0;
    cin >> n;
    mete(0);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        pre ^= x;
        total = max(total, mejor(pre));
        mete(pre);
    }
    cout << total << "\n";
}

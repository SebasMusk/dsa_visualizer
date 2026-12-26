/* ---
titulo: Subgrafos con todos los grados pares
problema: https://cses.fi/problemset/task/2078
original: Eulerian Subgraphs
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual
entrada: |
  5 6
  1 2
  2 3
  3 1
  3 4
  4 5
  5 3
salida: |
  4
--- */
// En un árbol generador no hay ciclos. Cada arista que sobra se puede poner o no, a gusto, y entonces las
// del árbol quedan obligadas para que todos los grados salgan pares. Así que son 2 elevado a las que
// sobran.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;
vector<int> padre;

int raiz(int u) {
    while (padre[u] != u) u = padre[u] = padre[padre[u]];
    return u;
}

int main() {
    int n, m;
    cin >> n >> m;
    padre.resize(n + 1);
    iota(padre.begin(), padre.end(), 0);
    long long maneras = 1;                  // 2 elevado a las que sobran
    while (m--) {
        int a, b;
        cin >> a >> b;
        a = raiz(a), b = raiz(b);
        if (a == b) maneras = maneras * 2 % MOD;
        else padre[a] = b;
    }
    cout << maneras << "\n";
}

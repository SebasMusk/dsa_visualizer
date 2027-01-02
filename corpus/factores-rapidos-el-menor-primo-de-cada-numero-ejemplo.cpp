/* ---
titulo: Factores rápidos: el menor primo de cada número
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  menor: lista  # 1d list
entrada: |
  3
  12
  30
  17
salida: |
  12 = 2 2 3
  30 = 2 3 5
  17 = 17
--- */
// La criba apunta en menor[x] el primo más pequeño que divide a x. Para descomponer x basta con ir dividiendo por él.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int N = 30;
    vector<int> menor(N + 1);
    for (int p = 2; p <= N; p++) {
        if (menor[p]) continue;             // ya tachado: no es primo
        for (int m = p; m <= N; m += p)
            if (!menor[m]) menor[m] = p;
    }
    int q;
    cin >> q;
    while (q--) {
        int x;
        cin >> x;
        cout << x << " =";
        for (; x > 1; x /= menor[x]) cout << " " << menor[x];
        cout << "\n";
    }
}

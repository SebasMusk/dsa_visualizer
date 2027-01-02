/* ---
titulo: ¿Están en el mismo grupo? DSU en una lista
tema: conexion
nivel: 1
autor: ejemplo
vistas:
  padre: bosque  # 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
entrada: |
  6 7
  1 1 2
  1 3 4
  2 1 4
  1 2 3
  2 1 4
  1 5 6
  2 6 1
salida: |
  no
  sí
  no
--- */
// Cada elemento apunta a otro de su grupo, y el que se apunta a sí mismo es el representante.
#include <bits/stdc++.h>
using namespace std;

vector<int> padre;

int busca(int x) {
    while (padre[x] != x) {
        padre[x] = padre[padre[x]];     // de paso, acorta el camino
        x = padre[x];
    }
    return x;
}

int main() {
    int n, q;
    cin >> n >> q;
    padre.resize(n + 1);
    for (int x = 1; x <= n; x++) padre[x] = x;
    while (q--) {
        int orden, a, b;
        cin >> orden >> a >> b;
        if (orden == 1) padre[busca(a)] = busca(b);
        else cout << (busca(a) == busca(b) ? "sí" : "no") << "\n";
    }
}

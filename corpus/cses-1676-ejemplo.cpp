/* ---
titulo: DSU en una clase
problema: https://cses.fi/problemset/task/1676
original: Road Construction
tema: conexion
nivel: 2
autor: ejemplo
vistas:
  dsu.parent: bosque  # clase:DSU 1d busca_raiz comprime identidad list raiz_igual salta todos_saltan
  dsu.size: lista  # clase:DSU 1d cuenta list
entrada: |
  6 5
  1 2
  3 4
  2 1
  4 1
  5 6
salida: |
  5 2
  4 2
  4 2
  3 4
  2 4
--- */
// Cada grupo es un árbol y su raíz lo representa: dos están juntos si suben a la misma raíz. Al buscar,
// todos los del camino se cuelgan de la raíz (así la próxima vez es inmediato), y al unir, el pequeño se
// cuelga del grande.
#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> parent, size;

    DSU(int n) : parent(n + 1), size(n + 1, 1) {
        iota(parent.begin(), parent.end(), 0);
    }

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);
        return parent[x];
    }

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (size[a] < size[b]) swap(a, b);
        parent[b] = a;
        size[a] += size[b];
        return true;
    }
};

int main() {
    int n, m;
    cin >> n >> m;
    DSU dsu(n);
    int grupos = n, mayor = 1;
    while (m--) {
        int a, b;
        cin >> a >> b;
        if (dsu.unite(a, b)) {
            grupos--;
            mayor = max(mayor, dsu.size[dsu.find(a)]);
        }
        cout << grupos << " " << mayor << "\n";
    }
}

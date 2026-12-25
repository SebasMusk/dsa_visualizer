/* ---
titulo: Grupos de amigos con DSU
problema: https://codeforces.com/problemset/problem/1167/C
original: News Distribution
tema: conexion
nivel: 1
autor: ejemplo
vistas:
  uf.e: bosque  # clase:UF 1d busca_raiz comprime cuenta list raiz_negativa salta
  g: lista  # 1d list
entrada: |
  9 4
  4 2 5 7 1
  2 3 6
  3 6 8 9
  2 1 4
salida: |
  5 5 4 5 5 4 5 4 4
--- */
// Un grupo de amigos se pasa la noticia: todos acaban en el mismo conjunto. Basta unir a cada uno con el primero de su grupo; al final, cada persona se entera de lo mismo
// que todo su conjunto, así que se responde con su tamaño.
#include <bits/stdc++.h>
using namespace std;

#define rep(i, a, b) for (int i = a; i < (b); ++i)
typedef vector<int> vi;

// Union-find de KACTL (CC0): e[x] < 0 si x es raíz, y entonces -e[x] es el tamaño.
struct UF {
    vi e;
    UF(int n) : e(n, -1) {}
    int size(int x) { return -e[find(x)]; }
    int find(int x) { return e[x] < 0 ? x : e[x] = find(e[x]); }
    bool join(int a, int b) {
        a = find(a), b = find(b);
        if (a == b) return false;
        if (e[a] > e[b]) swap(a, b);
        e[a] += e[b];
        e[b] = a;
        return true;
    }
};

int main() {
    int n, m;
    cin >> n >> m;
    UF uf(n);
    while (m--) {
        int k;
        cin >> k;
        vi g(k);
        for (auto& x : g) cin >> x;
        rep(j, 1, k) uf.join(g[0] - 1, g[j] - 1);
    }
    rep(i, 0, n) cout << uf.size(i) << " ";
    cout << "\n";
}

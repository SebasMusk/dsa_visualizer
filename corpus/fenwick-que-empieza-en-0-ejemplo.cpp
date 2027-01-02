/* ---
titulo: Fenwick que empieza en 0
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  ft.s: fenwick  # clase:FT 1d cuenta list lowbit0
entrada: |
  7 2
  2 7 1 8 2 8 1
  0 4
  2 7
salida: |
  18
  20
--- */
// El mismo Fenwick, con las posiciones desde 0: s[i] guarda la suma de un trozo que acaba en i. Con pos |= pos + 1 se pasa al siguiente trozo que contiene pos, y con pos &=
// pos - 1 se salta el que se acaba de sumar.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

struct FT {
    vector<ll> s;
    FT(int n) : s(n) {}
    void update(int pos, ll dif) {
        for (; pos < (int)s.size(); pos |= pos + 1) s[pos] += dif;
    }
    ll query(int pos) {  // suma de [0, pos)
        ll res = 0;
        for (; pos > 0; pos &= pos - 1) res += s[pos - 1];
        return res;
    }
};

int main() {
    int n, q;
    cin >> n >> q;
    FT ft(n);
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        ft.update(i, x);
    }
    while (q--) {
        int l, r;
        cin >> l >> r;
        cout << ft.query(r) - ft.query(l) << "\n";
    }
}

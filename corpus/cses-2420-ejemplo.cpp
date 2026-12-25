/* ---
titulo: ¿Sigue siendo un palíndromo?
problema: https://cses.fi/problemset/task/2420
original: Palindrome Queries
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  pot: lista  # 1d list
  ida.t: fenwick  # clase:Fenwick 1d list lowbit1
  vuelta.t: fenwick  # clase:Fenwick 1d list lowbit1
entrada: |
  7 5
  abcbaca
  2 1 5
  1 7 b
  2 5 7
  2 3 7
  2 6 6
salida: |
  YES
  NO
  NO
  YES
--- */
// Un trozo es palíndromo si su hash leído hacia delante y hacia atrás es el mismo. Al cambiar una letra solo cambia un sumando de
// cada hash, así que se guardan en dos Fenwick.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7, BASE = 911;

struct Fenwick {
    vector<long long> t;
    Fenwick(int n) : t(n + 1) {}
    void suma(int i, long long x) {
        for (i++; i < (int)t.size(); i += i & -i) t[i] = ((t[i] + x) % MOD + MOD) % MOD;
    }
    long long hasta(int i) {
        long long s = 0;
        for (; i > 0; i -= i & -i) s += t[i];
        return s % MOD;
    }
};

int main() {
    int n, m;
    string s;
    cin >> n >> m >> s;
    vector<long long> pot(n, 1);
    for (int i = 1; i < n; i++) pot[i] = pot[i - 1] * BASE % MOD;
    Fenwick ida(n), vuelta(n);
    auto pon = [&](int i, long long cuanto) {
        ida.suma(i, cuanto * pot[i]);
        vuelta.suma(i, cuanto * pot[n - 1 - i]);
    };
    for (int i = 0; i < n; i++) pon(i, s[i]);
    while (m--) {
        int que, a;
        cin >> que >> a;
        a--;
        if (que == 1) {
            char x;
            cin >> x;
            pon(a, x - s[a]);
            s[a] = x;
        } else {
            int b;
            cin >> b;
            long long x = (ida.hasta(b) - ida.hasta(a) + MOD) * pot[n - b] % MOD;
            long long y = (vuelta.hasta(b) - vuelta.hasta(a) + MOD) * pot[a] % MOD;
            cout << (x == y ? "YES" : "NO") << "\n";
        }
    }
}

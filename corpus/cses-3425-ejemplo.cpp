/* ---
titulo: Dos grupos que suman lo mismo, sin mirar los 2ⁿ
problema: https://cses.fi/problemset/task/3425
original: Same Sum Subsets
tema: completa
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list
  s: lista  # 2d parejas tuple_list
  con: lista  # 2d parejas tuple_list
  junta: lista  # 2d parejas tuple_list
  a: lista  # 2d fija parejas tuple_list
  b: lista  # 2d fija parejas tuple_list
  dos: lista  # 1d crece list
entrada: |
  5
  3 11 5 4 6
salida: |
  2
  5 4
  2
  3 6
--- */
// Hay más grupos que sumas posibles, así que dos tienen que coincidir. Y pasa lo mismo si se parte el intervalo de las sumas por la mitad: en una de las dos partes sobran grupos. Cuántos hay
// hasta una suma se cuenta juntando dos mitades ordenadas. Al final se quitan los que estén en los dos.
#include <bits/stdc++.h>
using namespace std;

typedef vector<pair<long long, long long>> Sumas;       // cada una, con los números que lleva

Sumas todas(const vector<long long>& x, int desde, int hasta) {
    Sumas s = {{0, 0}};
    for (int i = desde; i < hasta; i++) {
        Sumas con = s, junta(2 * s.size());
        for (auto& [suma, quien] : con) {
            suma += x[i];
            quien |= 1LL << i;
        }
        merge(s.begin(), s.end(), con.begin(), con.end(), junta.begin());
        s = junta;
    }
    return s;
}

int main() {
    int n;
    cin >> n;
    vector<long long> x(n);
    for (auto& v : x) cin >> v;
    Sumas a = todas(x, 0, n / 2), b = todas(x, n / 2, n);
    auto hasta = [&](long long tope) {          // grupos que no pasan de tope
        long long total = 0, j = b.size();
        for (auto& [suma, quien] : a) {
            while (j > 0 && suma + b[j - 1].first > tope) j--;
            total += j;
        }
        return total;
    };
    long long lo = 0, hi = accumulate(x.begin(), x.end(), 0LL);
    while (lo < hi) {
        long long m = (lo + hi) / 2;
        if (hasta(m) - hasta(lo - 1) > m - lo + 1) hi = m;
        else lo = m + 1;
    }
    vector<long long> dos;
    int j = b.size();
    for (auto& [suma, quien] : a) {
        while (j > 0 && suma + b[j - 1].first > lo) j--;
        for (int k = j; k > 0 && suma + b[k - 1].first == lo && dos.size() < 2; k--) dos.push_back(quien | b[k - 1].second);
    }
    long long comun = dos[0] & dos[1];
    for (long long grupo : dos) {
        grupo ^= comun;
        cout << __builtin_popcountll(grupo) << "\n";
        for (int i = 0; i < n; i++)
            if (grupo >> i & 1) cout << x[i] << " ";
        cout << "\n";
    }
}

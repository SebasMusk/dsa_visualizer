/* ---
titulo: Todos los xor de un tramo: la transformada de Walsh-Hadamard
problema: https://cses.fi/problemset/task/3233
original: All Subarray Xors
tema: bits
nivel: 3
autor: ejemplo
vistas:
  v: lista  # 1d list
  hay: lista  # 1d cuenta list
  res: lista  # 1d crece list
entrada: |
  4
  3 6 3 1
salida: |
  7
  1 2 3 4 5 6 7
--- */
// El xor de un tramo es el de dos prefijos. Para saber qué valores salen de juntar dos prefijos se multiplica la lista de los que hay por sí misma, pero
// con xor en vez de suma: eso lo hace la transformada de Walsh, que cambia cada pareja (x, y) por (x + y, x - y).
#include <bits/stdc++.h>
using namespace std;

void walsh(vector<long long>& a) {
    int tam = a.size();
    for (int p = 1; p < tam; p *= 2)
        for (int i = 0; i < tam; i++) {
            if (i & p) continue;
            long long x = a[i], y = a[i + p];
            a[i] = x + y;
            a[i + p] = x - y;
        }
}

int main() {
    int n;
    cin >> n;
    vector<int> v(n);
    for (int& x : v) cin >> x;
    int tam = 2 << __lg(*max_element(v.begin(), v.end()) | 1);      // la primera potencia de dos que pasa de todos
    vector<long long> hay(tam);
    int prefijo = 0;
    hay[0] = 1;
    for (int x : v) {
        prefijo ^= x;
        hay[prefijo]++;
    }
    walsh(hay);
    for (auto& x : hay) x *= x;
    walsh(hay);
    vector<int> res;
    for (int i = 0; i < tam; i++) {
        long long parejas = hay[i] / tam - (i ? 0 : n + 1);     // con i = 0 no vale cada prefijo consigo mismo
        if (parejas) res.push_back(i);
    }
    cout << res.size() << "\n";
    for (int x : res) cout << x << " ";
    cout << "\n";
}

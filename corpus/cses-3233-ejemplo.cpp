/* ---
titulo: Todos los xor de un tramo: la transformada de Walsh-Hadamard
problema: https://cses.fi/problemset/task/3233
original: All Subarray Xors
tema: bits
nivel: 3
autor: ejemplo
vistas:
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

const int TAM = 16;                             // en el juez, 2^20

void walsh(vector<long long>& a) {
    for (int p = 1; p < TAM; p *= 2)
        for (int i = 0; i < TAM; i++) {
            if (i & p) continue;
            long long x = a[i], y = a[i + p];
            a[i] = x + y;
            a[i + p] = x - y;
        }
}

int main() {
    int n;
    cin >> n;
    vector<long long> hay(TAM);
    int prefijo = 0;
    hay[0] = 1;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        prefijo ^= x;
        hay[prefijo]++;
    }
    walsh(hay);
    for (auto& x : hay) x *= x;
    walsh(hay);
    vector<int> res;
    for (int i = 0; i < TAM; i++) {
        long long parejas = hay[i] / TAM - (i ? 0 : n + 1);     // con i = 0 no vale cada prefijo consigo mismo
        if (parejas) res.push_back(i);
    }
    cout << res.size() << "\n";
    for (int x : res) cout << x << " ";
    cout << "\n";
}

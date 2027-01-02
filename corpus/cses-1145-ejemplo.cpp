/* ---
titulo: Subsecuencia creciente más larga
problema: https://cses.fi/problemset/task/1145
original: Increasing Subsequence
tema: dp
nivel: 3
autor: ejemplo
vistas:
  fin: lista  # 1d crece list
entrada: |
  8
  7 3 5 3 6 2 9 8
salida: |
  4
--- */
// fin[k]: con qué número puede acabar, como poco, una subsecuencia de k + 1. Siempre está en orden.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> fin;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        auto it = lower_bound(fin.begin(), fin.end(), x);
        if (it == fin.end()) fin.push_back(x);
        else *it = x;
    }
    cout << fin.size() << "\n";
}

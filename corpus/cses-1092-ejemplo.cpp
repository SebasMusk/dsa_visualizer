/* ---
titulo: Dos grupos que suman lo mismo
problema: https://cses.fi/problemset/task/1092
original: Two Sets
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  uno: lista  # 1d crece list
  dos: lista  # 1d crece list
  grupo: lista  # 1d list
entrada: |
  7
salida: |
  YES
  3
  7 6 1
  4
  5 4 3 2
--- */
// Del más grande al más pequeño, cada número va al primer grupo si aún cabe.
#include <bits/stdc++.h>
using namespace std;

int main() {
    long long n;
    cin >> n;
    long long total = n * (n + 1) / 2;
    if (total % 2 == 1) {
        cout << "NO\n";
        return 0;
    }
    long long falta = total / 2;
    vector<int> uno, dos;
    for (int x = n; x >= 1; x--) {
        if (x <= falta) {
            uno.push_back(x);
            falta -= x;
        } else {
            dos.push_back(x);
        }
    }
    cout << "YES\n";
    for (auto& grupo : {uno, dos}) {
        cout << grupo.size() << "\n";
        for (int x : grupo) cout << x << " ";
        cout << "\n";
    }
}

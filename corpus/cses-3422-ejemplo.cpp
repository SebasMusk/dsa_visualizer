/* ---
titulo: Una tercera permutación, distinta de las otras dos en todo
problema: https://cses.fi/problemset/task/3422
original: Third Permutation
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  b: lista  # 1d list
  c: lista  # 1d cubetas entre_si identidad intercambia list
  mal: lista  # 1d crece identidad list mengua
entrada: |
  5
  2 4 1 5 3
  1 3 5 2 4
salida: |
  5 2 3 4 1
--- */
// Se empieza por una cualquiera. Mientras una posición esté mal, se le cambia el número con otra al azar, si el nuevo le vale. Hay n - 2 números que le
// valen, así que casi siempre se arregla a la primera.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n), b(n), c(n);
    for (int& x : a) cin >> x;
    for (int& x : b) cin >> x;
    if (n == 2) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    iota(c.begin(), c.end(), 1);
    mt19937 azar(5);
    vector<int> mal(n);                         // las que hay que revisar
    iota(mal.begin(), mal.end(), 0);
    while (!mal.empty()) {
        int i = mal.back();
        if (c[i] != a[i] && c[i] != b[i]) {
            mal.pop_back();
            continue;
        }
        int j = azar() % n;
        if (c[j] == a[i] || c[j] == b[i]) continue;
        swap(c[i], c[j]);
        mal.push_back(j);
    }
    for (int x : c) cout << x << " ";
    cout << "\n";
}

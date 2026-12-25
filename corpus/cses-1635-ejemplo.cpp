/* ---
titulo: De cuántas maneras se paga x, si importa el orden
problema: https://cses.fi/problemset/task/1635
original: Coin Combinations I
tema: dp
nivel: 1
autor: ejemplo
vistas:
  monedas: lista  # 1d list
  maneras: lista  # 1d list
entrada: |
  3 9
  2 3 5
salida: |
  8
--- */
// La última moneda puede ser cualquiera: maneras[x] = suma de maneras[x - c]. El bucle de fuera va por la cantidad y el de
// dentro por las monedas; al revés se contaría cada grupo de monedas una sola vez, sin mirar el orden.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> monedas(n), maneras(x + 1);
    for (int& c : monedas) cin >> c;
    maneras[0] = 1;
    for (int s = 1; s <= x; s++)
        for (int c : monedas)
            if (c <= s) maneras[s] = (maneras[s] + maneras[s - c]) % 1000000007;
    cout << maneras[x] << "\n";
}

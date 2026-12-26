/* ---
titulo: Qué cantidades se pueden pagar
problema: https://cses.fi/problemset/task/1745
original: Money Sums
tema: dp
nivel: 2
autor: ejemplo
vistas:
  monedas: lista  # 1d list
  llega: lista  # 1d list no_enteros
  sumas: lista  # 1d crece list
entrada: |
  4
  4 2 5 2
salida: |
  9
  2 4 5 6 7 8 9 11 13
--- */
// Con cada moneda se puede llegar a todo lo de antes, y a todo lo de antes más ella.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> monedas(n);
    for (int& x : monedas) cin >> x;
    int total = accumulate(monedas.begin(), monedas.end(), 0);
    vector<bool> llega(total + 1);
    llega[0] = true;
    for (int x : monedas)
        for (int s = total; s >= x; s--)        // hacia atrás, para no usar la misma moneda dos veces
            if (llega[s - x]) llega[s] = true;
    vector<int> sumas;
    for (int s = 1; s <= total; s++)
        if (llega[s]) sumas.push_back(s);
    cout << sumas.size() << "\n";
    for (int s : sumas) cout << s << " ";
    cout << "\n";
}

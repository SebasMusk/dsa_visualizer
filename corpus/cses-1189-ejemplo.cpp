/* ---
titulo: Repartir la comida alrededor de la mesa
problema: https://cses.fi/problemset/task/1189
original: Food Division
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
  b: lista  # 1d list
  pasa: lista  # 1d crece list ordena
entrada: |
  5
  4 0 1 5 2
  2 3 3 1 3
salida: |
  7
--- */
// Entre cada dos vecinos pasa una cantidad. Decidida una, las demás salen solas: son lo que sobra
// acumulado, menos lo mismo para todas. Con la mediana es con lo que menos se mueve.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n), b(n);
    for (int& x : a) cin >> x;
    for (int& x : b) cin >> x;
    vector<long long> pasa;
    long long sobra = 0;
    for (int i = 0; i < n; i++) {
        sobra += a[i] - b[i];
        pasa.push_back(sobra);
    }
    sort(pasa.begin(), pasa.end());
    long long mediana = pasa[n / 2], total = 0;
    for (long long x : pasa) total += abs(x - mediana);
    cout << total << "\n";
}

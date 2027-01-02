/* ---
titulo: Parejas sin divisores comunes
problema: https://cses.fi/problemset/task/2417
original: Counting Coprime Pairs
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  veces: lista  # 1d cuenta list
  mu: lista  # 1d list
entrada: |
  6
  4 6 15 7 20 9
salida: |
  8
--- */
// Se cuentan todas las parejas de múltiplos de 1, se quitan las de múltiplos de 2, de 3, de 5… y las de 6 se han quitado dos
// veces: se devuelven. Ese signo, o el 0 si un primo se repite, es la función de Möbius.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int mayor = *max_element(a.begin(), a.end());
    vector<int> veces(mayor + 1), mu(mayor + 1);
    for (int x : a) veces[x]++;
    mu[1] = 1;
    for (int i = 1; i <= mayor; i++)
        for (int j = 2 * i; j <= mayor; j += i) mu[j] -= mu[i];
    long long total = 0;
    for (int d = 1; d <= mayor; d++) {
        if (!mu[d]) continue;
        long long c = 0;                        // cuántos son múltiplos de d
        for (int j = d; j <= mayor; j += d) c += veces[j];
        total += mu[d] * c * (c - 1) / 2;
    }
    cout << total << "\n";
}

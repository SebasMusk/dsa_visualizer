/* ---
titulo: Un círculo partido en tramos que no pasen de k
problema: https://cses.fi/problemset/task/1191
original: Cyclic Array
tema: dirigidos
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list
  sig: funcional  # 1d list salta todos_saltan
entrada: |
  8 7
  3 2 4 1 5 2 3 3
salida: |
  4
--- */
// Desde cada sitio, el tramo llega lo más lejos que puede, y ahí empieza el siguiente: es un grafo con una flecha por nodo. Siguiéndolas se acaba en un ciclo, y empezando por un
// sitio del ciclo salen los menos tramos.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    long long k;
    cin >> n >> k;
    vector<long long> x(n);
    for (auto& v : x) cin >> v;
    vector<int> sig(n);                                 // dónde empieza el tramo siguiente al que empieza en i
    long long suma = 0;
    int j = 0;
    for (int i = 0; i < n; i++) {
        while (j < i + n && suma + x[j % n] <= k) {
            suma += x[j % n];
            j++;
        }
        sig[i] = j % n;
        suma -= x[i];
    }
    int p = 0;
    for (int i = 0; i < n; i++) p = sig[p];             // después de n pasos ya está en el ciclo
    int tramos = 0;
    for (int van = 0; van < n; tramos++) {
        van += (sig[p] - p + n - 1) % n + 1;            // si vuelve al mismo sitio, los n
        p = sig[p];
    }
    cout << tramos << "\n";
}

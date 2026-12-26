/* ---
titulo: Trozos que suman x: dos punteros
problema: https://cses.fi/problemset/task/1660
original: Subarray Sums I
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  7 7
  2 4 1 2 7 3 4
salida: |
  4
--- */
// Son todos positivos: si el trozo se pasa, hay que quitar por la izquierda; si no llega, añadir por la
// derecha. Ningún puntero vuelve atrás.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    long long x;
    cin >> n >> x;
    vector<int> a(n);
    for (int& v : a) cin >> v;
    long long suma = 0;
    int i = 0, cuantos = 0;
    for (int j = 0; j < n; j++) {
        suma += a[j];
        while (suma > x) suma -= a[i++];
        if (suma == x) cuantos++;
    }
    cout << cuantos << "\n";
}

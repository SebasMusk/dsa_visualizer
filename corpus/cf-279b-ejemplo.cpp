/* ---
titulo: Cuántos libros seguidos da tiempo a leer
problema: https://codeforces.com/problemset/problem/279/B
original: Books
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d list
entrada: |
  7 10
  3 4 6 2 1 5 3
salida: |
  3
--- */
// Una ventana que no pasa de t minutos: entra el libro de la derecha y, si se pasa, se sueltan los de la izquierda.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, t;
    cin >> n >> t;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int mejor = 0, suma = 0, izq = 0;
    for (int der = 0; der < n; der++) {
        suma += a[der];
        while (suma > t) suma -= a[izq++];
        mejor = max(mejor, der - izq + 1);
    }
    cout << mejor << "\n";
}

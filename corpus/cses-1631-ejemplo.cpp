/* ---
titulo: Dos amigos y una sola copia de cada libro
problema: https://cses.fi/problemset/task/1631
original: Reading Books
tema: voraces
nivel: 1
autor: ejemplo
vistas:
  libros: lista  # 1d list
entrada: |
  4
  3 9 2 1
salida: |
  18
--- */
// Tardan al menos lo que suman todos los libros, y también dos veces el más largo: mientras uno lo lee, el
// otro espera. Y con uno de esos dos tiempos siempre se puede.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<long long> libros(n);
    for (auto& t : libros) cin >> t;
    long long total = 0, largo = 0;
    for (long long t : libros) {
        total += t;
        largo = max(largo, t);
    }
    cout << max(total, 2 * largo) << "\n";
}

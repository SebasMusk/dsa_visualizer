/* ---
titulo: Una permutación con justo k inversiones
problema: https://cses.fi/problemset/task/2214
original: Inverse Inversions
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
entrada: |
  6 8
salida: |
  6 1 5 2 3 4
--- */
// Se escribe de izquierda a derecha. Poner el mayor de los que quedan crea una inversión con cada uno de los demás: si caben, se pone. Si no, se pone el
// menor, que no crea ninguna, y con uno menos ya cabrán.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    long long k;
    cin >> n >> k;
    int menor = 1, mayor = n;                   // los que quedan van de uno a otro
    while (menor <= mayor) {
        if (k >= mayor - menor) {
            k -= mayor - menor;
            cout << mayor-- << " ";
        } else cout << menor++ << " ";
    }
    cout << "\n";
}

/* ---
titulo: Vaciar dos montones de monedas
problema: https://cses.fi/problemset/task/1754
original: Coin Piles
tema: pasos
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  4 5
  3 3
  2 7
  6 2
salida: |
  YES
  YES
  NO
  NO
--- */
// Cada jugada quita 3 entre los dos, así que el total tiene que ser múltiplo de 3. Y si uno tiene más del doble que el
// otro, ni quitándole siempre 2 se acaba con él.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        long long a, b;
        cin >> a >> b;
        bool se_puede = (a + b) % 3 == 0 && a <= 2 * b && b <= 2 * a;
        cout << (se_puede ? "YES" : "NO") << "\n";
    }
}

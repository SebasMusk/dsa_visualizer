/* ---
titulo: Todo número es suma de cuatro cuadrados
problema: https://cses.fi/problemset/task/3355
original: Sum of Four Squares
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  dos: mapa  # geometria grupos map mapa_listas
entrada: |
  3
  30
  7
  16
salida: |
  1 2 0 5
  1 2 1 1
  0 4 0 0
--- */
// Lagrange asegura que siempre se puede. Se guardan las sumas de dos cuadrados, y se busca una que con otra dé n: es lo mismo que
// encontrar dos que suman x. Si n es múltiplo de 4 apenas hay maneras, pero vale la de n / 4 con todo el doble.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, por = 1;
        cin >> n;
        while (n % 4 == 0) n /= 4, por *= 2;
        unordered_map<int, pair<int, int>> dos;
        bool listo = false;
        for (int a = 0; a * a <= n && !listo; a++)
            for (int b = a; a * a + b * b <= n; b++) {
                int s = a * a + b * b;
                dos[s] = {a, b};
                auto it = dos.find(n - s);
                if (it != dos.end()) {
                    auto [c, d] = it->second;
                    cout << a * por << " " << b * por << " " << c * por << " " << d * por << "\n";
                    listo = true;
                    break;
                }
            }
    }
}

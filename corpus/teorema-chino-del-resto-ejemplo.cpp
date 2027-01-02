/* ---
titulo: Teorema chino del resto
tema: numeros
nivel: 2
autor: ejemplo
vistas:
entrada: |
  3
  2 3
  3 5
  2 7
salida: |
  23 105
--- */
// Se busca x sabiendo su resto al dividir por varios módulos sin factores comunes. x empieza cumpliendo el
// primero y va sumando el producto de los ya cumplidos, que no los estropea.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int k;
    cin >> k;
    long long x = 0, paso = 1;
    while (k--) {
        long long resto, mod;
        cin >> resto >> mod;
        while (x % mod != resto) x += paso;
        paso *= mod;
    }
    cout << x << " " << paso << "\n";
}

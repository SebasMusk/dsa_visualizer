/* ---
titulo: Inserción
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d list ordena_a_mano
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
--- */
// Como al colocar cartas: cada una se desliza a la izquierda hasta su sitio.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int i = 1; i < n; i++) {
        int carta = a[i], j = i;
        while (j > 0 && a[j - 1] > carta) {
            a[j] = a[j - 1];
            j--;
        }
        a[j] = carta;
    }
    for (int x : a) cout << x << " ";
    cout << "\n";
}

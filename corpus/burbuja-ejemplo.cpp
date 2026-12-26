/* ---
titulo: Burbuja
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano seguidos
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
--- */
// En cada vuelta el mayor sube hasta el final, cambiando parejas desordenadas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int fin = n - 1; fin > 0; fin--) {
        bool cambia = false;
        for (int j = 0; j < fin; j++) {
            if (a[j] > a[j + 1]) {
                swap(a[j], a[j + 1]);
                cambia = true;
            }
        }
        if (!cambia) break;                 // ya está ordenado
    }
    for (int x : a) cout << x << " ";
    cout << "\n";
}

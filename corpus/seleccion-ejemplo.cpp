/* ---
titulo: Selección
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
--- */
// El hueco i se rellena con el menor de los que quedan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int i = 0; i < n; i++) {
        int menor = i;
        for (int j = i + 1; j < n; j++)
            if (a[j] < a[menor]) menor = j;
        swap(a[i], a[menor]);
    }
    for (int x : a) cout << x << " ";
    cout << "\n";
}

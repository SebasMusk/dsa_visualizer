/* ---
titulo: Heapsort
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: monticulo  # 1d entre_si hijos0 intercambia list ordena_a_mano seguidos
entrada: |
  7
  5 2 9 1 6 3 4
salida: |
  1 2 3 4 5 6 9
--- */
// La propia lista se convierte en un montículo: el mayor queda en a[0], y se manda al final.
#include <bits/stdc++.h>
using namespace std;

void baja(vector<int>& a, int i, int n) {
    while (2 * i + 1 < n) {
        int hijo = 2 * i + 1;
        if (hijo + 1 < n && a[hijo + 1] > a[hijo]) hijo++;
        if (a[i] >= a[hijo]) break;
        swap(a[i], a[hijo]);
        i = hijo;
    }
}

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    for (int i = n / 2 - 1; i >= 0; i--) baja(a, i, n);
    for (int fin = n - 1; fin > 0; fin--) {
        swap(a[0], a[fin]);
        baja(a, 0, fin);
    }
    for (int x : a) cout << x << " ";
    cout << "\n";
}

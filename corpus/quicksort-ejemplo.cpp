/* ---
titulo: Quicksort
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: barras  # 1d entre_si intercambia list ordena_a_mano
entrada: |
  8
  5 2 9 1 6 3 8 4
salida: |
  1 2 3 4 5 6 8 9
--- */
// Se elige un pivote y se dejan los menores a su izquierda; luego, cada lado por separado.
#include <bits/stdc++.h>
using namespace std;

void ordena(vector<int>& a, int l, int r) {
    if (l >= r) return;
    int pivote = a[r], corte = l;
    for (int i = l; i < r; i++) {
        if (a[i] < pivote) {
            swap(a[i], a[corte]);
            corte++;
        }
    }
    swap(a[corte], a[r]);                   // el pivote, a su sitio definitivo
    ordena(a, l, corte - 1);
    ordena(a, corte + 1, r);
}

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    ordena(a, 0, n - 1);
    for (int x : a) cout << x << " ";
    cout << "\n";
}

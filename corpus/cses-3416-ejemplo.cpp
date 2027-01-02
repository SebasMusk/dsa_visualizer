/* ---
titulo: Rectángulos con todas las letras
problema: https://cses.fi/problemset/task/3416
original: All Letter Subgrid Count II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  g: rejilla  # dos_indices list textos
  letras: lista  # 1d list
  atras: lista  # 1d list seguidos
entrada: |
  3 2
  AAB
  ABA
  AAA
salida: |
  19
--- */
// Con las filas de arriba y de abajo fijas, cada columna es un conjunto de letras: una máscara. Cuántos trozos de columnas las tienen todas se cuenta con dos punteros. Un or no
// se puede deshacer, así que se guarda en dos mitades: lo que hay de cada posición a la mitad, y lo que se ha añadido después.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    cin >> n >> k;
    vector<string> g(n);
    for (string& f : g) cin >> f;
    int todas = (1 << k) - 1;
    long long total = 0;
    for (int arriba = 0; arriba < n; arriba++) {
        vector<int> letras(n);
        for (int abajo = arriba; abajo < n; abajo++) {
            for (int j = 0; j < n; j++) letras[j] |= 1 << (g[abajo][j] - 'A');
            vector<int> atras(n + 1);           // atras[l]: lo que hay de l a la mitad
            int delante = 0, mitad = -1, l = 0;
            for (int r = 0; r < n; r++) {
                delante |= letras[r];
                while (l <= r && ((l <= mitad ? atras[l] : 0) | delante) == todas) {
                    if (l > mitad) {            // se acabó la primera mitad: todo lo de delante pasa a ella
                        atras[r] = letras[r];
                        for (int j = r - 1; j >= l; j--) atras[j] = atras[j + 1] | letras[j];
                        mitad = r;
                        delante = 0;
                        if (atras[l] != todas) break;
                    }
                    l++;
                }
                total += l;                     // empezando en cualquiera de antes de l, están todas
            }
        }
    }
    cout << total << "\n";
}

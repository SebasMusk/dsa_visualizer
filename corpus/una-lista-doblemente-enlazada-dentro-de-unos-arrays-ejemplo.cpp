/* ---
titulo: Una lista doblemente enlazada dentro de unos arrays
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
entrada: |
  7
  P 0 5
  P 1 8
  P 1 7
  P 0 3
  Q 2
  P 3 9
  Q 1
salida: |
  3 7 9
--- */
// Cada nodo es una posición: valor[i], y quién tiene antes y después. El 0 hace de principio y de final a la vez, y así
// poner y quitar no tiene casos especiales. «P k x» pone x detrás del k-ésimo que se puso; «Q k» quita ese.
#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int valor[N], antes[N], despues[N], nodos;

void pon(int k, int x) {
    int i = ++nodos;
    valor[i] = x;
    antes[i] = k;
    despues[i] = despues[k];
    antes[despues[k]] = i;
    despues[k] = i;
}

void quita(int k) {
    despues[antes[k]] = despues[k];
    antes[despues[k]] = antes[k];
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        char que;
        int k, x;
        cin >> que >> k;
        if (que == 'P') {
            cin >> x;
            pon(k, x);
        } else {
            quita(k);
        }
    }
    for (int i = despues[0]; i; i = despues[i]) cout << valor[i] << " ";
    cout << "\n";
}

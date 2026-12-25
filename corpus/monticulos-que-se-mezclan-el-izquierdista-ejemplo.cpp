/* ---
titulo: Montículos que se mezclan: el izquierdista
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  cima: lista  # 1d identidad list
entrada: |
  6 8
  7 3 9 4 1 6
  J 1 2
  J 3 4
  J 5 6
  J 1 3
  S 1
  J 1 5
  S 1
  S 5
salida: |
  3
  1
  -1
--- */
// Mezclar dos montículos normales obliga a pasar los elementos de uno en uno. En este se baja siempre por la derecha, y
// se cuida de que por ahí el camino sea corto: si el hijo derecho es más hondo que el izquierdo, se cambian de lado.
// «J a b» junta el montículo b con el a; «S a» saca el menor del a, o dice -1 si está vacío.
#include <bits/stdc++.h>
using namespace std;

const int N = 100005;
int valor[N], izq[N], der[N], corto[N];         // corto: cuántos pasos a la derecha hay hasta salirse
int cima[N];

int mezcla(int a, int b) {
    if (!a || !b) return a + b;
    if (valor[b] < valor[a]) swap(a, b);
    der[a] = mezcla(der[a], b);
    if (corto[izq[a]] < corto[der[a]]) swap(izq[a], der[a]);
    corto[a] = corto[der[a]] + 1;
    return a;
}

int main() {
    int n, q;
    cin >> n >> q;
    for (int i = 1; i <= n; i++) {
        cin >> valor[i];
        cima[i] = i;
        corto[i] = 1;
    }
    while (q--) {
        char que;
        int a, b;
        cin >> que >> a;
        if (que == 'J') {
            cin >> b;
            cima[a] = mezcla(cima[a], cima[b]);
            cima[b] = 0;
        } else if (!cima[a]) {
            cout << -1 << "\n";
        } else {
            int t = cima[a];
            cout << valor[t] << "\n";
            cima[a] = mezcla(izq[t], der[t]);
        }
    }
}

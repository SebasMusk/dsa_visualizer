/* ---
titulo: Cortar y pegar trozos de un texto: treap en arrays
problema: https://cses.fi/problemset/task/2072
original: Cut and Paste
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  7 2
  CABALLO
  3 5
  2 4
salida: |
  CBALALO
--- */
// Un treap en el que la posición de cada letra no se guarda: es cuántas quedan a su izquierda. Partir el árbol por una
// posición y volver a juntar dos trozos cuesta lo que mide de alto, así que se puede cortar y pegar sin mover las letras.
#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
int izq[N], der[N], tam[N], suerte[N];
char letra[N];

void cuenta(int t) { tam[t] = tam[izq[t]] + 1 + tam[der[t]]; }

void parte(int t, int k, int& a, int& b) {     // en a, los k primeros; en b, los demás
    if (!t) {
        a = b = 0;
        return;
    }
    if (tam[izq[t]] < k) {
        parte(der[t], k - tam[izq[t]] - 1, der[t], b);
        a = t;
    } else {
        parte(izq[t], k, a, izq[t]);
        b = t;
    }
    cuenta(t);
}

int junta(int a, int b) {                      // todo lo de a va antes que lo de b
    if (!a || !b) return a + b;
    if (suerte[a] > suerte[b]) {
        der[a] = junta(der[a], b);
        cuenta(a);
        return a;
    }
    izq[b] = junta(a, izq[b]);
    cuenta(b);
    return b;
}

void escribe(int t) {
    if (!t) return;
    escribe(izq[t]);
    cout << letra[t];
    escribe(der[t]);
}

int main() {
    mt19937 azar(5);
    int n, m, raiz = 0;
    cin >> n >> m;
    for (int i = 1; i <= n; i++) {
        cin >> letra[i];
        tam[i] = 1;
        suerte[i] = azar() % 1000000;
        raiz = junta(raiz, i);
    }
    while (m--) {
        int l, r, a, b, c;
        cin >> l >> r;
        parte(raiz, r, a, c);
        parte(a, l - 1, a, b);
        raiz = junta(junta(a, c), b);          // el trozo [l, r], al final
    }
    escribe(raiz);
    cout << "\n";
}

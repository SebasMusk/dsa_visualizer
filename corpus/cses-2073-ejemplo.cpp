/* ---
titulo: Dar la vuelta a trozos de un texto: treap con avisos
problema: https://cses.fi/problemset/task/2073
original: Substring Reversals
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  6 2
  MARTES
  2 5
  1 4
salida: |
  RTEMAS
--- */
// Como en cortar y pegar, la posición es cuántos quedan a la izquierda. Para dar la vuelta a un trozo basta con apuntarlo
// en su raíz: cambiar izquierda por derecha en todos sus nodos se va haciendo al bajar por ellos.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    char letra;
    int suerte, tam = 1;
    bool girar = false;
    Nodo *izq = nullptr, *der = nullptr;
    Nodo(char c, int s) : letra(c), suerte(s) {}
};

int tam(Nodo* t) { return t ? t->tam : 0; }

void baja(Nodo* t) {
    if (!t->girar) return;
    swap(t->izq, t->der);
    if (t->izq) t->izq->girar ^= true;
    if (t->der) t->der->girar ^= true;
    t->girar = false;
}

void parte(Nodo* t, int k, Nodo*& a, Nodo*& b) {
    if (!t) {
        a = b = nullptr;
        return;
    }
    baja(t);
    if (tam(t->izq) < k) {
        parte(t->der, k - tam(t->izq) - 1, t->der, b);
        a = t;
    } else {
        parte(t->izq, k, a, t->izq);
        b = t;
    }
    t->tam = tam(t->izq) + 1 + tam(t->der);
}

Nodo* junta(Nodo* a, Nodo* b) {
    if (!a || !b) return a ? a : b;
    Nodo* t;
    if (a->suerte > b->suerte) {
        baja(a);
        a->der = junta(a->der, b);
        t = a;
    } else {
        baja(b);
        b->izq = junta(a, b->izq);
        t = b;
    }
    t->tam = tam(t->izq) + 1 + tam(t->der);
    return t;
}

void escribe(Nodo* t) {
    if (!t) return;
    baja(t);
    escribe(t->izq);
    cout << t->letra;
    escribe(t->der);
}

int main() {
    mt19937 azar(5);
    int n, m;
    cin >> n >> m;
    Nodo* raiz = nullptr;
    for (int i = 0; i < n; i++) {
        char c;
        cin >> c;
        raiz = junta(raiz, new Nodo(c, azar() % 1000000));
    }
    while (m--) {
        int l, r;
        cin >> l >> r;
        Nodo *a, *b, *c;
        parte(raiz, r, a, c);
        parte(a, l - 1, a, b);
        b->girar ^= true;
        raiz = junta(junta(a, b), c);
    }
    escribe(raiz);
    cout << "\n";
}

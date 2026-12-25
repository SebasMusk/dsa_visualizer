/* ---
titulo: Árbol AVL: rotaciones
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  7
  10 20 30 25 28 5 4
salida: |
  4 5 10 20 25 28 30
  3
--- */
// Un árbol de búsqueda en el que un lado nunca es más de un piso más alto que el otro: en cuanto pasa, se rota.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int valor, alto = 1;
    Nodo *izq = nullptr, *der = nullptr;
    Nodo(int v) : valor(v) {}
};

int alto(Nodo* t) { return t ? t->alto : 0; }

void mide(Nodo* t) { t->alto = 1 + max(alto(t->izq), alto(t->der)); }

Nodo* a_la_derecha(Nodo* t) {            // sube el hijo izquierdo
    Nodo* sube = t->izq;
    t->izq = sube->der;
    sube->der = t;
    mide(t);
    mide(sube);
    return sube;
}

Nodo* a_la_izquierda(Nodo* t) {          // sube el hijo derecho
    Nodo* sube = t->der;
    t->der = sube->izq;
    sube->izq = t;
    mide(t);
    mide(sube);
    return sube;
}

Nodo* mete(Nodo* t, int v) {
    if (!t) return new Nodo(v);
    if (v == t->valor) return t;
    if (v < t->valor) t->izq = mete(t->izq, v);
    else t->der = mete(t->der, v);
    mide(t);
    int pesa = alto(t->izq) - alto(t->der);
    if (pesa > 1) {
        if (v > t->izq->valor) t->izq = a_la_izquierda(t->izq);
        return a_la_derecha(t);
    }
    if (pesa < -1) {
        if (v < t->der->valor) t->der = a_la_derecha(t->der);
        return a_la_izquierda(t);
    }
    return t;
}

void escribe(Nodo* t) {
    if (!t) return;
    escribe(t->izq);
    cout << t->valor << " ";
    escribe(t->der);
}

int main() {
    int n;
    cin >> n;
    Nodo* raiz = nullptr;
    while (n--) {
        int v;
        cin >> v;
        raiz = mete(raiz, v);
    }
    escribe(raiz);
    cout << "\n" << alto(raiz) << "\n";
}

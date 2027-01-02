/* ---
titulo: Ordenar dando la vuelta a tramos: un treap
problema: https://cses.fi/problemset/task/2075
original: Reversal Sorting
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
entrada: |
  5
  3 5 1 4 2
salida: |
  5
  1 3
  2 5
  3 4
  4 4
  5 5
--- */
// Se pone el 1 en su sitio dando la vuelta al tramo que va hasta él, luego el 2… Son n vueltas como mucho, pero de tramos largos: un treap las hace cortando y pegando, y apunta la vuelta
// para darla cuando haga falta. Cada nodo sabe cuál es el menor de los suyos, y así se encuentra el siguiente.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int valor, menor, tam = 1;
    unsigned prioridad;
    bool girado = false;
    Nodo *izq = nullptr, *der = nullptr;
};

int tam(Nodo* t) { return t ? t->tam : 0; }
int menor(Nodo* t) { return t ? t->menor : INT_MAX; }

void baja(Nodo* t) {
    if (!t->girado) return;
    swap(t->izq, t->der);
    if (t->izq) t->izq->girado ^= true;
    if (t->der) t->der->girado ^= true;
    t->girado = false;
}

Nodo* sube(Nodo* t) {
    t->tam = tam(t->izq) + 1 + tam(t->der);
    t->menor = min({t->valor, menor(t->izq), menor(t->der)});
    return t;
}

pair<Nodo*, Nodo*> corta(Nodo* t, int k) {      // los k primeros, y los demás
    if (!t) return {nullptr, nullptr};
    baja(t);
    if (tam(t->izq) >= k) {
        auto [a, b] = corta(t->izq, k);
        t->izq = b;
        return {a, sube(t)};
    }
    auto [a, b] = corta(t->der, k - tam(t->izq) - 1);
    t->der = a;
    return {sube(t), b};
}

Nodo* pega(Nodo* a, Nodo* b) {
    if (!a || !b) return a ? a : b;
    baja(a);
    baja(b);
    if (a->prioridad > b->prioridad) {
        a->der = pega(a->der, b);
        return sube(a);
    }
    b->izq = pega(a, b->izq);
    return sube(b);
}

int donde_menor(Nodo* t) {                      // en qué puesto está el menor, contando desde 1
    baja(t);
    if (t->valor == t->menor) return tam(t->izq) + 1;
    if (menor(t->izq) == t->menor) return donde_menor(t->izq);
    return tam(t->izq) + 1 + donde_menor(t->der);
}

int main() {
    int n;
    cin >> n;
    mt19937 azar(7);
    Nodo* t = nullptr;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        t = pega(t, new Nodo{x, x, 1, (unsigned)azar()});
    }
    cout << n << "\n";
    for (int i = 1; i <= n; i++) {              // t: los que faltan por colocar
        int k = donde_menor(t);
        cout << i << " " << i + k - 1 << "\n";
        auto [a, resto] = corta(t, k);
        a->girado ^= true;
        auto [hecho, quedan] = corta(a, 1);     // el menor, que ha pasado al principio
        t = pega(quedan, resto);
    }
}

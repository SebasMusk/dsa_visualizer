/* ---
titulo: Un unordered_map hecho a mano
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
entrada: |
  9
  + 7 1
  + 12 5
  + 3 8
  + 2 6
  ? 12
  - 7
  ? 7
  + 12 9
  ? 12
salida: |
  5
  no
  9
--- */
// La clave dice en qué casilla va: clave % M. Las que caen en la misma cuelgan de ella en una lista enlazada, que será
// corta si hay bastantes casillas: así buscar, poner y quitar cuestan un puñado de pasos, haya los que haya.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int clave, valor;
    Nodo* sig;
};

const int M = 5;                                // en serio, un primo más grande que lo que se vaya a guardar
Nodo* tabla[M];

Nodo* busca(int clave) {
    Nodo* p = tabla[clave % M];
    while (p && p->clave != clave) p = p->sig;
    return p;
}

void pon(int clave, int valor) {
    Nodo* p = busca(clave);
    if (p) p->valor = valor;
    else tabla[clave % M] = new Nodo{clave, valor, tabla[clave % M]};
}

void quita(int clave) {
    Nodo** p = &tabla[clave % M];               // quién señala al que se mira: la casilla, o el de antes
    while (*p && (*p)->clave != clave) p = &(*p)->sig;
    if (*p) {
        Nodo* fuera = *p;
        *p = fuera->sig;
        delete fuera;
    }
}

int main() {
    int q;
    cin >> q;
    while (q--) {
        char que;
        int clave, valor;
        cin >> que >> clave;
        if (que == '+') {
            cin >> valor;
            pon(clave, valor);
        } else if (que == '-') {
            quita(clave);
        } else {
            Nodo* p = busca(clave);
            if (p) cout << p->valor << "\n";
            else cout << "no\n";
        }
    }
}

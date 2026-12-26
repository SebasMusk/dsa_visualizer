/* ---
titulo: Preorden, inorden y postorden
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  pre: lista  # 1d crece list
  ino: lista  # 1d crece list
  post: lista  # 1d crece list
entrada: |
  4 2 6 1 3 5
salida: |
  preorden:  4 2 1 3 6 5
  inorden:   1 2 3 4 5 6
  postorden: 1 3 2 5 6 4
--- */
// Los tres recorridos se diferencian solo en cuándo se apunta el nodo: antes, entre sus hijos o después.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int valor;
    Nodo *izq = nullptr, *der = nullptr;
};

Nodo* mete(Nodo* raiz, int x) {             // un árbol de búsqueda, para tener algo que recorrer
    if (!raiz) return new Nodo{x};
    if (x < raiz->valor) raiz->izq = mete(raiz->izq, x);
    else raiz->der = mete(raiz->der, x);
    return raiz;
}

vector<int> pre, ino, post;

void recorre(Nodo* nodo) {
    if (!nodo) return;
    pre.push_back(nodo->valor);
    recorre(nodo->izq);
    ino.push_back(nodo->valor);
    recorre(nodo->der);
    post.push_back(nodo->valor);
}

int main() {
    Nodo* raiz = nullptr;
    int x;
    while (cin >> x) raiz = mete(raiz, x);
    recorre(raiz);
    cout << "preorden:  ";
    for (int v : pre) cout << v << " ";
    cout << "\ninorden:   ";
    for (int v : ino) cout << v << " ";
    cout << "\npostorden: ";
    for (int v : post) cout << v << " ";
    cout << "\n";
}

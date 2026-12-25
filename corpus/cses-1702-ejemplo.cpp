/* ---
titulo: Reconstruir un árbol desde dos recorridos
problema: https://cses.fi/problemset/task/1702
original: Tree Traversals
tema: arboles
nivel: 2
autor: ejemplo
vistas:
  pre: lista  # 1d list
  ino: lista  # 1d list
entrada: |
  6
  4 2 1 3 6 5
  1 2 3 4 5 6
salida: |
  1 3 2 5 6 4
--- */
// El primero del preorden es la raíz. En el inorden, lo de su izquierda es un hijo y lo de su derecha, el otro.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int valor;
    Nodo *izq = nullptr, *der = nullptr;
};

int n, sig = 0;                             // sig: por dónde va el preorden
vector<int> pre, ino;

Nodo* monta(int l, int r) {                 // el árbol de ino[l..r)
    if (l == r) return nullptr;
    Nodo* raiz = new Nodo{pre[sig++]};
    int m = find(ino.begin() + l, ino.begin() + r, raiz->valor) - ino.begin();
    raiz->izq = monta(l, m);
    raiz->der = monta(m + 1, r);
    return raiz;
}

void postorden(Nodo* u) {
    if (!u) return;
    postorden(u->izq);
    postorden(u->der);
    cout << u->valor << " ";
}

int main() {
    cin >> n;
    pre.resize(n);
    ino.resize(n);
    for (int& x : pre) cin >> x;
    for (int& x : ino) cin >> x;
    Nodo* raiz = monta(0, n);
    postorden(raiz);
    cout << "\n";
}

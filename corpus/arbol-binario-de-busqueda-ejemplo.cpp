/* ---
titulo: Árbol binario de búsqueda
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  orden: lista  # 1d crece list
entrada: |
  8
  50 30 70 20 40 60 80 35
salida: |
  20 30 35 40 50 60 70 80
--- */
// A la izquierda de cada nodo van los menores y a la derecha, los demás. Para meter uno se baja desde la raíz, eligiendo lado, hasta dar con un hueco. Y recorriendo
// izquierda, nodo, derecha salen en orden.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int clave;
    Nodo *izq, *der;
    Nodo(int k) : clave(k), izq(NULL), der(NULL) {}
};

Nodo* inserta(Nodo* t, int k) {
    if (t == NULL) return new Nodo(k);
    if (k < t->clave) t->izq = inserta(t->izq, k);
    else t->der = inserta(t->der, k);
    return t;
}

vector<int> orden;
void recorre(Nodo* t) {
    if (!t) return;
    recorre(t->izq);
    orden.push_back(t->clave);
    recorre(t->der);
}

int main() {
    int n;
    cin >> n;
    Nodo* raiz = NULL;
    for (int i = 0; i < n; i++) {
        int k;
        cin >> k;
        raiz = inserta(raiz, k);
    }
    recorre(raiz);
    for (int x : orden) cout << x << " ";
    cout << endl;
}

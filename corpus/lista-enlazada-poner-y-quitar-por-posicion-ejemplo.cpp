/* ---
titulo: Lista enlazada: poner y quitar por posición
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
entrada: |
  7
  pon 0 5
  pon 1 8
  pon 1 6
  pon 3 9
  quita 0
  pon 2 7
  quita 1
salida: |
  6 7 9
--- */
// Para poner o quitar en la posición k hay que pararse en el nodo anterior y cambiar su puntero.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int valor;
    Nodo* sig;
};

int main() {
    Nodo cabeza{0, nullptr};                // un nodo de mentira: así el primero no es un caso aparte
    int q;
    cin >> q;
    while (q--) {
        string orden;
        int k;
        cin >> orden >> k;
        Nodo* antes = &cabeza;
        for (int i = 0; i < k; i++) antes = antes->sig;
        if (orden == "pon") {
            int x;
            cin >> x;
            antes->sig = new Nodo{x, antes->sig};
        } else {
            Nodo* fuera = antes->sig;
            antes->sig = fuera->sig;
            delete fuera;
        }
    }
    for (Nodo* p = cabeza.sig; p; p = p->sig) cout << p->valor << " ";
    cout << "\n";
}

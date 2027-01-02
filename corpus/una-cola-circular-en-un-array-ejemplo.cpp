/* ---
titulo: Una cola circular en un array
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  cola.datos: lista  # clase:Cola 1d list
entrada: |
  4 10
  mete 5
  mete 8
  mete 2
  saca
  mete 7
  mete 1
  mete 6
  saca
  saca
  mete 9
salida: |
  5
  llena
  8
  2
--- */
// Con sitio para k, al llegar al final del array se vuelve al principio: (i + 1) % k. Así no hay que mover nada.
#include <bits/stdc++.h>
using namespace std;

struct Cola {
    vector<int> datos;
    int primero = 0, cuantos = 0;

    Cola(int k) : datos(k) {}

    bool mete(int x) {
        if (cuantos == (int)datos.size()) return false;
        datos[(primero + cuantos) % datos.size()] = x;
        cuantos++;
        return true;
    }

    int saca() {
        int x = datos[primero];
        primero = (primero + 1) % datos.size();
        cuantos--;
        return x;
    }
};

int main() {
    int k, q;
    cin >> k >> q;
    Cola cola(k);
    while (q--) {
        string que;
        cin >> que;
        if (que == "mete") {
            int x;
            cin >> x;
            if (!cola.mete(x)) cout << "llena\n";
        } else if (cola.cuantos == 0) {
            cout << "vacía\n";
        } else {
            cout << cola.saca() << "\n";
        }
    }
}

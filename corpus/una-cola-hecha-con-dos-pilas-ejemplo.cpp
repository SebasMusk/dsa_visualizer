/* ---
titulo: Una cola hecha con dos pilas
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  entrada: pila  # 1d mengua stack
  salida: pila  # 1d mengua stack
entrada: |
  8
  mete 4
  mete 7
  mete 1
  saca
  mete 9
  saca
  saca
  saca
salida: |
  4
  7
  1
  9
--- */
// Se mete en una pila y se saca de la otra. Al volcarla, el orden se da la vuelta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int q;
    cin >> q;
    stack<int> entrada, salida;
    while (q--) {
        string orden;
        cin >> orden;
        if (orden == "mete") {
            int x;
            cin >> x;
            entrada.push(x);
            continue;
        }
        if (salida.empty())
            while (!entrada.empty()) {
                salida.push(entrada.top());
                entrada.pop();
            }
        if (salida.empty()) {
            cout << "vacía\n";
        } else {
            cout << salida.top() << "\n";
            salida.pop();
        }
    }
}

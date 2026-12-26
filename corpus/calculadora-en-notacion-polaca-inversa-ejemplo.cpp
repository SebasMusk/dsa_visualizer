/* ---
titulo: Calculadora en notación polaca inversa
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  pila: pila  # 1d mengua stack
entrada: |
  5 1 2 + 4 * + 3 -
salida: |
  14
--- */
// Los números se apilan. Un signo saca los dos de arriba y apila el resultado.
#include <bits/stdc++.h>
using namespace std;

int main() {
    stack<long long> pila;
    string ficha;
    while (cin >> ficha) {
        if (ficha == "+" || ficha == "-" || ficha == "*") {
            long long b = pila.top();
            pila.pop();
            long long a = pila.top();
            pila.pop();
            if (ficha == "+") pila.push(a + b);
            else if (ficha == "-") pila.push(a - b);
            else pila.push(a * b);
        } else {
            pila.push(stoll(ficha));
        }
    }
    cout << pila.top() << "\n";
}

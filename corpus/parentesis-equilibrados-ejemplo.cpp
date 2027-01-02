/* ---
titulo: Paréntesis equilibrados
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  s: texto  # str texto
  pareja: mapa  # fija map mapa
  st: pila  # 1d mengua no_enteros stack
entrada: |
  ([]{()})[
salida: |
  NO
--- */
// Lo último que se abre es lo primero que se tiene que cerrar: eso es una pila. Al cerrar, lo de arriba
// tiene que ser su pareja; y al final no puede quedar nada abierto.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    map<char, char> pareja = {{')', '('}, {']', '['}, {'}', '{'}};
    stack<char> st;
    bool bien = true;
    for (char ch : s) {
        if (pareja.count(ch)) {
            if (st.empty() || st.top() != pareja[ch]) {
                bien = false;
                break;
            }
            st.pop();
        } else {
            st.push(ch);
        }
    }
    cout << (bien && st.empty() ? "SI" : "NO") << "\n";
}

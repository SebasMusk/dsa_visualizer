/* ---
titulo: Escribir todos los paréntesis correctos
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  todos: lista  # crece list textos
entrada: |
  6
salida: |
  5
  ((()))
  (()())
  (())()
  ()(())
  ()()()
--- */
// Vuelta atrás: se abre si aún quedan por abrir y se cierra si hay alguno abierto.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<string> todos;
string s;

void escribe(int abiertos, int faltan) {    // faltan: huecos por rellenar
    if (faltan == 0) {
        todos.push_back(s);
        return;
    }
    if (abiertos < faltan) {
        s.push_back('(');
        escribe(abiertos + 1, faltan - 1);
        s.pop_back();
    }
    if (abiertos > 0) {
        s.push_back(')');
        escribe(abiertos - 1, faltan - 1);
        s.pop_back();
    }
}

int main() {
    cin >> n;
    escribe(0, n);
    cout << todos.size() << "\n";
    for (auto& t : todos) cout << t << "\n";
}

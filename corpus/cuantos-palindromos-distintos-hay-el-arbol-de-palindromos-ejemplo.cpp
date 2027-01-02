/* ---
titulo: Cuántos palíndromos distintos hay: el árbol de palíndromos
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  sig: trie  # 2d crea_nodo dos_indices list parejas salta2
  enlace: funcional  # 1d list salta todos_saltan
  largo: lista  # 1d list
  s: texto  # str texto
entrada: |
  abaabb
salida: |
  6
--- */
// Un nodo por palíndromo, y una arista con la letra que se le pone a cada lado. Al leer una letra, el palíndromo más largo
// que acaba en ella sale de alargar uno que acababa justo antes: se prueban por el enlace, del más largo al más corto.
#include <bits/stdc++.h>
using namespace std;

const int N = 300005;
int sig[N][26], enlace[N], largo[N], nodos = 2, ultimo = 2;     // 1: el de largo -1, del que salen los impares. 2: el vacío

int main() {
    string s;
    cin >> s;
    largo[1] = -1;
    enlace[1] = enlace[2] = 1;
    for (int i = 0; i < (int)s.size(); i++) {
        auto cabe = [&](int p) {                // ¿hay a los dos lados la misma letra?
            while (i - largo[p] - 1 < 0 || s[i - largo[p] - 1] != s[i]) p = enlace[p];
            return p;
        };
        int c = s[i] - 'a', p = cabe(ultimo);
        if (!sig[p][c]) {
            int nuevo = ++nodos;
            largo[nuevo] = largo[p] + 2;
            enlace[nuevo] = largo[nuevo] == 1 ? 2 : sig[cabe(enlace[p])][c];
            sig[p][c] = nuevo;
        }
        ultimo = sig[p][c];
    }
    cout << nodos - 2 << "\n";
}

/* ---
titulo: Trie con punteros
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  q: texto  # str texto
entrada: |
  5
  casa
  caso
  cal
  sol
  sala
  caso
salida: |
  SI
--- */
// Un árbol con una letra en cada rama: las palabras que empiezan igual comparten el camino. Para buscar una se baja letra a letra; si falta una rama, no está, y si se llega
// al final, falta ver si ahí acababa alguna.
#include <bits/stdc++.h>
using namespace std;

struct Trie {
    map<char, Trie*> hijos;
    bool fin = false;
};

int main() {
    int n;
    cin >> n;
    Trie* raiz = new Trie();
    for (int i = 0; i < n; i++) {
        string s;
        cin >> s;
        Trie* t = raiz;
        for (char c : s) {
            if (!t->hijos.count(c)) t->hijos[c] = new Trie();
            t = t->hijos[c];
        }
        t->fin = true;
    }
    string q;
    cin >> q;
    Trie* t = raiz;
    for (char c : q) {
        if (!t->hijos.count(c)) {
            cout << "NO\n";
            return 0;
        }
        t = t->hijos[c];
    }
    cout << (t->fin ? "SI" : "NO") << "\n";
}

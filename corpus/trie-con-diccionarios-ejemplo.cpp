/* ---
titulo: Trie con diccionarios
tema: cadenas
nivel: 1
autor: ejemplo
vistas:
  palabra: texto  # str texto
entrada: |
  casa caso sol sala
salida: |
  12
--- */
// Un árbol con una letra en cada rama: las palabras que empiezan igual comparten el camino. Cada nodo lleva un diccionario {letra: nodo}, y se crean según hacen falta.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    map<char, Nodo*> hijos;
    bool fin = false;                       // ¿acaba aquí una palabra?
};

int cuenta(Nodo* nodo) {
    int total = 1;
    for (auto [letra, h] : nodo->hijos) total += cuenta(h);
    return total;
}

int main() {
    Nodo* trie = new Nodo;
    string palabra;
    while (cin >> palabra) {
        Nodo* nodo = trie;
        for (char letra : palabra) {
            if (!nodo->hijos.count(letra)) nodo->hijos[letra] = new Nodo;
            nodo = nodo->hijos[letra];
        }
        nodo->fin = true;
    }
    cout << cuenta(trie) << "\n";
}

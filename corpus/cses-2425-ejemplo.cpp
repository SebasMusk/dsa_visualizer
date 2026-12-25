/* ---
titulo: Qué pila pesa más, si solo se sabe el orden
problema: https://cses.fi/problemset/task/2425
original: Stack Weights
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 structs
entrada: |
  5
  3 1
  4 2
  5 1
  1 2
  2 2
salida: |
  >
  <
  >
  >
  ?
--- */
// Una pila pesa más seguro si a cada moneda de la otra se le puede poner enfrente una más pesada: contando desde la más pesada, nunca va por detrás. Con un 1 en las de la izquierda y un
// -1 en las de la derecha, un árbol de segmentos guarda lo más bajo y lo más alto que llegan las sumas desde el final.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int suma = 0, menor = 0, mayor = 0;         // de las sumas que empiezan en el final de su tramo
};

Nodo junta(Nodo a, Nodo b) {
    return {a.suma + b.suma, min(b.menor, b.suma + a.menor), max(b.mayor, b.suma + a.mayor)};
}

int main() {
    int n, tam = 1;
    cin >> n;
    while (tam < n) tam *= 2;
    vector<Nodo> t(2 * tam);
    for (int i = 0; i < n; i++) {
        int c, pila;
        cin >> c >> pila;
        int p = tam + c - 1, v = pila == 1 ? 1 : -1;
        t[p] = {v, min(v, 0), max(v, 0)};
        for (p /= 2; p; p /= 2) t[p] = junta(t[2 * p], t[2 * p + 1]);
        cout << (t[1].menor >= 0 ? ">" : t[1].mayor <= 0 ? "<" : "?") << "\n";
    }
}

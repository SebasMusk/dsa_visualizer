/* ---
titulo: Lista enlazada: mezclar dos ordenadas
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
entrada: |
  1 3 5 9
  2 3 6
salida: |
  1 2 3 3 5 6 9
--- */
// De las dos listas se coge siempre el menor de los primeros y se engancha al final. No se copia nada:
// solo se cambian los punteros. El nodo 0 del principio es para no tratar aparte al primero.
#include <bits/stdc++.h>
using namespace std;

struct Node {
    int val;
    Node* next;
};

Node* lista() {                             // una línea de números
    string linea;
    getline(cin, linea);
    istringstream numeros(linea);
    Node inicio{0, nullptr}, *fin = &inicio;
    int x;
    while (numeros >> x) fin = fin->next = new Node{x, nullptr};
    return inicio.next;
}

Node* mezcla(Node* a, Node* b) {
    Node inicio{0, nullptr}, *fin = &inicio;
    while (a && b) {
        if (a->val <= b->val) {
            fin->next = a;
            a = a->next;
        } else {
            fin->next = b;
            b = b->next;
        }
        fin = fin->next;
    }
    fin->next = a ? a : b;
    return inicio.next;
}

int main() {
    Node* p = lista();
    Node* q = lista();
    p = mezcla(p, q);
    for (Node* x = p; x; x = x->next) cout << x->val << " ";
    cout << "\n";
}

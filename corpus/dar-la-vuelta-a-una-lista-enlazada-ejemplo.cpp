/* ---
titulo: Dar la vuelta a una lista enlazada
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
entrada: |
  5
  3 1 4 1 5
salida: |
  5 1 4 1 3
--- */
// Se va nodo a nodo haciendo que cada uno apunte al de antes. Hay que apuntarse primero cuál era el siguiente (sig), porque al cambiar next se pierde.
#include <bits/stdc++.h>
using namespace std;

struct Node {
    int val;
    Node* next;
};

Node* reverse(Node* head) {
    Node* prev = nullptr;
    while (head) {
        Node* sig = head->next;
        head->next = prev;
        prev = head;
        head = sig;
    }
    return prev;
}

int main() {
    int n;
    cin >> n;
    Node *head = nullptr, *tail = nullptr;
    for (int i = 0; i < n; i++) {
        Node* nuevo = new Node;
        cin >> nuevo->val;
        nuevo->next = nullptr;
        if (!head) head = tail = nuevo;
        else tail = tail->next = nuevo;
    }
    head = reverse(head);
    for (Node* p = head; p; p = p->next) cout << p->val << " ";
    cout << "\n";
    while (head) {
        Node* p = head;
        head = head->next;
        delete p;
    }
}

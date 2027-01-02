/* ---
titulo: Buscar en un árbol de búsqueda
tema: arboles
nivel: 1
autor: ejemplo
vistas:
entrada: |
  50 30 70 20 40 60 80
  60
salida: |
  esta en 2 pasos
--- */
// A la izquierda de cada nodo van los menores y a la derecha, los mayores. Para buscar uno se compara y se
// elige lado: en cada paso se descarta una rama entera.
#include <bits/stdc++.h>
using namespace std;

struct Node {
    int key;
    Node *left = nullptr, *right = nullptr;
};

Node* insert(Node* root, int key) {
    if (!root) return new Node{key};
    if (key < root->key) root->left = insert(root->left, key);
    else root->right = insert(root->right, key);
    return root;
}

int main() {
    string linea;
    getline(cin, linea);
    istringstream numeros(linea);
    Node* root = nullptr;
    int x, busco;
    while (numeros >> x) root = insert(root, x);
    cin >> busco;
    Node* cur = root;
    int pasos = 0;
    while (cur && cur->key != busco) {
        cur = busco < cur->key ? cur->left : cur->right;
        pasos++;
    }
    cout << (cur ? "esta" : "no esta") << " en " << pasos << " pasos\n";
}

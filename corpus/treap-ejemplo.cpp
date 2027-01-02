/* ---
titulo: Treap
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  6
  5 40
  2 70
  8 90
  1 20
  6 30
  9 10
salida: |
  6 8
--- */
// Un árbol de búsqueda que se mantiene bajo gracias al azar: por val es de búsqueda, y por pri, un montículo. Con dos operaciones se hace todo: split parte el árbol en los
// menores que k y los demás, y merge los vuelve a pegar.
#include <bits/stdc++.h>
using namespace std;

struct Node {
    int val, pri, cnt = 1;
    Node *l = nullptr, *r = nullptr;
    Node(int v, int p) : val(v), pri(p) {}
};

int cnt(Node* t) { return t ? t->cnt : 0; }
void pull(Node* t) { t->cnt = cnt(t->l) + cnt(t->r) + 1; }

pair<Node*, Node*> split(Node* t, int k) {
    if (!t) return {nullptr, nullptr};
    if (t->val < k) {
        auto p = split(t->r, k);
        t->r = p.first;
        pull(t);
        return {t, p.second};
    }
    auto p = split(t->l, k);
    t->l = p.second;
    pull(t);
    return {p.first, t};
}

Node* merge(Node* a, Node* b) {
    if (!a || !b) return a ? a : b;
    if (a->pri > b->pri) {
        a->r = merge(a->r, b);
        pull(a);
        return a;
    }
    b->l = merge(a, b->l);
    pull(b);
    return b;
}

int main() {
    int n;
    cin >> n;
    Node* root = nullptr;
    for (int i = 0; i < n; i++) {
        int x, p;
        cin >> x >> p;
        auto [a, b] = split(root, x);
        root = merge(merge(a, new Node(x, p)), b);
    }
    cout << cnt(root) << " " << root->val << "\n";
}

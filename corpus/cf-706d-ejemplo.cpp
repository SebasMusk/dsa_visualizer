/* ---
titulo: El XOR más grande de un grupo que cambia: trie de bits
problema: https://codeforces.com/problemset/problem/706/D
original: Vasiliy's Multiset
tema: bits
nivel: 3
autor: ejemplo
vistas:
  trie: trie  # crea_nodo crece salta2 structs
  pide: lista  # 2d tuple_list
entrada: |
  6
  + 9
  + 6
  ? 3
  - 9
  ? 3
  ? 12
salida: |
  10
  5
  12
--- */
// Cada número baja por el trie según sus bits, y cada nodo cuenta cuántos números pasan por él.
// Para que el XOR salga grande se va, siempre que quede alguien, por el bit contrario.
#include <bits/stdc++.h>
using namespace std;

int bits = 1;                                   // los del número más grande

struct Nodo {
    int hijo[2] = {0, 0}, cuantos = 0;
};
vector<Nodo> trie(1);

void cambia(int x, int suma) {
    int u = 0;
    for (int b = bits - 1; b >= 0; b--) {
        int i = x >> b & 1;
        if (!trie[u].hijo[i]) {
            trie[u].hijo[i] = trie.size();
            trie.emplace_back();
        }
        u = trie[u].hijo[i];
        trie[u].cuantos += suma;
    }
}

int mayor(int x) {
    int u = 0, res = 0;
    for (int b = bits - 1; b >= 0; b--) {
        int i = x >> b & 1, otro = trie[u].hijo[!i];
        if (otro && trie[otro].cuantos > 0) {
            res += 1 << b;
            u = otro;
        } else {
            u = trie[u].hijo[i];
        }
    }
    return res;
}

int main() {
    int q;
    cin >> q;
    vector<pair<char, int>> pide(q);
    for (auto& [que, x] : pide) {
        cin >> que >> x;
        while (x >> bits) bits++;
    }
    cambia(0, 1);                               // el 0 está siempre
    for (auto [que, x] : pide) {
        if (que == '+') cambia(x, 1);
        if (que == '-') cambia(x, -1);
        if (que == '?') cout << mayor(x) << "\n";
    }
}

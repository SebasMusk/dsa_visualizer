/* ---
titulo: Dónde aparece cada palabra por primera vez
problema: https://cses.fi/problemset/task/2104
original: Pattern Positions
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  st: trie  # crea_nodo crece salta2 structs
  x: texto  # str texto
entrada: |
  abaab
  3
  aab
  b
  bb
salida: |
  3
  2
  -1
--- */
// En el autómata de sufijos del texto, cada trozo lleva a un estado. Todos los de un estado acaban en los mismos sitios, así que basta
// guardar el primero; la copia de un estado hereda el del original.
#include <bits/stdc++.h>
using namespace std;

struct Estado {
    int largo, enlace, primero;                 // primero: dónde acaba la primera vez
    map<char, int> sig;
};

int main() {
    string s;
    int k;
    cin >> s >> k;
    vector<Estado> st = {{0, -1, -1, {}}};
    int ultimo = 0;
    for (int i = 0; i < (int)s.size(); i++) {
        int nuevo = st.size(), p = ultimo;
        st.push_back({i + 1, 0, i, {}});
        while (p != -1 && !st[p].sig.count(s[i])) {
            st[p].sig[s[i]] = nuevo;
            p = st[p].enlace;
        }
        if (p != -1) {
            int q = st[p].sig[s[i]];
            if (st[q].largo == st[p].largo + 1) st[nuevo].enlace = q;
            else {
                int copia = st.size();
                st.push_back({st[p].largo + 1, st[q].enlace, st[q].primero, st[q].sig});
                while (p != -1 && st[p].sig[s[i]] == q) {
                    st[p].sig[s[i]] = copia;
                    p = st[p].enlace;
                }
                st[q].enlace = st[nuevo].enlace = copia;
            }
        }
        ultimo = nuevo;
    }
    while (k--) {
        string x;
        cin >> x;
        int u = 0;
        for (char c : x) {
            auto it = st[u].sig.find(c);
            if (it == st[u].sig.end()) {
                u = -1;
                break;
            }
            u = it->second;
        }
        if (u == -1) cout << -1 << "\n";
        else cout << st[u].primero - (int)x.size() + 2 << "\n";
    }
}

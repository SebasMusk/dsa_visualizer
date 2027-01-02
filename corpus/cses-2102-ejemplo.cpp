/* ---
titulo: Qué palabras aparecen en el texto
problema: https://cses.fi/problemset/task/2102
original: Finding Patterns
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  texto: texto  # str texto
  t: trie  # crea_nodo crece salta2 structs
  acaba: lista  # 1d list
  p: texto  # str texto
  orden: lista  # 1d cola_a_mano crece list
entrada: |
  abaca
  3
  ac
  bac
  ca
salida: |
  YES
  YES
  YES
--- */
// Aho-Corasick: un trie con las palabras y, en cada nodo, un enlace al final más largo que también está en el trie. Se lee el texto
// una vez, y lo que se marca al pasar se marca también en su enlace.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    int hijo[26] = {}, enlace = 0;
    bool visto = false;
};

int main() {
    string texto;
    int k;
    cin >> texto >> k;
    vector<Nodo> t(1);
    vector<int> acaba(k);
    for (int i = 0; i < k; i++) {
        string p;
        cin >> p;
        int u = 0;
        for (char c : p) {
            if (!t[u].hijo[c - 'a']) {
                t[u].hijo[c - 'a'] = t.size();
                t.emplace_back();
            }
            u = t[u].hijo[c - 'a'];
        }
        acaba[i] = u;
    }
    vector<int> orden = {0};
    for (int i = 0; i < (int)orden.size(); i++) {
        int u = orden[i];
        for (int c = 0; c < 26; c++) {
            int v = t[u].hijo[c], e = u ? t[t[u].enlace].hijo[c] : 0;
            if (v) {
                t[v].enlace = e;
                orden.push_back(v);
            } else t[u].hijo[c] = e;            // si no hay hijo, se sigue por donde seguiría su enlace
        }
    }
    int u = 0;
    for (char c : texto) {
        u = t[u].hijo[c - 'a'];
        t[u].visto = true;
    }
    for (int i = orden.size() - 1; i > 0; i--)
        if (t[orden[i]].visto) t[t[orden[i]].enlace].visto = true;
    for (int v : acaba) cout << (t[v].visto ? "YES" : "NO") << "\n";
}

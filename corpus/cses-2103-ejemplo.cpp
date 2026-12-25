/* ---
titulo: Muchos patrones a la vez: Aho-Corasick
problema: https://cses.fi/problemset/task/2103
original: Counting Patterns
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  texto: texto  # str texto
  hijo: trie  # crea_nodo crece dos_indices filas_ajenas recorre_fila salta2 structs weighted_adj
  acaba: lista  # 1d list
  p: texto  # str texto
  enlace: lista  # 1d list salta
  orden: lista  # 1d crece list
  pasa: lista  # 1d cuenta list
  q: cola  # 1d deque mengua
entrada: |
  aybabtu
  3
  bab
  abc
  a
salida: |
  1
  0
  2
--- */
// Un trie con los patrones y, en cada nodo, un enlace al final más largo que también es principio de otro patrón.
// Al leer el texto solo se cuenta por dónde se pasa; luego cada nodo le pasa su cuenta a su enlace.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string texto;
    int k;
    cin >> texto >> k;
    vector<map<char, int>> hijo(1);
    vector<int> acaba(k);
    for (int i = 0; i < k; i++) {
        string p;
        cin >> p;
        int u = 0;
        for (char c : p) {
            if (!hijo[u].count(c)) {
                hijo[u][c] = hijo.size();
                hijo.push_back({});
            }
            u = hijo[u][c];
        }
        acaba[i] = u;
    }
    int n = hijo.size();
    vector<int> enlace(n), orden, pasa(n);
    auto avanza = [&](int u, char c) {
        while (u && !hijo[u].count(c)) u = enlace[u];
        return hijo[u].count(c) ? hijo[u][c] : 0;
    };
    queue<int> q;
    q.push(0);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        orden.push_back(u);
        for (auto [c, v] : hijo[u]) {
            enlace[v] = u ? avanza(enlace[u], c) : 0;
            q.push(v);
        }
    }
    int u = 0;
    for (char c : texto) {
        u = avanza(u, c);
        pasa[u]++;
    }
    for (int i = n - 1; i > 0; i--) pasa[enlace[orden[i]]] += pasa[orden[i]];
    for (int i = 0; i < k; i++) cout << pasa[acaba[i]] << "\n";
}

/* ---
titulo: El trozo número k, contando los repetidos
problema: https://cses.fi/problemset/task/2109
original: Substring Order II
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  st: trie  # crea_nodo crece de_un_grafo salta2 structs
  orden: lista  # 1d identidad list ordena
  hay: lista  # 1d cuenta list
entrada: |
  abaa
  6
salida: |
  aba
--- */
// En el autómata de sufijos, cada estado sabe cuántas veces sale su trozo, y cuántos hay siguiendo por él. Se baja letra a letra: si k no
// cabe en una rama, se resta lo que tiene y se prueba la siguiente.
#include <bits/stdc++.h>
using namespace std;

struct Estado {
    int largo, enlace;
    long long veces;
    map<char, int> sig;
};

int main() {
    string s;
    long long k;
    cin >> s >> k;
    vector<Estado> st = {{0, -1, 0, {}}};
    int ultimo = 0;
    for (char c : s) {
        int nuevo = st.size(), p = ultimo;
        st.push_back({st[ultimo].largo + 1, 0, 1, {}});
        while (p != -1 && !st[p].sig.count(c)) {
            st[p].sig[c] = nuevo;
            p = st[p].enlace;
        }
        if (p != -1) {
            int q = st[p].sig[c];
            if (st[q].largo == st[p].largo + 1) st[nuevo].enlace = q;
            else {
                int copia = st.size();
                st.push_back({st[p].largo + 1, st[q].enlace, 0, st[q].sig});
                while (p != -1 && st[p].sig[c] == q) {
                    st[p].sig[c] = copia;
                    p = st[p].enlace;
                }
                st[q].enlace = st[nuevo].enlace = copia;
            }
        }
        ultimo = nuevo;
    }
    int n = st.size();
    vector<int> orden(n);
    iota(orden.begin(), orden.end(), 0);
    sort(orden.begin(), orden.end(), [&](int a, int b) { return st[a].largo > st[b].largo; });
    vector<long long> hay(n);                   // trozos que se leen pasando por aquí
    for (int u : orden) {
        if (u) st[st[u].enlace].veces += st[u].veces;
        hay[u] = st[u].veces;
    }
    st[0].veces = hay[0] = 0;
    for (int u : orden) for (auto [c, v] : st[u].sig) hay[u] += hay[v];
    string res;
    int u = 0;
    while (k > 0) {
        for (auto [c, v] : st[u].sig) {
            if (k > hay[v]) k -= hay[v];
            else {
                res += c;
                u = v;
                k -= st[v].veces;               // el trozo que acaba justo aquí
                break;
            }
        }
    }
    cout << res << "\n";
}

/* ---
titulo: Cuántos trozos distintos tiene: autómata de sufijos
problema: https://cses.fi/problemset/task/2105
original: Distinct Substrings
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  st: trie  # crea_nodo crece salta2 structs
entrada: |
  abaa
salida: |
  8
--- */
// Cada estado agrupa los trozos que acaban en los mismos sitios. Uno nuevo aporta los que no caben en su enlace:
// largo - largo[enlace]. Sumándolos salen todos los trozos distintos.
#include <bits/stdc++.h>
using namespace std;

struct Estado {
    int largo, enlace;
    map<char, int> sig;
};

int main() {
    string s;
    cin >> s;
    vector<Estado> st = {{0, -1, {}}};
    int ultimo = 0;
    for (char c : s) {
        int nuevo = st.size();
        st.push_back({st[ultimo].largo + 1, 0, {}});
        int p = ultimo;
        while (p != -1 && !st[p].sig.count(c)) {
            st[p].sig[c] = nuevo;
            p = st[p].enlace;
        }
        if (p != -1) {
            int q = st[p].sig[c];
            if (st[q].largo == st[p].largo + 1) st[nuevo].enlace = q;
            else {                          // q mezcla trozos de dos clases: se separan
                int copia = st.size();
                st.push_back(st[q]);
                st[copia].largo = st[p].largo + 1;
                while (p != -1 && st[p].sig[c] == q) {
                    st[p].sig[c] = copia;
                    p = st[p].enlace;
                }
                st[q].enlace = st[nuevo].enlace = copia;
            }
        }
        ultimo = nuevo;
    }
    long long total = 0;
    for (int v = 1; v < (int)st.size(); v++) total += st[v].largo - st[st[v].enlace].largo;
    cout << total << "\n";
}

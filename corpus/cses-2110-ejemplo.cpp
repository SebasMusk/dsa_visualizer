/* ---
titulo: Cuántos trozos distintos hay de cada largo
problema: https://cses.fi/problemset/task/2110
original: Substring Distribution
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  st: trie  # crea_nodo crece salta2 structs
  dif: lista  # 1d cuenta list
entrada: |
  abaab
salida: |
  2 3 3 2 1
--- */
// Un estado del autómata de sufijos tiene un trozo de cada largo, desde uno más que su enlace hasta el suyo. Es sumar 1 en un tramo: se
// apunta dónde empieza y dónde acaba, y al final se acumula.
#include <bits/stdc++.h>
using namespace std;

struct Estado {
    int largo, enlace, copia;
    map<char, int> sig;
};

int main() {
    string s;
    cin >> s;
    vector<Estado> st = {{0, -1, 0, {}}};
    int ultimo = 0;
    for (char c : s) {
        int nuevo = st.size(), p = ultimo;
        st.push_back({st[ultimo].largo + 1, 0, 0, {}});
        while (p != -1 && !st[p].sig.count(c)) {
            st[p].sig[c] = nuevo;
            p = st[p].enlace;
        }
        if (p != -1) {
            int q = st[p].sig[c];
            if (st[q].largo == st[p].largo + 1) st[nuevo].enlace = q;
            else {
                int copia = st.size();
                st.push_back({st[p].largo + 1, st[q].enlace, 1, st[q].sig});
                while (p != -1 && st[p].sig[c] == q) {
                    st[p].sig[c] = copia;
                    p = st[p].enlace;
                }
                st[q].enlace = st[nuevo].enlace = copia;
            }
        }
        ultimo = nuevo;
    }
    int n = s.size();
    vector<int> dif(n + 2);
    for (int u = 1; u < (int)st.size(); u++) {
        dif[st[st[u].enlace].largo + 1]++;
        dif[st[u].largo + 1]--;
    }
    int hay = 0;
    for (int k = 1; k <= n; k++) {
        hay += dif[k];
        cout << hay << " ";
    }
    cout << "\n";
}

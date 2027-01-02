/* ---
titulo: ¿Son todos distintos? Con cambios
problema: https://cses.fi/problemset/task/3356
original: Distinct Values Queries II
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  st: segmentos  # 1d hijos1 list
  x: lista  # 1d list
  donde: mapa  # grupos map mapa_listas
  s: lista  # 1d crece set
entrada: |
  5 4
  3 2 7 2 8
  2 1 4
  1 2 3
  2 2 5
  2 1 3
salida: |
  NO
  YES
  NO
--- */
// Para cada posición, dónde sale otra vez su valor. En [a, b] no se repite nada si la próxima vez más cercana de todas las
// del tramo cae detrás de b: es un mínimo. Un cambio solo toca a la posición y a la anterior de cada valor.
#include <bits/stdc++.h>
using namespace std;

int n, q, N = 1;
vector<int> st, x;
map<int, set<int>> donde;                       // en qué posiciones está cada valor

void pon(int i, int prox) {
    st[i + N] = prox;
    for (int p = (i + N) / 2; p >= 1; p /= 2) st[p] = min(st[2 * p], st[2 * p + 1]);
}

void quita(int i) {
    set<int>& s = donde[x[i]];
    auto it = s.erase(s.find(i));
    if (it != s.begin()) pon(*prev(it), it == s.end() ? n + 1 : *it);
}

void mete(int i, int v) {
    x[i] = v;
    set<int>& s = donde[v];
    auto it = s.insert(i).first;
    pon(i, next(it) == s.end() ? n + 1 : *next(it));
    if (it != s.begin()) pon(*prev(it), i);
}

int main() {
    cin >> n >> q;
    while (N < n + 1) N *= 2;
    st.assign(2 * N, n + 1);
    x.resize(n + 1);
    for (int i = 1; i <= n; i++) {
        int v;
        cin >> v;
        mete(i, v);
    }
    while (q--) {
        int que, a, b;
        cin >> que >> a >> b;
        if (que == 1) {
            quita(a);
            mete(a, b);
        } else {
            int cerca = n + 1;
            for (int l = a + N, r = b + N + 1; l < r; l /= 2, r /= 2) {
                if (l % 2) cerca = min(cerca, st[l++]);
                if (r % 2) cerca = min(cerca, st[--r]);
            }
            cout << (cerca > b ? "YES" : "NO") << "\n";
        }
    }
}

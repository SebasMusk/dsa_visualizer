/* ---
titulo: Intervalos dentro de otros
problema: https://cses.fi/problemset/task/2168
original: Nested Ranges Check
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  v: tabla  # ordena structs
  contiene: lista  # 1d list
  dentro: lista  # 1d list
entrada: |
  5
  1 6
  2 4
  4 8
  3 6
  7 9
salida: |
  1 0 0 0 0
  0 1 0 1 0
--- */
// Ordenados por dónde empiezan (y si empatan, primero el largo), los que pueden contener a uno van antes: basta con mirar
// lo más lejos que ha llegado alguno. Para saber quién contiene a alguien, lo mismo desde el final.
#include <bits/stdc++.h>
using namespace std;

struct Intervalo {
    int l, r, i;
};

int main() {
    int n;
    cin >> n;
    vector<Intervalo> v(n);
    for (int i = 0; i < n; i++) {
        cin >> v[i].l >> v[i].r;
        v[i].i = i;
    }
    sort(v.begin(), v.end(), [](const Intervalo& a, const Intervalo& b) { return a.l != b.l ? a.l < b.l : a.r > b.r; });
    vector<int> contiene(n), dentro(n);
    int lejos = 0, cerca = INT_MAX;
    for (int k = 0; k < n; k++) {
        if (v[k].r <= lejos) dentro[v[k].i] = 1;
        lejos = max(lejos, v[k].r);
    }
    for (int k = n - 1; k >= 0; k--) {
        if (v[k].r >= cerca) contiene[v[k].i] = 1;
        cerca = min(cerca, v[k].r);
    }
    for (int x : contiene) cout << x << " ";
    cout << "\n";
    for (int x : dentro) cout << x << " ";
    cout << "\n";
}

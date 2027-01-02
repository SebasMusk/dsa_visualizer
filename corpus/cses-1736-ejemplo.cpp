/* ---
titulo: Sumar 1, 2, 3… a un tramo
problema: https://cses.fi/problemset/task/1736
original: Polynomial Queries
tema: rangos
nivel: 3
autor: ejemplo
vistas:
  st: segmentos  # hijos1 por_niveles structs
  x: lista  # 1d list
entrada: |
  5 3
  4 2 3 1 7
  1 2 5
  1 1 3
  2 2 4
salida: |
  17
--- */
// Lo pendiente de un nodo es una escalera: su primer escalón y cuánto sube cada vez. Dos escaleras se suman escalón a
// escalón, así que basta con esos dos números. Al bajar, la mitad derecha empieza unos escalones más arriba.
#include <bits/stdc++.h>
using namespace std;

struct Nodo {
    long long suma = 0, primero = 0, sube = 0;
};

vector<Nodo> st;
vector<long long> x;

void apunta(int p, int l, int r, long long primero, long long sube) {
    long long k = r - l + 1;
    st[p].suma += k * primero + sube * k * (k - 1) / 2;
    st[p].primero += primero;
    st[p].sube += sube;
}

void baja(int p, int l, int r) {
    int m = (l + r) / 2;
    apunta(2 * p, l, m, st[p].primero, st[p].sube);
    apunta(2 * p + 1, m + 1, r, st[p].primero + st[p].sube * (m + 1 - l), st[p].sube);
    st[p].primero = st[p].sube = 0;
}

void construye(int p, int l, int r) {
    if (l == r) {
        st[p].suma = x[l];
        return;
    }
    int m = (l + r) / 2;
    construye(2 * p, l, m);
    construye(2 * p + 1, m + 1, r);
    st[p].suma = st[2 * p].suma + st[2 * p + 1].suma;
}

void escalera(int p, int l, int r, int a, int b) {      // a la posición i, i - a + 1
    if (b < l || r < a) return;
    if (a <= l && r <= b) return apunta(p, l, r, l - a + 1, 1);
    baja(p, l, r);
    int m = (l + r) / 2;
    escalera(2 * p, l, m, a, b);
    escalera(2 * p + 1, m + 1, r, a, b);
    st[p].suma = st[2 * p].suma + st[2 * p + 1].suma;
}

long long pide(int p, int l, int r, int a, int b) {
    if (b < l || r < a) return 0;
    if (a <= l && r <= b) return st[p].suma;
    baja(p, l, r);
    int m = (l + r) / 2;
    return pide(2 * p, l, m, a, b) + pide(2 * p + 1, m + 1, r, a, b);
}

int main() {
    int n, q;
    cin >> n >> q;
    x.resize(n + 1);
    st.resize(4 * n);
    for (int i = 1; i <= n; i++) cin >> x[i];
    construye(1, 1, n);
    while (q--) {
        int que, a, b;
        cin >> que >> a >> b;
        if (que == 1) escalera(1, 1, n, a, b);
        else cout << pide(1, 1, n, a, b) << "\n";
    }
}

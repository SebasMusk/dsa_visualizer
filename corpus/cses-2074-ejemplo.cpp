/* ---
titulo: Dar la vuelta y sumar: un splay
problema: https://cses.fi/problemset/task/2074
original: Reversals and Sums
tema: arboles
nivel: 3
autor: ejemplo
vistas:
entrada: |
  5 4
  2 1 7 4 3
  2 2 4
  1 2 5
  2 2 3
  2 1 5
salida: |
  12
  7
  17
--- */
// Cada vez que se busca una posición, su nodo sube a la raíz a base de rotaciones, y así lo que se usa queda cerca.
// Con el nodo l-1 en la raíz y el r+1 debajo, todo el trozo [l, r] cuelga de un solo hijo: ahí se apunta el giro y se lee la suma.
#include <bits/stdc++.h>
using namespace std;

const int N = 200005;
int hijo[N][2], padre[N], tam[N];
long long valor[N], suma[N];
bool girar[N];
int raiz;

void junta(int t) {
    tam[t] = tam[hijo[t][0]] + 1 + tam[hijo[t][1]];
    suma[t] = suma[hijo[t][0]] + valor[t] + suma[hijo[t][1]];
}

void baja(int t) {
    if (!girar[t]) return;
    swap(hijo[t][0], hijo[t][1]);
    girar[hijo[t][0]] ^= true;
    girar[hijo[t][1]] ^= true;
    girar[t] = false;
}

void rota(int x) {                              // x sube un piso, y su padre baja
    int y = padre[x], z = padre[y];
    int lado = hijo[y][1] == x;
    if (z) hijo[z][hijo[z][1] == y] = x;
    padre[x] = z;
    hijo[y][lado] = hijo[x][lado ^ 1];
    padre[hijo[x][lado ^ 1]] = y;
    hijo[x][lado ^ 1] = y;
    padre[y] = x;
    junta(y);
    junta(x);
}

void sube(int x, int hasta) {                   // hasta que cuelgue de `hasta`; 0, hasta la raíz
    while (padre[x] != hasta) {
        int y = padre[x], z = padre[y];
        if (z != hasta) rota((hijo[y][1] == x) == (hijo[z][1] == y) ? y : x);
        rota(x);
    }
    if (!hasta) raiz = x;
}

int busca(int k) {                              // el nodo que está en la posición k, desde 1
    int t = raiz;
    while (true) {
        baja(t);
        int antes = tam[hijo[t][0]];
        if (k == antes + 1) return t;
        if (k <= antes) t = hijo[t][0];
        else k -= antes + 1, t = hijo[t][1];
    }
}

int main() {
    int n, m;
    cin >> n >> m;
    for (int i = 1; i <= n + 2; i++) {          // con uno de más a cada lado, siempre hay l-1 y r+1
        if (1 < i && i <= n + 1) cin >> valor[i];
        padre[i] = i < n + 2 ? i + 1 : 0;
        hijo[i][0] = i - 1;
        junta(i);
    }
    raiz = n + 2;
    while (m--) {
        int que, l, r;
        cin >> que >> l >> r;
        int a = busca(l), b = busca(r + 2);
        sube(a, 0);
        sube(b, a);
        int trozo = hijo[b][0];
        if (que == 1) girar[trozo] ^= true;
        else cout << suma[trozo] << "\n";
        junta(b);
        junta(a);
    }
}

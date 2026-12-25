/* ---
titulo: Quitar todas las monedas con pocas filas y columnas
problema: https://cses.fi/problemset/task/1709
original: Coin Grid
tema: flujos
nivel: 3
autor: ejemplo
vistas:
  g: bipartito  # 2d_desigual bipartito fila_crece list recorre_fila
  pareja: lista  # 1d list
  vistaF: lista  # 1d list no_enteros
  vistaC: lista  # 1d list no_enteros
  s: texto  # str texto
  tiene: lista  # 1d list no_enteros
entrada: |
  4
  .o.o
  .o..
  o.oo
  .o..
salida: |
  3
  1 1
  2 2
  1 3
--- */
// Cada moneda une su fila con su columna. Las filas y columnas que hacen falta son tantas como parejas se puedan formar (teorema de König). Para saber cuáles, se busca otra vez
// desde las filas sin pareja: sirven las filas a las que no se llega y las columnas a las que sí.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<vector<int>> g;
vector<int> pareja;                                     // pareja[c]: la fila que se ha quedado la columna c
vector<bool> vistaF, vistaC;

bool busca(int f) {
    vistaF[f] = true;
    for (int c : g[f]) {
        if (vistaC[c]) continue;
        vistaC[c] = true;
        if (!pareja[c] || busca(pareja[c])) {
            pareja[c] = f;
            return true;
        }
    }
    return false;
}

int main() {
    cin >> n;
    g.resize(n + 1);
    pareja.resize(n + 1);
    for (int f = 1; f <= n; f++) {
        string s;
        cin >> s;
        for (int c = 1; c <= n; c++)
            if (s[c - 1] == 'o') g[f].push_back(c);
    }
    vector<bool> tiene(n + 1);
    int k = 0;
    for (int f = 1; f <= n; f++) {
        vistaF.assign(n + 1, false);
        vistaC.assign(n + 1, false);
        tiene[f] = busca(f);
        k += tiene[f];
    }
    vistaF.assign(n + 1, false);
    vistaC.assign(n + 1, false);
    for (int f = 1; f <= n; f++)
        if (!tiene[f]) busca(f);
    cout << k << "\n";
    for (int i = 1; i <= n; i++) {
        if (!vistaF[i]) cout << "1 " << i << "\n";
        if (vistaC[i]) cout << "2 " << i << "\n";
    }
}

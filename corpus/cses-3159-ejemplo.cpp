/* ---
titulo: Restar de dos en dos hasta quedarse con un cero
problema: https://cses.fi/problemset/task/3159
original: Replace with Difference
tema: dp
nivel: 3
autor: ejemplo
vistas:
  x: lista  # 1d list
  ultimo: lista  # 1d list
  llega: lista  # 1d list no_enteros
  nuevas: lista  # 1d list no_enteros
  grupo: cubetas  # 2d_desigual fila_crece fila_mengua list no_nodos recorre_fila
  uno: lista  # 1d list no_enteros
entrada: |
  5
  4 7 2 3 6
salida: |
  7 6
  1 3
  4 2
  2 2
--- */
// Acaba en 0 si los números se pueden repartir en dos grupos que sumen lo mismo: entonces se resta siempre uno de cada grupo, y las dos sumas bajan a la vez. El reparto es una mochila: para
// cada suma se apunta con qué número se llegó la primera vez, y se deshace el camino.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> x(n);
    for (int& v : x) cin >> v;
    int total = accumulate(x.begin(), x.end(), 0), meta = total / 2;
    vector<int> ultimo(meta + 1, -1);           // qué número se puso el último para llegar a esa suma
    bitset<500001> llega;
    llega[0] = 1;
    for (int i = 0; i < n; i++) {
        bitset<500001> nuevas = (llega << x[i]) & ~llega;
        for (int s = nuevas._Find_first(); s <= meta; s = nuevas._Find_next(s)) ultimo[s] = i;
        llega |= nuevas;
    }
    if (total % 2 || !llega[meta]) {
        cout << "-1\n";
        return 0;
    }
    vector<int> grupo[2];
    vector<bool> uno(n);
    for (int s = meta; s; s -= x[ultimo[s]]) uno[ultimo[s]] = true;
    for (int i = 0; i < n; i++) grupo[uno[i]].push_back(x[i]);
    for (int k = 1; k < n; k++) {
        int g = grupo[1].empty() ? 0 : 1, h = grupo[0].empty() ? 1 : 0;         // si uno se acaba, en el otro solo hay ceros
        int a = grupo[g].back();
        grupo[g].pop_back();
        int b = grupo[h].back();
        grupo[h].pop_back();
        cout << a << " " << b << "\n";
        grupo[a >= b ? g : h].push_back(abs(a - b));
    }
}

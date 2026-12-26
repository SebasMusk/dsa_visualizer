/* ---
titulo: Árbol binario por niveles
tema: arboles
nivel: 1
autor: ejemplo
vistas:
  valores: monticulo  # 1d hijos0 list no_enteros por_niveles
  niveles: cubetas  # 2d_desigual crece fila_crece filas_enteras list no_nodos
  q: cola  # 2d deque mengua parejas
entrada: |
  7
  3 9 20 - 4 15 7
salida: |
  3
  9 20
  4 15 7
--- */
// El árbol viene en una lista: los hijos de i están en 2i + 1 y 2i + 2, y un - es que no hay nadie. Para
// recorrerlo por niveles, una cola: se saca un nodo y se meten sus hijos detrás de los que ya esperaban.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<string> valores(n);
    for (string& x : valores) cin >> x;
    vector<vector<string>> niveles;
    queue<pair<int, int>> q;                // (posición en la lista, nivel)
    q.push({0, 0});
    while (!q.empty()) {
        auto [i, d] = q.front();
        q.pop();
        if (d == (int)niveles.size()) niveles.push_back({});
        niveles[d].push_back(valores[i]);
        for (int j : {2 * i + 1, 2 * i + 2})
            if (j < n && valores[j] != "-") q.push({j, d + 1});
    }
    for (auto& fila : niveles) {
        for (string& x : fila) cout << x << " ";
        cout << "\n";
    }
}

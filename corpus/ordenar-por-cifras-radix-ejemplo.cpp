/* ---
titulo: Ordenar por cifras: radix
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d crece list
  cubos: cubetas  # 2d_desigual cubetas fila_crece filas_enteras list no_nodos
entrada: |
  8
  170 45 75 90 802 24 2 66
salida: |
  2 24 45 66 75 90 170 802
--- */
// Se reparten en diez cubos según la última cifra y se recogen en orden; luego, según la penúltima, y así.
// Recoger respeta el orden de la vuelta anterior, y por eso al final salen ordenados. No se compara nada.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int mayor = *max_element(a.begin(), a.end());
    for (long long p = 1; p <= mayor; p *= 10) {
        vector<vector<int>> cubos(10);
        for (int x : a) cubos[x / p % 10].push_back(x);
        a.clear();
        for (auto& cubo : cubos)
            for (int x : cubo) a.push_back(x);
    }
    for (int x : a) cout << x << " ";
}

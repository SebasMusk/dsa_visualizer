/* ---
titulo: Contar palabras con un map
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  veces: mapa  # cuenta map mapa
entrada: |
  7
  sol mar sol luna mar sol rio
salida: |
  sol 3
--- */
// Un map guarda, para cada palabra, cuántas veces ha salido. Está siempre en orden alfabético: en caso de empate, gana la primera que se encuentra.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    map<string, int> veces;
    for (int i = 0; i < n; i++) {
        string s;
        cin >> s;
        veces[s]++;
    }
    string mejor;
    for (auto& [s, c] : veces)
        if (mejor.empty() || c > veces[mejor]) mejor = s;
    cout << mejor << " " << veces[mejor] << "\n";
}

/* ---
titulo: Tramos con todas las letras las mismas veces
problema: https://cses.fi/problemset/task/2186
original: Special Substrings
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  veces: lista  # 1d cuenta list
  vistas: mapa  # cuenta map mapa
entrada: |
  abbacab
salida: |
  2
--- */
// Se cuenta cuántas veces ha salido cada letra, y cada vez que han salido todas se quita una de cada. Si en dos sitios las cuentas son iguales, entre ellos todas han salido las
// mismas veces.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, letras;
    cin >> s;
    for (char c : s)
        if (letras.find(c) == string::npos) letras += c;
    vector<int> veces(letras.size());
    int faltan = letras.size();                 // cuántas están a cero
    map<vector<int>, long long> vistas;         // cada cuenta, en cuántos sitios
    vistas[veces] = 1;
    long long total = 0;
    for (char c : s) {
        int i = letras.find(c);
        if (veces[i] == 0) faltan--;
        veces[i]++;
        if (faltan == 0)
            for (int& v : veces) {
                v--;
                if (v == 0) faltan++;
            }
        total += vistas[veces];
        vistas[veces]++;
    }
    cout << total << "\n";
}

/* ---
titulo: La cadena más larga de reenvíos
problema: https://codeforces.com/problemset/problem/522/A
original: Reposts
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  pasos: mapa  # map mapa
  s: texto  # str texto
entrada: |
  5
  ana reposted Polycarp
  Luis reposted ANA
  mar reposted Polycarp
  Eva reposted luis
  Pau reposted Mar
salida: |
  4
--- */
// Quien reenvía queda un paso más lejos que aquel de quien lo recibe. Un map guarda lo lejos que está cada uno.
#include <bits/stdc++.h>
using namespace std;

string minusculas(string s) {
    for (char& c : s) c = tolower(c);
    return s;
}

int main() {
    int n;
    cin >> n;
    map<string, int> pasos = {{"polycarp", 1}};
    int mejor = 1;
    while (n--) {
        string quien, nada, de;
        cin >> quien >> nada >> de;
        quien = minusculas(quien);              // da igual cómo se escriban las mayúsculas
        de = minusculas(de);
        pasos[quien] = pasos[de] + 1;
        mejor = max(mejor, pasos[quien]);
    }
    cout << mejor << "\n";
}

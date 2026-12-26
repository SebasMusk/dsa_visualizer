/* ---
titulo: Abreviar palabras largas
problema: https://codeforces.com/problemset/problem/71/A
original: Way Too Long Words
tema: cadenas
nivel: 1
autor: ejemplo
vistas:
entrada: |
  4
  grafo
  conectividad
  arbol
  programacion
salida: |
  grafo
  c10d
  arbol
  p10n
--- */
// De una palabra larga quedan la primera letra, cuántas se quitan y la última: internacionalización se
// escribe i18n.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    while (n--) {
        string palabra;
        cin >> palabra;
        int largo = palabra.size();
        if (largo > 10) palabra = palabra.front() + to_string(largo - 2) + palabra.back();
        cout << palabra << "\n";
    }
}

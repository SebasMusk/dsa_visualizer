/* ---
titulo: Todos los anagramas
problema: https://cses.fi/problemset/task/1622
original: Creating Strings
tema: completa
nivel: 1
autor: ejemplo
vistas:
  s: texto  # ordena revuelve str texto
  palabras: lista  # crece list textos
entrada: |
  casa
salida: |
  12
  aacs
  aasc
  acas
  acsa
  asac
  asca
  caas
  casa
  csaa
  saac
  saca
  scaa
--- */
// next_permutation da la siguiente palabra en orden alfabético, y no repite aunque haya letras iguales.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    sort(s.begin(), s.end());
    vector<string> palabras;
    do palabras.push_back(s);
    while (next_permutation(s.begin(), s.end()));
    cout << palabras.size() << "\n";
    for (string& p : palabras) cout << p << "\n";
}

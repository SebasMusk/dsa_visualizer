/* ---
titulo: La racha más larga
problema: https://cses.fi/problemset/task/1069
original: Repetitions
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # str texto
entrada: |
  ATTCGGGA
salida: |
  3
--- */
// Se recorre el texto una vez, contando cuántas letras iguales van seguidas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int racha = 1, mejor = 1;
    for (int i = 1; i < (int)s.size(); i++) {
        if (s[i] == s[i - 1]) racha++;
        else racha = 1;
        mejor = max(mejor, racha);
    }
    cout << mejor << "\n";
}

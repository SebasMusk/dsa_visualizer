/* ---
titulo: Deshacer la transformada de Burrows-Wheeler
problema: https://cses.fi/problemset/task/1113
original: String Transform
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  sig: funcional  # 1d identidad leida list ordena salta todos_saltan
entrada: |
  anb#aa
salida: |
  ana#a
--- */
// Dan la última letra de cada giro, con los giros ordenados; ordenándolas salen las primeras. Las letras iguales van en el mismo orden en
// las dos columnas, y así se sabe de cada primera letra cuál es la que la sigue.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> sig(n);
    iota(sig.begin(), sig.end(), 0);
    stable_sort(sig.begin(), sig.end(), [&](int a, int b) { return s[a] < s[b]; });
    int i = sig[0];                             // la fila que empieza por #
    for (int k = 1; k < n; k++) {
        i = sig[i];
        cout << s[i];
    }
    cout << "\n";
}

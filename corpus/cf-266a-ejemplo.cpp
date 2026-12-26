/* ---
titulo: Quitar piedras hasta que no haya dos iguales seguidas
problema: https://codeforces.com/problemset/problem/266/A
original: Stones on the Table
tema: pasos
nivel: 1
autor: ejemplo
vistas:
  s: texto  # str texto
entrada: |
  8
  RRGBBBRG
salida: |
  3
--- */
// De cada fila de piedras iguales tiene que quedar una. Sobra cada piedra que es como la de antes.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    string s;
    cin >> n >> s;
    int sobran = 0;
    for (int i = 1; i < n; i++)
        if (s[i] == s[i - 1]) sobran++;
    cout << sobran << "\n";
}

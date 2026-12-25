/* ---
titulo: La función Z
tema: cadenas
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  z: lista  # 1d cuenta list
entrada: |
  aabxaabaab
salida: |
  0 1 0 0 3 1 0 3 1 0
--- */
// z[i]: cuántas letras seguidas desde i coinciden con el principio. [l, r) es el trozo ya comparado que llega más lejos:
// lo que cae dentro se copia de su espejo en el principio.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> z(n);
    for (int i = 1, l = 0, r = 0; i < n; i++) {
        if (i < r) z[i] = min(r - i, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        if (i + z[i] > r) {
            l = i;
            r = i + z[i];
        }
    }
    for (int x : z) cout << x << " ";
    cout << "\n";
}

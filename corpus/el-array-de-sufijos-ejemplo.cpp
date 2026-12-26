/* ---
titulo: El array de sufijos
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  sa: lista  # 1d identidad list ordena
  rango: lista  # 1d list
  nuevo: lista  # 1d list
  clave: lista  # 2d parejas tuple_list
entrada: |
  banana
salida: |
  5 3 1 0 4 2
--- */
// Se ordenan los sufijos por su primera letra, luego por las 2 primeras, las 4, las 8… Cada vez basta con
// comparar dos rangos ya calculados: el de la primera mitad y el de la segunda.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s;
    cin >> s;
    int n = s.size();
    vector<int> sa(n), rango(s.begin(), s.end()), nuevo(n);
    iota(sa.begin(), sa.end(), 0);
    for (int k = 1;; k *= 2) {
        vector<pair<int, int>> clave(n);
        for (int i = 0; i < n; i++) clave[i] = {rango[i], i + k < n ? rango[i + k] : -1};
        sort(sa.begin(), sa.end(), [&](int a, int b) { return clave[a] < clave[b]; });
        nuevo[sa[0]] = 0;
        for (int j = 1; j < n; j++) nuevo[sa[j]] = nuevo[sa[j - 1]] + (clave[sa[j]] != clave[sa[j - 1]]);
        rango = nuevo;
        if (rango[sa[n - 1]] == n - 1) break;       // ya no hay empates
    }
    for (int i : sa) cout << i << " ";
    cout << "\n";
}

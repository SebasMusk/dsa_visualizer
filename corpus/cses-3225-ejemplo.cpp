/* ---
titulo: Qué cadena tiene este orden de sufijos
problema: https://cses.fi/problemset/task/3225
original: Inverse Suffix Array
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  orden: lista  # 1d list
  sitio: lista  # 1d list
  res: texto  # str texto
entrada: |
  6
  6 4 1 5 2 3
salida: |
  abcaba
--- */
// Se ponen las letras en el orden de los sufijos, repitiendo la misma mientras se pueda. Dos seguidos
// pueden empezar por la misma letra si lo que queda al quitársela también está en orden.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> orden(n), sitio(n + 1);
    for (int i = 0; i < n; i++) {
        cin >> orden[i];
        orden[i]--;
        sitio[orden[i]] = i;
    }
    sitio[n] = -1;                              // el sufijo vacío va antes que todos
    string res(n, 'a');
    char letra = 'a';
    for (int i = 0; i < n; i++) {
        int x = orden[i];
        if (i > 0 && sitio[orden[i - 1] + 1] > sitio[x + 1]) letra++;
        if (letra > 'z') {
            cout << -1 << "\n";
            return 0;
        }
        res[x] = letra;
    }
    cout << res << "\n";
}

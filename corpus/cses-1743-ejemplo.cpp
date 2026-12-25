/* ---
titulo: Reordenar sin dos letras iguales seguidas
problema: https://cses.fi/problemset/task/1743
original: String Reorder
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  s: texto  # str texto
  veces: lista  # 1d cuenta list
entrada: |
  HAPPA
salida: |
  AHPAP
--- */
// Se pone siempre la letra más pequeña posible. Solo hay que vigilar una cosa: si alguna letra ocupa ya más de la mitad
// de lo que queda, tiene que ir ella, porque si no al final sobrarían dos juntas.
#include <bits/stdc++.h>
using namespace std;

int main() {
    string s, res;
    cin >> s;
    int quedan = s.size();
    vector<int> veces(26);
    for (char c : s) veces[c - 'A']++;
    for (int k = 0; k < 26; k++)
        if (veces[k] > (quedan + 1) / 2) {
            cout << -1 << "\n";
            return 0;
        }
    int antes = -1;
    while (quedan) {
        int va = -1;
        for (int k = 0; k < 26; k++) if (2 * veces[k] > quedan) va = k;         // esta no puede esperar
        for (int k = 0; k < 26 && va == -1; k++) if (veces[k] && k != antes) va = k;
        res += char('A' + va);
        veces[va]--;
        quedan--;
        antes = va;
    }
    cout << res << "\n";
}

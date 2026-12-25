/* ---
titulo: Subconjuntos cuyo producto es un cuadrado
problema: https://cses.fi/problemset/task/3193
original: Square Subsets
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  base: mapa  # grupos map mapa_listas
  s: lista  # 1d crece set
  otro: lista  # 1d set
entrada: |
  6
  6 10 15 4 14 21
salida: |
  8
--- */
// Un cuadrado tiene todos los exponentes pares: de cada número importan los primos que lleva un número impar de veces, y al multiplicar se hace el XOR de esos conjuntos. Con
// eliminación de Gauss se quedan los que hacen falta, y cada uno de los demás dobla las maneras.
#include <bits/stdc++.h>
using namespace std;

set<int> impares(int x) {
    set<int> s;
    for (int p = 2; p * p <= x; p++)
        while (x % p == 0) {
            if (!s.insert(p).second) s.erase(p);
            x /= p;
        }
    if (x > 1) s.insert(x);
    return s;
}

int main() {
    int n;
    cin >> n;
    map<int, set<int>> base;                    // cada uno, por su primo más grande
    long long maneras = 1;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        set<int> s = impares(x);
        while (!s.empty() && base.count(*s.rbegin())) {
            set<int> otro = base[*s.rbegin()];
            for (int p : otro)
                if (!s.insert(p).second) s.erase(p);
        }
        if (s.empty()) maneras = maneras * 2 % 1000000007;
        else base[*s.rbegin()] = s;
    }
    cout << maneras << "\n";
}

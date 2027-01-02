/* ---
titulo: Dos permutaciones que suman primos
problema: https://cses.fi/problemset/task/3423
original: Permutation Prime Sums
tema: numeros
nivel: 2
autor: ejemplo
vistas:
  b: lista  # 1d list
entrada: |
  8
salida: |
  1 2 3 4 5 6 7 8
  2 1 8 7 6 5 4 3
--- */
// Entre n y 2n siempre hay un primo p (Bertrand). Los números de p - n a n se emparejan entre sí para que sumen p: el primero con el último, el segundo
// con el penúltimo… Quedan los de antes, y se repite con ellos.
#include <bits/stdc++.h>
using namespace std;

bool primo(int x) {
    for (int d = 2; d * d <= x; d++) if (x % d == 0) return false;
    return x > 1;
}

int main() {
    int n;
    cin >> n;
    vector<int> b(n + 1);
    for (int hasta = n; hasta > 0;) {
        int p = hasta + 1;
        while (!primo(p)) p++;
        for (int i = p - hasta; i <= hasta; i++) b[i] = p - i;
        hasta = p - hasta - 1;
    }
    for (int i = 1; i <= n; i++) cout << i << " ";
    cout << "\n";
    for (int i = 1; i <= n; i++) cout << b[i] << " ";
    cout << "\n";
}

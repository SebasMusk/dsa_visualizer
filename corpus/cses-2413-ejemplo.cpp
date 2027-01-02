/* ---
titulo: Torres de ancho 2 hechas con rectángulos
problema: https://cses.fi/problemset/task/2413
original: Counting Towers
tema: dp
nivel: 2
autor: ejemplo
vistas:
  altura: lista  # 1d list
  ancha: lista  # 1d list
  dos: lista  # 1d list
entrada: |
  3
  2
  6
  1
salida: |
  8
  2864
  2
--- */
// Lo único que importa de lo que hay debajo es si la última fila es una pieza ancha o dos estrechas. De una ancha: se
// alarga o se corta (2) y puede venir de dos estrechas cortadas a la vez (1). De dos estrechas: 4 maneras, y 1 si había una ancha.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;

int main() {
    int t;
    cin >> t;
    vector<int> altura(t);
    for (int& n : altura) cin >> n;
    int alta = *max_element(altura.begin(), altura.end());
    vector<long long> ancha(alta + 1), dos(alta + 1);
    ancha[1] = dos[1] = 1;
    for (int i = 2; i <= alta; i++) {
        ancha[i] = (2 * ancha[i - 1] + dos[i - 1]) % MOD;
        dos[i] = (ancha[i - 1] + 4 * dos[i - 1]) % MOD;
    }
    for (int n : altura) cout << (ancha[n] + dos[n]) % MOD << "\n";
}

/* ---
titulo: Sumas sobre subconjuntos (SOS)
problema: https://cses.fi/problemset/task/1654
original: SOS Bit Problem
tema: bits
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  dentro: lista  # 1d cuenta list
  contiene: lista  # 1d cuenta list
entrada: |
  5
  3 7 2 9 2
salida: |
  3 2 5
  4 1 5
  2 4 4
  1 1 3
  2 4 4
--- */
// dentro[m]: cuántos números son un subconjunto de los bits de m. Se suma bit a bit, como en un cubo de n dimensiones.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);
    for (int& x : a) cin >> x;
    int B = __lg(*max_element(a.begin(), a.end())) + 1;      // cuántos bits hacen falta
    vector<int> dentro(1 << B), contiene(1 << B);
    for (int x : a) {
        dentro[x]++;
        contiene[x]++;
    }
    for (int b = 0; b < B; b++) {
        for (int m = 0; m < (1 << B); m++) {
            if (m >> b & 1) dentro[m] += dentro[m ^ (1 << b)];
            else contiene[m] += contiene[m | (1 << b)];
        }
    }
    int todos = (1 << B) - 1;
    for (int x : a)                         // los que caben en x, los que contienen a x, los que comparten algún bit
        cout << dentro[x] << " " << contiene[x] << " " << n - dentro[todos ^ x] << "\n";
}

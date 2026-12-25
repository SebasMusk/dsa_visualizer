/* ---
titulo: Números sin cifras iguales seguidas
problema: https://cses.fi/problemset/task/2220
original: Counting Numbers
tema: dp
nivel: 3
autor: ejemplo
vistas:
  n: texto  # str texto
  memo: rejilla  # 2d dos_indices list
entrada: |
  1 23
salida: |
  21
--- */
// Cifra a cifra. `justo` dice si lo escrito es igual que el principio de n: solo entonces hay un tope.
#include <bits/stdc++.h>
using namespace std;

string n;
long long memo[20][11];

long long cuenta(int i, int anterior, bool justo, bool empezado) {
    if (i == (int)n.size()) return 1;
    if (!justo && empezado && memo[i][anterior] != -1) return memo[i][anterior];
    long long total = 0;
    int tope = justo ? n[i] - '0' : 9;
    for (int c = 0; c <= tope; c++) {
        if (empezado && c == anterior) continue;
        total += cuenta(i + 1, c, justo && c == tope, empezado || c > 0);
    }
    if (!justo && empezado) memo[i][anterior] = total;
    return total;
}

long long hasta(long long x) {              // de 0 a x
    if (x < 0) return 0;
    n = to_string(x);
    memset(memo, -1, sizeof memo);
    return cuenta(0, 10, true, false);
}

int main() {
    long long a, b;
    cin >> a >> b;
    cout << hasta(b) - hasta(a - 1) << "\n";
}

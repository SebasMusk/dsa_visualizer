/* ---
titulo: Máximo común divisor: Euclides
tema: numeros
nivel: 1
autor: ejemplo
vistas:
entrada: |
  252 198
salida: |
  mcd 18
  mcm 2772
--- */
// mcd(a, b) = mcd(b, a % b): lo que divide a los dos divide también al resto. Acaba en muy pocos pasos.
#include <bits/stdc++.h>
using namespace std;

int mcd(int a, int b) {
    if (b == 0) return a;
    return mcd(b, a % b);
}

int main() {
    int a, b;
    cin >> a >> b;
    int d = mcd(a, b);
    cout << "mcd " << d << "\n";
    cout << "mcm " << a / d * b << "\n";       // se divide antes de multiplicar, para no pasarse
}

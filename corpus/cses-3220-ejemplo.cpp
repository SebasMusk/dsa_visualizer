/* ---
titulo: Ventana que se desliza: la suma
problema: https://cses.fi/problemset/task/3220
original: Sliding Window Sum
tema: rangos
nivel: 1
autor: ejemplo
vistas:
  v: lista  # 1d list
entrada: |
  8 3
  5 3 4 17
salida: |
  10
--- */
// Al pasar de una ventana a la siguiente entra un número por la derecha y sale otro por la izquierda: se suma uno y se resta el otro, sin
// volver a mirar los de en medio.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, k;
    long long x, a, b, c;
    cin >> n >> k >> x >> a >> b >> c;
    vector<long long> v(n);
    v[0] = x;
    for (int i = 1; i < n; i++) v[i] = (a * v[i - 1] + b) % c;
    long long suma = 0, res = 0;
    for (int i = 0; i < n; i++) {
        suma += v[i];
        if (i >= k) suma -= v[i - k];
        if (i >= k - 1) res ^= suma;            // piden el xor de todas las sumas, para no escribir millones
    }
    cout << res << "\n";
}

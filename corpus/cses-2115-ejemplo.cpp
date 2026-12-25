/* ---
titulo: Cuántos trozos tienen k unos, para todos los k
problema: https://cses.fi/problemset/task/2115
original: Bit Substrings
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  sitios: lista  # 1d cuenta list
  a: lista  # 2d parejas tuple_list
  b: lista  # 2d parejas tuple_list
  par: lista  # 2d parejas tuple_list
  impar: lista  # 2d parejas tuple_list
entrada: |
  10110
salida: |
  2 6 5 2 0 0
--- */
// Se cuenta en cuántos sitios se llevan i unos vistos. Los trozos con k unos van de un sitio con i a otro con i + k: son una multiplicación de polinomios, uno de ellos del revés, y se hace
// con la transformada rápida de Fourier. Con k = 0 cada pareja sale dos veces, y además sobra cada sitio consigo mismo.
#include <bits/stdc++.h>
using namespace std;

typedef complex<double> cd;

void fft(vector<cd>& a, bool vuelta) {
    int n = a.size();
    if (n == 1) return;
    vector<cd> par(n / 2), impar(n / 2);
    for (int i = 0; i < n; i++) (i % 2 ? impar : par)[i / 2] = a[i];
    fft(par, vuelta);
    fft(impar, vuelta);
    for (int i = 0; i < n / 2; i++) {
        cd giro = polar(1.0, (vuelta ? -2 : 2) * M_PI * i / n) * impar[i];
        a[i] = par[i] + giro;
        a[i + n / 2] = par[i] - giro;
    }
}

int main() {
    string s;
    cin >> s;
    int n = s.size(), unos = 0;
    vector<int> sitios(n + 1);                  // con cuántos unos vistos se está en cada sitio
    sitios[0] = 1;
    for (char c : s) {
        unos += c == '1';
        sitios[unos]++;
    }
    int tam = 1;
    while (tam < 2 * unos + 2) tam *= 2;
    vector<cd> a(tam), b(tam);
    for (int i = 0; i <= unos; i++) {
        a[i] = sitios[i];
        b[unos - i] = sitios[i];
    }
    fft(a, false);
    fft(b, false);
    for (int i = 0; i < tam; i++) a[i] *= b[i];
    fft(a, true);
    for (int k = 0; k <= n; k++) {
        long long hay = k <= unos ? llround(a[unos + k].real() / tam) : 0;
        cout << (k ? hay : (hay - n - 1) / 2) << " ";
    }
    cout << "\n";
}

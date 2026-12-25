/* ---
titulo: Pasar una máscara por una señal: la FFT
problema: https://cses.fi/problemset/task/2113
original: Signal Processing
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 2d parejas seguidos tuple_list
  b: lista  # 2d parejas seguidos tuple_list
  par: lista  # 2d crece parejas seguidos tuple_list
  impar: lista  # 2d crece parejas seguidos tuple_list
entrada: |
  3 2
  2 4 1
  3 5
salida: |
  10 26 17 3
--- */
// Con la máscara dada la vuelta es multiplicar dos polinomios. La FFT los evalúa en las raíces de la unidad: los coeficientes pares por un lado y
// los impares por otro, y con esas dos mitades salen todos los valores. Se multiplican uno a uno, y se vuelve.
#include <bits/stdc++.h>
using namespace std;

using C = complex<double>;

void fft(vector<C>& a, int signo) {
    int n = a.size();
    if (n == 1) return;
    vector<C> par, impar;
    for (int i = 0; i < n; i += 2) {
        par.push_back(a[i]);
        impar.push_back(a[i + 1]);
    }
    fft(par, signo);
    fft(impar, signo);
    for (int k = 0; k < n / 2; k++) {
        C w = polar(1.0, signo * 2 * acos(-1) * k / n) * impar[k];
        a[k] = par[k] + w;
        a[k + n / 2] = par[k] - w;
    }
}

int main() {
    int n, m;
    cin >> n >> m;
    int tam = 1;
    while (tam < n + m - 1) tam *= 2;
    vector<C> a(tam), b(tam);
    for (int i = 0; i < n; i++) cin >> a[i];
    for (int i = m - 1; i >= 0; i--) cin >> b[i];
    fft(a, 1);
    fft(b, 1);
    for (int i = 0; i < tam; i++) a[i] *= b[i];
    fft(a, -1);
    for (int i = 0; i < n + m - 1; i++) cout << llround(a[i].real() / tam) << " ";
    cout << "\n";
}

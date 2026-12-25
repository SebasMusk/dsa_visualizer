/* ---
titulo: Dos prefijos con la media más alta
problema: https://cses.fi/problemset/task/3361
original: Two Array Average
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d list
  b: lista  # 1d list
entrada: |
  4
  3 7 5 1
  2 4 9 3
salida: |
  2 3
--- */
// Se parte de una media cualquiera. Quitándosela a todos, el prefijo que más suma de cada lista es el que más la mejora: con esos dos sale otra más alta, y se repite. Cuando ya no
// sube, es la mejor.
#include <bits/stdc++.h>
using namespace std;

int n;

pair<int, double> mejor(const vector<double>& v, double media) {       // hasta dónde llega el prefijo, y cuánto suma
    int hasta = 1;
    double suma = 0, gana = -1e18, total = 0;
    for (int i = 0; i < n; i++) {
        suma += v[i];
        double extra = suma - media * (i + 1);          // lo que le saca a la media
        if (extra > gana) {
            gana = extra;
            hasta = i + 1;
            total = suma;
        }
    }
    return {hasta, total};
}

int main() {
    cin >> n;
    vector<double> a(n), b(n);
    for (auto& x : a) cin >> x;
    for (auto& x : b) cin >> x;
    double media = 0;
    while (true) {
        auto [k, sumaA] = mejor(a, media);
        auto [m, sumaB] = mejor(b, media);
        double nueva = (sumaA + sumaB) / (k + m);
        if (nueva <= media * (1 + 1e-12)) {
            cout << k << " " << m << "\n";
            break;
        }
        media = nueva;
    }
}

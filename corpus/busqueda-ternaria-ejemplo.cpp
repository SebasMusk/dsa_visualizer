/* ---
titulo: Búsqueda ternaria
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  casas: lista  # 1d list
entrada: |
  4
  3 18 7 11
salida: |
  10 8
--- */
// Una función que baja y luego sube: comparando dos puntos del medio se sabe qué tercio no puede tener el
// mínimo.
#include <bits/stdc++.h>
using namespace std;

vector<int> casas;

int coste(int x) {                          // la distancia de x a la casa más lejana
    int lejos = 0;
    for (int c : casas) lejos = max(lejos, abs(x - c));
    return lejos;
}

int main() {
    int n;
    cin >> n;
    casas.resize(n);
    for (int& c : casas) cin >> c;
    int lo = *min_element(casas.begin(), casas.end()), hi = *max_element(casas.begin(), casas.end());
    while (hi - lo > 2) {
        int m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
        if (coste(m1) <= coste(m2)) hi = m2;
        else lo = m1;
    }
    int mejor = lo;
    for (int x = lo; x <= hi; x++)
        if (coste(x) < coste(mejor)) mejor = x;
    cout << mejor << " " << coste(mejor) << "\n";
}

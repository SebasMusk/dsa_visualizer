/* ---
titulo: El juego de los monstruos, sin ningún orden
problema: https://cses.fi/problemset/task/2085
original: Monster Game II
tema: dp
nivel: 3
autor: ejemplo
vistas:
  t: segmentos  # hijos1 intercambia rectas structs
  s[]: lista  # 1d list
  f: lista  # 1d list
entrada: |
  4 20
  12 3 6 14
  9 4 7 5
salida: |
  116
--- */
// Si el último al que mataste es j, matar a i cuesta dp[j] + f[j] · s[i]: una recta en s[i] por cada j. Se quiere la más baja, y como llegan en
// cualquier orden, se guardan en un árbol de Li Chao: en cada tramo, la que gana en el punto medio.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long f = 0, b = 4e18;
    long long en(long long s) const { return f * s + b; }
};

vector<Recta> t;

void pon(Recta r, int p, int izq, int der) {
    int medio = (izq + der) / 2;
    if (r.en(medio) < t[p].en(medio)) swap(r, t[p]);
    if (izq == der) return;
    if (r.en(izq) < t[p].en(izq)) pon(r, 2 * p, izq, medio);
    if (r.en(der) < t[p].en(der)) pon(r, 2 * p + 1, medio + 1, der);
}

int main() {
    int n;
    long long x;
    cin >> n >> x;
    vector<int> s(n), f(n);
    for (int& v : s) cin >> v;
    for (int& v : f) cin >> v;
    int mayor = *max_element(s.begin(), s.end());
    t.resize(4 * (mayor + 1));
    pon({x, 0}, 1, 0, mayor);
    long long tiempo = 0;
    for (int i = 0; i < n; i++) {
        tiempo = 4e18;
        for (int p = 1, izq = 0, der = mayor; izq <= der;) {
            tiempo = min(tiempo, t[p].en(s[i]));
            int medio = (izq + der) / 2;
            if (izq == der) break;
            if (s[i] <= medio) p = 2 * p, der = medio;
            else p = 2 * p + 1, izq = medio + 1;
        }
        pon({f[i], tiempo}, 1, 0, mayor);
    }
    cout << tiempo << "\n";
}

/* ---
titulo: Los dos puntos más alejados: calibres
tema: geometria
nivel: 3
autor: ejemplo
vistas:
  p: puntos  # 2d geometria ordena parejas revuelve tuple_list
  env: puntos  # 2d crece da_la_vuelta geometria mengua parejas seguidos tuple_list
entrada: |
  7
  1 2
  6 1
  8 5
  4 4
  3 8
  7 7
  0 6
salida: |
  65
--- */
// Los dos más alejados son vértices de la envolvente convexa. Al pasar de un lado al siguiente, el vértice que le queda más lejos también avanza, y nunca vuelve atrás: dando una vuelta se
// prueban todas las parejas que pueden ser. Escribe la distancia al cuadrado.
#include <bits/stdc++.h>
using namespace std;

typedef pair<long long, long long> Punto;

long long cruz(Punto a, Punto b, Punto c) {
    return (b.first - a.first) * (c.second - a.second) - (b.second - a.second) * (c.first - a.first);
}
long long lejos(Punto a, Punto b) {
    long long x = a.first - b.first, y = a.second - b.second;
    return x * x + y * y;
}

int main() {
    int n;
    cin >> n;
    vector<Punto> p(n), env;
    for (auto& [x, y] : p) cin >> x >> y;
    sort(p.begin(), p.end());
    p.erase(unique(p.begin(), p.end()), p.end());
    for (int vuelta = 0; vuelta < 2; vuelta++) {        // por debajo y, al revés, por encima
        size_t base = env.size();
        for (auto q : p) {
            while (env.size() >= base + 2 && cruz(env[env.size() - 2], env.back(), q) <= 0) env.pop_back();
            env.push_back(q);
        }
        env.pop_back();                                 // es el primero de la otra mitad
        reverse(p.begin(), p.end());
    }
    if (env.empty()) env.push_back(p[0]);
    int h = env.size(), j = 1 % h;
    long long mejor = 0;
    for (int i = 0; i < h; i++) {
        int s = (i + 1) % h;
        while (cruz(env[i], env[s], env[(j + 1) % h]) > cruz(env[i], env[s], env[j])) j = (j + 1) % h;
        mejor = max({mejor, lejos(env[i], env[j]), lejos(env[s], env[j]), lejos(env[i], env[s])});
    }
    cout << mejor << "\n";
}

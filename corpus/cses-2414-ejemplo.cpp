/* ---
titulo: De las sumas por parejas, los números
problema: https://cses.fi/problemset/task/2414
original: List of Sums
tema: voraces
nivel: 3
autor: ejemplo
vistas:
  sumas: lista  # 1d list ordena
  lista: lista  # 1d crece list
  quedan: mapa  # cuenta map mapa
entrada: |
  4
  9 5 12 6 8 11
salida: |
  1 4 5 7
--- */
// Si a, b y c son los tres más pequeños, la menor suma es a + b y la siguiente a + c. La de b + c puede
// ser cualquiera de las que siguen: se prueban, y con ella sale a. Después, la menor suma que queda sin
// explicar es siempre a más un número nuevo.
#include <bits/stdc++.h>
using namespace std;

vector<long long> sumas;

vector<long long> prueba(long long bc) {
    long long dos_a = sumas[0] + sumas[1] - bc, a = dos_a / 2;
    if (a < 1 || dos_a % 2 != 0) return {};
    map<long long, int> quedan;
    for (long long s : sumas) quedan[s]++;
    vector<long long> lista = {a};
    for (long long s : sumas) {
        if (quedan[s] == 0) continue;           // ya está explicada
        long long nuevo = s - a;
        for (long long y : lista) {
            if (quedan[y + nuevo] == 0) return {};
            quedan[y + nuevo]--;
        }
        lista.push_back(nuevo);
    }
    return lista;
}

int main() {
    int n;
    cin >> n;
    sumas.resize(n * (n - 1) / 2);
    for (auto& s : sumas) cin >> s;
    sort(sumas.begin(), sumas.end());
    for (int i = 2; i < n; i++) {
        vector<long long> lista = prueba(sumas[i]);
        if (lista.empty()) continue;
        for (long long x : lista) cout << x << " ";
        cout << "\n";
        break;
    }
}

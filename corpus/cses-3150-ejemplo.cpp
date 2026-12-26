/* ---
titulo: Cuántos distintos hay, sumando todos los tramos
problema: https://cses.fi/problemset/task/3150
original: Distinct Values Sum
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  x: lista  # 1d list
  ultimo: mapa  # map mapa
entrada: |
  6
  4 2 4 4 7 2
salida: |
  41
--- */
// Cada número se cuenta en los tramos en los que es el primero de su valor: empiezan después de la vez
// anterior que salió, y acaban en él o más allá.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> x(n);
    for (int& v : x) cin >> v;
    map<int, int> ultimo;                   // dónde salió cada valor por última vez, contando desde 1
    long long total = 0;
    for (int i = 0; i < n; i++) {
        long long empiezan = i + 1 - ultimo[x[i]], acaban = n - i;
        total += empiezan * acaban;
        ultimo[x[i]] = i + 1;
    }
    cout << total << "\n";
}

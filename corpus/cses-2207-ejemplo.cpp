/* ---
titulo: El juego de Grundy: partir montones
problema: https://cses.fi/problemset/task/2207
original: Grundy's Game
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  montones: lista  # 1d list
  grundy: lista  # 1d cuenta list
  salen: lista  # 1d crece set
entrada: |
  3
  6
  7
  8
salida: |
  first
  second
  first
--- */
// Partir un montón en dos distintos es jugar a dos juegos a la vez: su valor es el XOR. El de n es el menor número que no sale en ninguna jugada (mex).
// De 1222 en adelante no se ha encontrado ningún montón que valga 0: siempre gana quien empieza.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    vector<int> montones(t);
    for (int& n : montones) cin >> n;
    int N = min(1222, *max_element(montones.begin(), montones.end()));
    vector<int> grundy(N + 1);
    for (int n = 1; n <= N; n++) {
        set<int> salen;
        for (int a = 1; 2 * a < n; a++) salen.insert(grundy[a] ^ grundy[n - a]);
        while (salen.count(grundy[n])) grundy[n]++;
    }
    for (int n : montones) cout << (n > N || grundy[n] ? "first" : "second") << "\n";
}

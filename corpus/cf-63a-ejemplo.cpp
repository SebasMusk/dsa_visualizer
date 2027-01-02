/* ---
titulo: Quién baja antes del barco: ordenar a tu manera
problema: https://codeforces.com/problemset/problem/63/A
original: Sinking Ship
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
  gente: lista  # 2d ordena tuple_list
  turno: mapa  # fija map mapa
entrada: |
  6
  Jack captain
  Alicia woman
  Carlos man
  Teddy rat
  Bob child
  Julia woman
salida: |
  Teddy
  Alicia
  Bob
  Julia
  Carlos
  Jack
--- */
// A cada cargo se le da un turno y se ordena por él. stable_sort no cambia el orden de los que empatan.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<pair<string, string>> gente(n);
    for (auto& [nombre, cargo] : gente) cin >> nombre >> cargo;
    map<string, int> turno = {{"rat", 0}, {"woman", 1}, {"child", 1}, {"man", 2}, {"captain", 3}};
    stable_sort(gente.begin(), gente.end(), [&](auto& a, auto& b) {
        return turno[a.second] < turno[b.second];
    });
    for (auto& [nombre, cargo] : gente) cout << nombre << "\n";
}

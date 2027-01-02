/* ---
titulo: Sin dos seguidos juntos, y la primera por orden
problema: https://cses.fi/problemset/task/3175
original: Beautiful Permutation II
tema: voraces
nivel: 2
autor: ejemplo
vistas:
  res: lista  # 1d crece list mengua
  quedan: lista  # 1d crece list
entrada: |
  9
salida: |
  1 3 5 2 4 7 9 6 8
--- */
// De menor a mayor pero saltando, 1 3 5 2 4, y otra vez desde el 6. Solo hay que tener cuidado al final, para que no queden dos que no pueden ir juntos: los ocho últimos se prueban en
// orden, y se vuelve atrás si no salen.
#include <bits/stdc++.h>
using namespace std;

vector<int> res, quedan;

bool acaba() {
    if (quedan.empty()) return true;
    for (int i = 0; i < (int)quedan.size(); i++) {
        int x = quedan[i];
        if (!res.empty() && abs(res.back() - x) == 1) continue;
        res.push_back(x);
        quedan.erase(quedan.begin() + i);
        if (acaba()) return true;
        quedan.insert(quedan.begin() + i, x);
        res.pop_back();
    }
    return false;
}

int main() {
    int n, van = 0;
    cin >> n;
    for (; n - van > 8; van += 5)
        for (int x : {1, 3, 5, 2, 4}) res.push_back(van + x);
    for (int x = van + 1; x <= n; x++) quedan.push_back(x);
    if (!acaba()) {
        cout << "NO SOLUTION\n";
        return 0;
    }
    for (int x : res) cout << x << " ";
    cout << "\n";
}

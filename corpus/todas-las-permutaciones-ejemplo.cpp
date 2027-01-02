/* ---
titulo: Todas las permutaciones
tema: completa
nivel: 1
autor: ejemplo
vistas:
  actual: lista  # 1d crece list mengua
  usado: lista  # 1d list no_enteros
entrada: |
  3
salida: |
  1 2 3
  1 3 2
  2 1 3
  2 3 1
  3 1 2
  3 2 1
--- */
// Se va llenando una lista; en cada sitio se prueban todos los que aún no se han usado.
#include <bits/stdc++.h>
using namespace std;

int n;
vector<int> actual;
vector<bool> usado;

void sigue() {
    if ((int)actual.size() == n) {
        for (int x : actual) cout << x << " ";
        cout << "\n";
        return;
    }
    for (int x = 1; x <= n; x++) {
        if (usado[x]) continue;
        usado[x] = true;
        actual.push_back(x);
        sigue();
        actual.pop_back();
        usado[x] = false;
    }
}

int main() {
    cin >> n;
    usado.resize(n + 1);
    sigue();
}

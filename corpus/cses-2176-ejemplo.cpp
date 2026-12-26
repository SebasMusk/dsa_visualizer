/* ---
titulo: Alfiles que no se amenazan
problema: https://cses.fi/problemset/task/2176
original: Counting Bishops
tema: dp
nivel: 3
autor: ejemplo
vistas:
  largos: lista  # 1d crece list ordena
  dp: lista  # 1d list
  nuevo: lista  # 1d crece list
  blancas: lista  # 1d fija list
  negras: lista  # 1d fija list
entrada: |
  3 2
salida: |
  26
--- */
// Un alfil nunca cambia de color: los de las blancas y los de las negras van por separado. En un color,
// sus diagonales en un sentido se ponen de la más corta a la más larga; en la siguiente, cada alfil ya
// puesto quita justo una casilla.
#include <bits/stdc++.h>
using namespace std;

const int MOD = 1e9 + 7;
int n, k;

vector<long long> maneras(int color) {          // dp[j]: con j alfiles en las casillas de ese color
    vector<int> largos;
    for (int s = color; s < 2 * n - 1; s += 2) largos.push_back(n - abs(n - 1 - s));
    sort(largos.begin(), largos.end());
    vector<long long> dp = {1};
    for (int largo : largos) {
        vector<long long> nuevo = dp;
        nuevo.push_back(0);
        for (int j = 0; j < (int)dp.size(); j++)
            if (largo > j) nuevo[j + 1] = (nuevo[j + 1] + dp[j] * (largo - j)) % MOD;
        dp = nuevo;
    }
    return dp;
}

int main() {
    cin >> n >> k;
    vector<long long> blancas = maneras(0), negras = maneras(1);
    long long total = 0;
    for (int j = 0; j <= k; j++)
        if (j < (int)blancas.size() && k - j < (int)negras.size()) total = (total + blancas[j] * negras[k - j]) % MOD;
    cout << total << "\n";
}

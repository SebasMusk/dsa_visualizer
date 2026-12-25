/* ---
titulo: Viajes en ascensor
problema: https://cses.fi/problemset/task/1653
original: Elevator Rides
tema: dp
nivel: 3
autor: ejemplo
vistas:
  peso: lista  # 1d list
  dp: lista  # 2d parejas tuple_list
entrada: |
  4 10
  4 8 6 1
salida: |
  2
--- */
// dp[mask]: con la gente de mask ya arriba, menos viajes y, a igualdad, menos peso en el último.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, x;
    cin >> n >> x;
    vector<int> peso(n);
    for (int& p : peso) cin >> p;
    vector<pair<int, int>> dp(1 << n, {n + 1, 0});
    dp[0] = {1, 0};
    for (int mask = 1; mask < (1 << n); mask++) {
        for (int i = 0; i < n; i++) {
            if (!(mask >> i & 1)) continue;
            auto [viajes, lleva] = dp[mask ^ (1 << i)];     // el último en subir es i
            if (lleva + peso[i] <= x) lleva += peso[i];
            else viajes++, lleva = peso[i];
            dp[mask] = min(dp[mask], {viajes, lleva});
        }
    }
    cout << dp[(1 << n) - 1].first << "\n";
}

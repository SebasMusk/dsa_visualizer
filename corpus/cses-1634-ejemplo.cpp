/* ---
titulo: Monedas: DP en una lista
problema: https://cses.fi/problemset/task/1634
original: Minimizing Coins
tema: dp
nivel: 1
autor: ejemplo
vistas:
  monedas: lista  # 1d list
  dp: lista  # 1d list
entrada: |
  3 11
  1 5 7
salida: |
  3
--- */
// dp[i]: con cuántas monedas, como poco, se paga i. La última es alguna de las que hay: se prueban todas, y para lo que falta, i - c, ya se sabe la respuesta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    const int INF = 1e9;
    int n, x;
    cin >> n >> x;
    vector<int> monedas(n), dp(x + 1, INF);
    for (int& c : monedas) cin >> c;
    dp[0] = 0;
    for (int i = 1; i <= x; i++)
        for (int c : monedas)
            if (c <= i) dp[i] = min(dp[i], dp[i - c] + 1);
    cout << (dp[x] < INF ? dp[x] : -1) << "\n";
}

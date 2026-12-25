/* ---
titulo: El juego de los monstruos: truco de la envolvente
problema: https://cses.fi/problemset/task/2084
original: Monster Game I
tema: dp
nivel: 3
autor: ejemplo
vistas:
  s: lista  # 1d list
  f: lista  # 1d list
  rectas: rectas  # crece deque mengua parejas rectas structs
entrada: |
  5 100
  20 30 40 50 90
  90 60 20 20 10
salida: |
  5800
--- */
// dp[i] = mínimo de dp[j] + f[j]·s[i]: cada j es una recta y se pregunta por la más baja en x = s[i].
// Las pendientes bajan y las x suben: basta una cola con las rectas que alguna vez son la más baja.
#include <bits/stdc++.h>
using namespace std;

struct Recta {
    long long m, b;
    long long en(long long x) const { return m * x + b; }
};

bool sobra(Recta a, Recta b, Recta c) {     // b nunca gana: a y c se cortan por debajo de ella
    return (c.b - a.b) * (a.m - b.m) <= (b.b - a.b) * (a.m - c.m);
}

int main() {
    int n;
    long long f0;
    cin >> n >> f0;
    vector<long long> s(n), f(n);
    for (auto& x : s) cin >> x;
    for (auto& x : f) cin >> x;
    deque<Recta> rectas = {{f0, 0}};
    long long dp = 0;
    for (int i = 0; i < n; i++) {
        while (rectas.size() > 1 && rectas[1].en(s[i]) <= rectas[0].en(s[i])) rectas.pop_front();
        dp = rectas[0].en(s[i]);
        Recta nueva = {f[i], dp};
        while (rectas.size() > 1 && sobra(rectas[rectas.size() - 2], rectas.back(), nueva)) rectas.pop_back();
        rectas.push_back(nueva);
    }
    cout << dp << "\n";
}

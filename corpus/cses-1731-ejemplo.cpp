/* ---
titulo: Trie en una matriz
problema: https://cses.fi/problemset/task/1731
original: Word Combinations
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  sig: trie  # 2d crea_nodo dos_indices list salta2
  fin: lista  # 1d list
  s: texto  # str texto
  dp: lista  # 1d list
entrada: |
  ababc
  4
  ab
  abab
  c
  cb
salida: |
  2
--- */
// dp[i]: de cuántas maneras se forma lo que va de i al final. Desde cada i se baja por el trie leyendo el texto: cada vez que ahí acaba una palabra, se suma lo que se puede
// hacer con lo que queda. sig[u][c] es a qué nodo se va desde u con la letra c.
#include <bits/stdc++.h>
using namespace std;

const int N = 1000006, MOD = 1e9 + 7;
int sig[N][26], fin[N], nodos = 1;

void inserta(const string& s) {
    int u = 0;
    for (char ch : s) {
        int c = ch - 'a';
        if (!sig[u][c]) sig[u][c] = nodos++;
        u = sig[u][c];
    }
    fin[u] = 1;
}

int main() {
    string s;
    int k;
    cin >> s >> k;
    while (k--) {
        string w;
        cin >> w;
        inserta(w);
    }
    int n = s.size();
    vector<int> dp(n + 1);
    dp[n] = 1;
    for (int i = n - 1; i >= 0; i--) {
        int u = 0;
        for (int j = i; j < n; j++) {
            u = sig[u][s[j] - 'a'];
            if (!u) break;
            if (fin[u]) dp[i] = (dp[i] + dp[j + 1]) % MOD;
        }
    }
    cout << dp[0] << "\n";
}

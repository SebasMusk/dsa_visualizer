/* ---
titulo: Permutaciones sin vecinos consecutivos
problema: https://cses.fi/problemset/task/1075
original: Counting Permutations
tema: combinatoria
nivel: 3
autor: ejemplo
vistas:
  c: rejilla  # 2d dos_indices list
  dos: lista  # 1d list
entrada: |
  6
salida: |
  90
--- */
// Se pegan a la fuerza algunos consecutivos y se quita lo contado de más. Con los n partidos en b bloques
// seguidos, los bloques se ordenan de b! maneras, y los que tienen dos o más se pueden escribir en los dos
// sentidos.
#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1e9 + 7;

int main() {
    int n;
    cin >> n;
    vector<vector<long long>> c(n + 1, vector<long long>(n + 1));   // números combinatorios
    vector<long long> dos(n + 1, 1);                // las potencias de 2
    for (int i = 0; i <= n; i++) {
        c[i][0] = 1;
        if (i) dos[i] = dos[i - 1] * 2 % MOD;
        for (int j = 1; j <= i; j++) c[i][j] = (c[i - 1][j - 1] + c[i - 1][j]) % MOD;
    }
    long long total = 0, orden = 1;                 // b!
    for (int b = 1; b <= n; b++) {
        orden = orden * b % MOD;
        long long bloques = b == n;
        for (int largos = 1; largos <= min(b, n - b); largos++)     // cuántos tienen dos o más
            bloques = (bloques + c[b][largos] * c[n - b - 1][largos - 1] % MOD * dos[largos]) % MOD;
        long long estos = orden * bloques % MOD;
        total = (total + ((n - b) % 2 == 0 ? estos : MOD - estos)) % MOD;
    }
    cout << total << "\n";
}

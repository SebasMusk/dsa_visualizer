/* ---
titulo: Un juego de cartas con el marcador ya puesto
problema: https://cses.fi/problemset/task/3399
original: Raab Game I
tema: pasos
nivel: 2
autor: ejemplo
vistas:
  uno: lista  # 1d list
  otro: lista  # 1d list
entrada: |
  2
  6 1 3
  3 2 0
salida: |
  YES
  1 2 3 4 5 6
  2 3 4 1 5 6
  NO
--- */
// Los empates se hacen con las cartas más altas, cada una contra la suya. En las demás, el segundo juega las mismas
// cartas corridas: en las b primeras saca una mayor y gana, y en las otras a le toca una menor.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    while (t--) {
        int n, a, b;
        cin >> n >> a >> b;
        if (a + b > n || (a == 0) != (b == 0)) {        // nadie gana siempre sin que el otro gane alguna vez
            cout << "NO\n";
            continue;
        }
        vector<int> uno(n), otro(n);
        for (int i = 0; i < n; i++) {
            uno[i] = otro[i] = i + 1;
            if (i < b) otro[i] = i + 1 + a;
            else if (i < a + b) otro[i] = i + 1 - b;
        }
        cout << "YES\n";
        for (int x : uno) cout << x << " ";
        cout << "\n";
        for (int x : otro) cout << x << " ";
        cout << "\n";
    }
}

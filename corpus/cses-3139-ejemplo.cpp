/* ---
titulo: Descubrir una permutación comparando
problema: https://cses.fi/problemset/task/3139
original: Hidden Permutation
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  orden: lista  # 1d crece list
  a: lista  # 1d list
juez: |
  n, *a = map(int, entrada.split())
  print(n)
  for _ in range(10001):
      que, *x = input().split()
      x = list(map(int, x))
      if que == "!":
          assert x == a, "la permutación no es esa"
          break
      assert que == "?" and len(x) == 2 and 1 <= min(x) and max(x) <= n, "se pregunta con ? y dos posiciones"
      print("YES" if a[x[0] - 1] < a[x[1] - 1] else "NO")
  else:
      assert False, "más de 10000 preguntas"
entrada: |
  6
  4 1 6 3 5 2
salida: |
  ? 1 2
  ? 1 3
  ? 1 4
  ? 2 4
  ? 1 5
  ? 3 5
  ? 1 6
  ? 4 6
  ? 2 6
  ! 4 1 6 3 5 2
--- */
// Cada respuesta dice cuál de dos números es menor, y eso es lo único que necesita una ordenación. Cada posición se mete en su sitio entre las que ya están en orden, y el sitio se
// busca por mitades: como mucho 10 preguntas por número, menos de 10000 en total.
#include <bits/stdc++.h>
using namespace std;

bool menor(int i, int j) {
    cout << "? " << i << " " << j << endl;
    string r;
    cin >> r;
    return r == "YES";
}

int main() {
    int n;
    cin >> n;
    vector<int> orden;                     // posiciones: primero la del número más pequeño
    for (int i = 1; i <= n; i++) {
        int lo = 0, hi = orden.size();
        while (lo < hi) {
            int m = (lo + hi) / 2;
            if (menor(orden[m], i)) lo = m + 1;
            else hi = m;
        }
        orden.insert(orden.begin() + lo, i);
    }
    vector<int> a(n + 1);
    for (int k = 0; k < n; k++) a[orden[k]] = k + 1;
    cout << "!";
    for (int i = 1; i <= n; i++) cout << " " << a[i];
    cout << endl;
}

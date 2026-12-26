/* ---
titulo: Ordenar a ciegas dando la vuelta a trozos
problema: https://cses.fi/problemset/task/3140
original: Inversion Sorting
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
  a: lista  # 1d crece list revuelve
juez: |
  n, *a = map(int, entrada.split())
  print(n)
  for _ in range(4 * n):
      i, j = map(int, input().split())
      assert 1 <= i <= j <= n, "un trozo va de la posición i a la j, con i <= j"
      a[i - 1:j] = a[i - 1:j][::-1]
      print(sum(a[x] > a[y] for x in range(n) for y in range(x + 1, n)))
      if a == sorted(a):
          break
  else:
      assert False, "más de 4n vueltas"
entrada: |
  6
  4 6 1 3 2 5
salida: |
  1 1
  1 2
  1 3
  1 4
  1 5
  1 6
  1 5
  2 6
  3 4
  4 6
  5 6
--- */
// Al dar la vuelta a un trozo de k números, las parejas que estaban en orden dejan de estarlo, y al revés: si tenía x inversiones pasa a tener k(k - 1)/2 - x. Dando la vuelta al
// primero, a los dos primeros, a los tres primeros… se averigua cuántos son mayores que cada número nuevo, y con eso se conoce la permutación. Después, cada número va a su sitio
// de una sola vuelta: en total, menos de 2n.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

ll da_la_vuelta(int i, int j) {
    cout << i << " " << j << endl;
    ll quedan;
    cin >> quedan;
    if (quedan == 0) exit(0);              // ya está en orden
    return quedan;
}

int main() {
    int n;
    cin >> n;
    vector<int> a;                         // cómo están ahora los que ya se conocen, comparados entre ellos
    ll total = 0, suyas = 0;               // inversiones: las de todos, y las que hay entre los i primeros
    for (int i = 1; i <= n; i++) {
        ll ahora = da_la_vuelta(1, i), parejas = (ll)i * (i - 1) / 2;
        if (i == 1) total = ahora;         // darle la vuelta a uno solo no cambia nada
        ll habia = (parejas - (ahora - total)) / 2;
        int puesto = i - (habia - suyas);  // habia - suyas: cuántos son mayores que el nuevo
        for (int& x : a) if (x >= puesto) x++;
        a.push_back(puesto);
        reverse(a.begin(), a.end());
        total = ahora, suyas = parejas - habia;
    }
    for (int i = 0; i < n; i++) {
        int j = find(a.begin(), a.end(), i + 1) - a.begin();
        if (j == i) continue;
        reverse(a.begin() + i, a.begin() + j + 1);
        da_la_vuelta(i + 1, j + 1);
    }
}

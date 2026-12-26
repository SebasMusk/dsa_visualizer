/* ---
titulo: La k-ésima mejor nota de dos listas
problema: https://cses.fi/problemset/task/3305
original: K-th Highest Score
tema: ordenar
nivel: 3
autor: ejemplo
vistas:
juez: |
  n, k, *notas = map(int, entrada.split())
  de = {"F": notas[:n], "S": notas[n:]}
  print(n, k)
  for _ in range(101):
      que, i = input().split()
      i = int(i)
      if que == "!":
          assert i == sorted(notas)[-k], "esa no es la nota que ocupa el puesto k"
          break
      assert que in de and 1 <= i <= n, "se pregunta con F o S y un puesto del 1 al n"
      print(de[que][i - 1])
  else:
      assert False, "más de 100 preguntas"
entrada: |
  6 7
  95 88 71 60 42 13
  99 90 85 54 30 21
salida: |
  F 4
  S 4
  F 6
  S 2
  F 5
  S 3
  F 4
  S 3
  ! 60
--- */
// Si entre los k mejores hay i de Finlandia, los otros k - i son de Suecia. Cuantos más se cojan de
// Finlandia peores son, y menos se piden a Suecia, así que el reparto se busca por mitades: unos 17 pasos,
// con dos preguntas en cada uno.
#include <bits/stdc++.h>
using namespace std;

int nota(char pais, int i) {
    cout << pais << " " << i << endl;
    int x;
    cin >> x;
    return x;
}

int main() {
    int n, k;
    cin >> n >> k;
    int lo = max(0, k - n), hi = min(k, n);     // cuántos entran de Finlandia
    while (lo < hi) {
        int m = (lo + hi) / 2;
        if (nota('F', m + 1) < nota('S', k - m)) hi = m;      // el siguiente de Finlandia es peor que el último de Suecia: con m basta
        else lo = m + 1;
    }
    int peor = INT_MAX;                         // el último que entra de cada país
    if (lo > 0) peor = min(peor, nota('F', lo));
    if (lo < k) peor = min(peor, nota('S', k - lo));
    cout << "! " << peor << endl;
}

/* ---
titulo: Adivinar un número con 30 preguntas
problema: https://cses.fi/problemset/task/3112
original: Hidden Integer
tema: ordenar
nivel: 1
autor: ejemplo
vistas:
juez: |
  x = int(entrada)
  for _ in range(31):
      que, y = input().split()
      if que == "!":
          assert int(y) == x, "no es el número escondido"
          break
      assert que == "?" and 1 <= int(y) <= 10**9, "se pregunta con ? y un número del 1 al mil millones"
      print("YES" if int(y) < x else "NO")
  else:
      assert False, "más de 30 preguntas"
entrada: |
  437000000
salida: |
  ? 500000000
  ? 250000000
  ? 375000000
  ? 437500000
  ? 406250000
  ? 421875000
  ? 429687500
  ? 433593750
  ? 435546875
  ? 436523438
  ? 437011719
  ? 436767579
  ? 436889649
  ? 436950684
  ? 436981202
  ? 436996461
  ? 437004090
  ? 437000276
  ? 436998369
  ? 436999323
  ? 436999800
  ? 437000038
  ? 436999919
  ? 436999979
  ? 437000009
  ? 436999994
  ? 437000002
  ? 436999998
  ? 437000000
  ? 436999999
  ! 437000000
--- */
// Cada pregunta parte por la mitad lo que queda, y con 30 se distinguen 2^30 números, que son más de mil millones. Es la búsqueda binaria de siempre, solo que en vez de mirar una
// lista se le pregunta a alguien. Ojo con endl: además de cambiar de línea vacía la salida, y si no se vacía, el juez no llega a leer la pregunta.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int lo = 1, hi = 1000000000;
    while (lo < hi) {
        int m = lo + (hi - lo) / 2;
        cout << "? " << m << endl;
        string r;
        cin >> r;
        if (r == "YES") lo = m + 1;        // es mayor que m
        else hi = m;
    }
    cout << "! " << lo << endl;
}

/* ---
titulo: Dos sillas seguidas del mismo color
problema: https://cses.fi/problemset/task/3273
original: Colored Chairs
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
juez: |
  n, sillas = entrada.split()
  n = int(n)
  print(n)
  for _ in range(21):
      que, i = input().split()
      i = int(i)
      assert que in ("?", "!") and 1 <= i <= n, "se dice ? o ! y una silla de la 1 a la n"
      if que == "!":
          assert sillas[i - 1] == sillas[i % n], "esa silla y la siguiente son de distinto color"
          break
      print(sillas[i - 1])
  else:
      assert False, "más de 20 preguntas"
entrada: |
  11
  RBRBRRBRBRB
salida: |
  ? 1
  ? 6
  ? 3
  ? 4
  ? 5
  ! 5
--- */
// Si los colores se fueran alternando, dos sillas a distancia par serían iguales y a distancia impar, distintas. La vuelta entera es impar y acaba en la misma silla, así que en
// algún sitio falla. Se busca por mitades, quedándose siempre con el trozo en el que la cuenta no cuadra.
#include <bits/stdc++.h>
using namespace std;

char color(int i) {
    cout << "? " << i << endl;
    char c;
    cin >> c;
    return c;
}

int main() {
    int n;
    cin >> n;
    int lo = 1, hi = n + 1;                // la silla n + 1 es otra vez la 1
    char c = color(1);                     // el color de la silla lo
    while (hi - lo > 1) {
        int m = (lo + hi) / 2;
        char d = color(m);
        bool alternan = (d == c) == ((m - lo) % 2 == 0);
        if (alternan) lo = m, c = d;       // hasta m cuadra: las dos iguales están después
        else hi = m;
    }
    cout << "! " << lo << endl;
}

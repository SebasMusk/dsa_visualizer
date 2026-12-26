/* ---
titulo: Descubrir una permutación con 10 preguntas
problema: https://cses.fi/problemset/task/3228
original: Permuted Binary Strings
tema: bits
nivel: 2
autor: ejemplo
vistas:
  a: lista  # 1d cuenta list
  r: texto  # str texto
juez: |
  n, *a = map(int, entrada.split())
  print(n)
  for _ in range(11):
      que, *x = input().split()
      if que == "!":
          assert list(map(int, x)) == a, "la permutación no es esa"
          break
      assert que == "?" and len(x) == 1 and len(x[0]) == n and set(x[0]) <= {"0", "1"}, "se pregunta con ? y n ceros y unos"
      print("".join(x[0][v - 1] for v in a))
  else:
      assert False, "más de 10 preguntas"
entrada: |
  7
  5 2 7 1 4 6 3
salida: |
  ? 0101010
  ? 0011001
  ? 0000111
  ! 5 2 7 1 4 6 3
--- */
// En la pregunta número j, cada posición lleva el bit j de su número. Así, lo que sale en el sitio i son,
// pregunta a pregunta, los bits del número que hay en a[i]. Con 10 bits se llega hasta 1023.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n);                           // los números se cuentan desde el 0, y al final se suma 1
    for (int j = 0; (n - 1) >> j > 0; j++) {
        cout << "? ";
        for (int v = 0; v < n; v++) cout << (v >> j & 1);
        cout << endl;
        string r;
        cin >> r;
        for (int i = 0; i < n; i++)
            if (r[i] == '1') a[i] += 1 << j;
    }
    cout << "!";
    for (int x : a) cout << " " << x + 1;
    cout << endl;
}

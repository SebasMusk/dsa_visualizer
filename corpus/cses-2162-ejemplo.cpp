/* ---
titulo: Josefo: uno sí y otro no
problema: https://cses.fi/problemset/task/2162
original: Josephus Problem I
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  circulo: cola  # 1d deque mengua
entrada: |
  7
salida: |
  2 4 6 1 5 3 7
--- */
// Una cola hace de círculo: el que se salva vuelve al final, y el siguiente se va.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    queue<int> circulo;
    for (int i = 1; i <= n; i++) circulo.push(i);
    while (!circulo.empty()) {
        circulo.push(circulo.front());
        circulo.pop();
        cout << circulo.front() << " ";
        circulo.pop();
    }
    cout << "\n";
}

/* ---
titulo: Recoger los números en orden, con cambios
problema: https://cses.fi/problemset/task/2217
original: Collecting Numbers II
tema: ordenar
nivel: 2
autor: ejemplo
vistas:
  num: lista  # 1d entre_si intercambia list
  donde: lista  # 1d list seguidos
  parejas: lista  # 1d crece set
entrada: |
  5 3
  4 2 1 5 3
  2 3
  1 5
  2 3
salida: |
  2
  3
  4
--- */
// Hace falta otra vuelta cada vez que x+1 está antes que x. Al cambiar dos de sitio, eso solo puede haber cambiado para
// ellos y sus vecinos de valor: se quitan esas parejas de la cuenta, se cambian, y se vuelven a contar.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m;
    cin >> n >> m;
    vector<int> num(n + 2), donde(n + 2);
    donde[n + 1] = n + 1;
    for (int i = 1; i <= n; i++) {
        cin >> num[i];
        donde[num[i]] = i;
    }
    int vueltas = 1;
    for (int x = 1; x < n; x++) vueltas += donde[x] > donde[x + 1];
    while (m--) {
        int a, b;
        cin >> a >> b;
        set<int> parejas;                       // las que empiezan en x: (x, x+1)
        for (int x : {num[a], num[b]}) {
            parejas.insert(x - 1);
            parejas.insert(x);
        }
        for (int x : parejas) vueltas -= donde[x] > donde[x + 1];
        swap(num[a], num[b]);
        donde[num[a]] = a;
        donde[num[b]] = b;
        for (int x : parejas) vueltas += donde[x] > donde[x + 1];
        cout << vueltas << "\n";
    }
}

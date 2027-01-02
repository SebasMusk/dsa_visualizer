/* ---
titulo: Que no baje nunca, subiendo o bajando lo justo
problema: https://cses.fi/problemset/task/2132
original: Increasing Array II
tema: estructuras
nivel: 3
autor: ejemplo
vistas:
  pq: prioridad  # 1d heap mengua
entrada: |
  6
  4 7 3 6 2 8
salida: |
  8
--- */
// Si el que llega es menor que el máximo de los de antes, hay que juntarlos, y cuesta lo que se llevan, se encuentren donde se encuentren. A partir de ahí cuenta como si los dos
// valieran lo que el pequeño: se saca el máximo y se mete otra vez el nuevo.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    priority_queue<int> pq;
    long long total = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        pq.push(x);
        if (pq.top() > x) {
            total += pq.top() - x;
            pq.pop();
            pq.push(x);
        }
    }
    cout << total << "\n";
}

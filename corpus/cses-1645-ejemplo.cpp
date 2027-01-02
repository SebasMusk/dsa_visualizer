/* ---
titulo: Menor más cercano: pila monótona
problema: https://cses.fi/problemset/task/1645
original: Nearest Smaller Values
tema: estructuras
nivel: 2
autor: ejemplo
vistas:
  a: barras  # 1d list
  res: lista  # 1d list
  st: pila  # 1d mengua stack
entrada: |
  8
  2 5 1 4 8 3 2 5
salida: |
  0 1 0 3 4 3 3 7
--- */
// Si delante de un número hay otro mayor o igual, ese ya no sirve a nadie más: se quita. En la pila quedan solo los que aún pueden ser respuesta, y arriba, el más cercano.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    vector<int> a(n + 1), res(n + 1);
    for (int i = 1; i <= n; i++) cin >> a[i];
    stack<int> st;
    for (int i = 1; i <= n; i++) {
        while (!st.empty() && a[st.top()] >= a[i]) st.pop();
        res[i] = st.empty() ? 0 : st.top();
        st.push(i);
    }
    for (int i = 1; i <= n; i++) cout << res[i] << " ";
    cout << "\n";
}

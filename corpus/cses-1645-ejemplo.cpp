/* ---
titulo: Menor más cercano: pila monótona
problema: https://cses.fi/problemset/task/1645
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

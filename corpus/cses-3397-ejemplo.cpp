/* ---
titulo: La permutación número k, y al revés
problema: https://cses.fi/problemset/task/3397
original: Permutation Order
tema: combinatoria
nivel: 2
autor: ejemplo
vistas:
  fact: lista  # 1d list no_enteros
  quedan: lista  # 1d identidad list
entrada: |
  2
  1 4 10
  2 4 2 3 4 1
salida: |
  2 3 4 1
  10
--- */
// Las que empiezan por el mismo número van juntas y son (n-1)!: al dividir k - 1 entre eso sale cuál es el
// primero de los que quedan. Con el resto, igual para el segundo. Al revés se multiplica.
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;
    long long fact[21] = {1};
    for (int i = 1; i <= 20; i++) fact[i] = fact[i - 1] * i;
    while (t--) {
        int que, n;
        cin >> que >> n;
        vector<int> quedan(n);
        iota(quedan.begin(), quedan.end(), 1);
        if (que == 1) {
            long long k;
            cin >> k;
            k--;
            for (int i = n - 1; i >= 0; i--) {
                int cual = k / fact[i];
                k %= fact[i];
                cout << quedan[cual] << " ";
                quedan.erase(quedan.begin() + cual);
            }
            cout << "\n";
        } else {
            long long k = 0;
            for (int i = n - 1; i >= 0; i--) {
                int x;
                cin >> x;
                auto cual = find(quedan.begin(), quedan.end(), x);
                k += (cual - quedan.begin()) * fact[i];
                quedan.erase(cual);
            }
            cout << k + 1 << "\n";
        }
    }
}

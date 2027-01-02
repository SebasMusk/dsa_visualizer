/* ---
titulo: Factorizar números enormes: rho de Pollard
tema: numeros
nivel: 3
autor: ejemplo
vistas:
  factores: lista  # 1d crece list ordena
entrada: |
  8051
salida: |
  83 97
--- */
// En la sucesión x → x² + c los restos módulo un factor de n empiezan a repetirse enseguida. La liebre y
// la tortuga dan con dos que coinciden, y el mcd de su diferencia con n saca el factor. Para saber cuándo
// parar, Miller-Rabin.
#include <bits/stdc++.h>
using namespace std;

typedef long long ll;

ll por(ll a, ll b, ll m) { return (__int128)a * b % m; }

ll potencia(ll a, ll b, ll m) {
    ll r = 1;
    for (a %= m; b > 0; b /= 2) {
        if (b % 2 == 1) r = por(r, a, m);
        a = por(a, a, m);
    }
    return r;
}

bool es_primo(ll n) {
    if (n < 4) return n > 1;
    ll d = n - 1;
    int s = 0;
    while (d % 2 == 0) {
        d /= 2;
        s++;
    }
    for (int a : {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37}) {
        if (a % n == 0) continue;
        ll x = potencia(a, d, n);
        bool pasa = x == 1 || x == n - 1;
        for (int i = 1; i < s && !pasa; i++) {
            x = por(x, x, n);
            pasa = x == n - 1;
        }
        if (!pasa) return false;
    }
    return true;
}

ll un_factor(ll n) {
    if (n % 2 == 0) return 2;
    for (ll c = 1;; c++) {                      // si con uno no sale, con el siguiente
        ll tortuga = 2, liebre = 2, d = 1;
        while (d == 1) {
            tortuga = (por(tortuga, tortuga, n) + c) % n;
            liebre = (por(liebre, liebre, n) + c) % n;
            liebre = (por(liebre, liebre, n) + c) % n;
            d = gcd(abs(tortuga - liebre), n);
        }
        if (d < n) return d;
    }
}

vector<ll> factores;

void parte(ll n) {
    if (n == 1) return;
    if (es_primo(n)) {
        factores.push_back(n);
        return;
    }
    ll d = un_factor(n);
    parte(d);
    parte(n / d);
}

int main() {
    ll n;
    cin >> n;
    parte(n);
    sort(factores.begin(), factores.end());
    for (ll p : factores) cout << p << " ";
    cout << "\n";
}

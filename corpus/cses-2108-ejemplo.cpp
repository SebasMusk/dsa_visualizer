/* ---
titulo: El trozo número k por orden alfabético
problema: https://cses.fi/problemset/task/2108
original: Substring Order I
tema: cadenas
nivel: 3
autor: ejemplo
vistas:
  s: texto  # str texto
  sa: lista  # 1d identidad list ordena
  clase: lista  # 1d list
  nueva: lista  # 1d list
  sitio: lista  # 1d list
  lcp: lista  # 1d list
entrada: |
  abaab
  8
salida: |
  b
--- */
// Con los sufijos ordenados, los trozos salen en orden: cada sufijo aporta sus principios, menos los que ya salieron con el anterior, que
// son los que comparten.
#include <bits/stdc++.h>
using namespace std;

vector<int> sufijos(const string& s) {          // en qué orden van los sufijos
    int n = s.size();
    vector<int> sa(n), clase(s.begin(), s.end()), nueva(n);
    iota(sa.begin(), sa.end(), 0);
    for (int k = 1;; k *= 2) {                  // ordenados por sus 2k primeras letras
        auto clave = [&](int i) { return make_pair(clase[i], i + k < n ? clase[i + k] : -1); };
        sort(sa.begin(), sa.end(), [&](int a, int b) { return clave(a) < clave(b); });
        nueva[sa[0]] = 0;
        for (int i = 1; i < n; i++) nueva[sa[i]] = nueva[sa[i - 1]] + (clave(sa[i - 1]) < clave(sa[i]));
        clase = nueva;
        if (clase[sa[n - 1]] == n - 1) return sa;
    }
}

int main() {
    string s;
    long long k;
    cin >> s >> k;
    int n = s.size();
    vector<int> sa = sufijos(s), sitio(n), lcp(n);      // lcp[i]: cuántas letras comparten sa[i - 1] y sa[i]
    for (int i = 0; i < n; i++) sitio[sa[i]] = i;
    for (int i = 0, k = 0; i < n; i++) {        // Kasai: al quitar la primera letra se pierde como mucho una
        if (!sitio[i]) {
            k = 0;
            continue;
        }
        int j = sa[sitio[i] - 1];
        while (max(i, j) + k < n && s[i + k] == s[j + k]) k++;
        lcp[sitio[i]] = k;
        if (k) k--;
    }
    for (int i = 0; i < n; i++) {
        int nuevos = n - sa[i] - lcp[i];
        if (k <= nuevos) {
            cout << s.substr(sa[i], lcp[i] + k) << "\n";
            break;
        }
        k -= nuevos;
    }
}

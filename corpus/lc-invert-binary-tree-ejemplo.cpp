/* ---
titulo: Dar la vuelta a un árbol, en una clase
problema: https://leetcode.com/problems/invert-binary-tree/
original: Invert Binary Tree
tema: arboles
nivel: 1
autor: ejemplo
vistas:
entrada: |
  root = [5, 2, 8, 1, 4, 7]
salida: |
  [5,8,2,null,7,4,1]
--- */
// En cada nodo se cambian de lado los dos hijos, cada uno ya dado la vuelta. De un árbol vacío no hay nada
// que girar.
#include <bits/stdc++.h>
using namespace std;

class Solution {
public:
    TreeNode* invertTree(TreeNode* root) {
        if (!root) return nullptr;
        TreeNode* izq = invertTree(root->left);
        TreeNode* der = invertTree(root->right);
        root->left = der;
        root->right = izq;
        return root;
    }
};

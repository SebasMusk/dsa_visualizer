"""---
titulo: Dos que suman lo que piden, en una clase
problema: https://leetcode.com/problems/two-sum/
original: Two Sum
tema: estructuras
nivel: 1
autor: ejemplo
vistas:
  nums: lista  # 1d fija list
  sitio: mapa  # map mapa
entrada: |
  nums = [3, 8, 5, 1, 9], target = 6
salida: |
  [2,3]
---"""
# Un diccionario guarda por qué sitios se ha pasado. De cada número se mira si ya ha salido el que le falta para llegar.
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        sitio = {}
        for i, x in enumerate(nums):
            falta = target - x
            if falta in sitio:
                return [sitio[falta], i]
            sitio[x] = i
        return []

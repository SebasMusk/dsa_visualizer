"""Trazador de C++. Ver cpp/instrumentar.py (qué se inserta), cpp/viz.hpp (qué hace) y cpp/motor.py (cómo se usa)."""
from .instrumentar import ErrorDeCompilacion, Instrumentador
from .errores import explica
from .motor import Motor, falta, motor

__all__ = ["ErrorDeCompilacion", "Instrumentador", "Motor", "explica", "falta", "motor"]

"""Una parte de las pruebas, para pasarlas en varias máquinas a la vez: python3 -m tests.parte 2 3 es la segunda de tres.

Se reparten una a una, así que las nuevas entran solas. Con «lista» detrás, solo dice cuáles son.
"""
import sys
import unittest
from typing import Iterator, List


def una_a_una(pruebas: unittest.TestSuite) -> Iterator[unittest.TestCase]:
    for p in pruebas:
        if isinstance(p, unittest.TestSuite):
            yield from una_a_una(p)
        else:
            yield p


def parte(cual: int, cuantas: int) -> List[unittest.TestCase]:
    todas = list(una_a_una(unittest.defaultTestLoader.discover("tests", top_level_dir=".")))
    return todas[cual - 1::cuantas]


if __name__ == "__main__":
    suyas = parte(int(sys.argv[1]), int(sys.argv[2]))
    if sys.argv[3:] == ["lista"]:
        print("\n".join(p.id() for p in suyas))
    else:
        sys.exit(not unittest.TextTestRunner().run(unittest.TestSuite(suyas)).wasSuccessful())

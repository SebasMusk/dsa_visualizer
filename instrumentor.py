"""
instrumentor.py — Automatic code instrumentation for the Python visualizer

Uses Python's sys.settrace (same mechanism as pdb / coverage.py) to capture
variable state at every line where tracked variables change value.

Safety model:
  - Restricted builtins (no file I/O, no network, no subprocess)
  - Whitelisted imports (see _SAFE_MODULES); `sys` and `io` are fakes
  - Per-run FakeSys: stdin comes from the user's test input, stdout/stderr
    are captured in memory
  - Timeout enforced from inside the trace hook (the runaway code really
    stops), plus a daemon-thread join as a last resort
"""
from __future__ import annotations

import __future__ as _future
import ast
import bisect as _bisect
import builtins as _builtins
import collections as _collections
import copy as _copy
import ctypes
import dataclasses as _dataclasses
import decimal as _decimal
import fractions as _fractions
import functools as _functools
import heapq as _heapq
import io
import itertools as _itertools
import math as _math
import operator as _operator
import random as _random
import statistics as _statistics
import string as _string
import sys
import threading
import time
import types
import typing as _typing
import weakref
from collections import deque
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Set, Tuple

import leetcode
from tracker import StateTracker
from vistas import recorte


# ──────────────────────────────────────────────────────────────────────────────
# Safe execution environment
# ──────────────────────────────────────────────────────────────────────────────

_ALLOWED_BUILTINS = {
    'abs', 'all', 'any', 'bin', 'bool', 'bytearray', 'bytes', 'callable',
    'chr', 'classmethod', 'complex', 'dict', 'divmod', 'enumerate', 'filter',
    'float', 'format', 'frozenset', 'getattr', 'hasattr', 'hash', 'hex', 'id',
    'int', 'isinstance', 'issubclass', 'iter', 'len', 'list', 'map',
    'max', 'min', 'next', 'object', 'oct', 'ord', 'pow',
    'property', 'range', 'repr', 'reversed', 'round', 'set', 'setattr',
    'slice', 'sorted', 'staticmethod', 'str', 'sum', 'super', 'tuple',
    'type', 'vars', 'zip',
    'ArithmeticError', 'AssertionError', 'AttributeError', 'BaseException',
    'EOFError', 'Exception', 'IndexError', 'KeyError', 'LookupError',
    'NameError', 'NotImplementedError', 'OverflowError', 'RecursionError',
    'RuntimeError', 'StopIteration', 'SystemExit', 'TypeError',
    'ValueError', 'ZeroDivisionError',
    'True', 'False', 'None', 'NotImplemented', 'Ellipsis',
}

# Only in-memory streams: the real `io` module exposes io.open / io.FileIO.
_SAFE_IO = types.SimpleNamespace(StringIO=io.StringIO, BytesIO=io.BytesIO)

# Real modules that are safe to hand out. `sys` and `io` are added per run.
_SAFE_MODULES: Dict[str, Any] = {
    'math':        _math,
    'collections': _collections,
    'heapq':       _heapq,
    'itertools':   _itertools,
    'functools':   _functools,
    'bisect':      _bisect,
    'random':      _random,
    'string':      _string,
    'operator':    _operator,
    'copy':        _copy,
    'typing':      _typing,
    'dataclasses': _dataclasses,
    'fractions':   _fractions,
    'decimal':     _decimal,
    'statistics':  _statistics,
}

_MAX_OUTPUT_CHARS = 1_000_000

# On a busy computer, seconds that a program can go on past its limit, if it has hardly been able to work.
_EXTRA = 2.0

# Highest recursion limit user code may request via sys.setrecursionlimit().
_MAX_RECURSION_LIMIT = 200_000
# Snapshots keep at most this many items per container (the renderer never shows
# more than 50 cells / 20 graph nodes) and this much nesting. Real sizes go to
# metadata['__sizes__'].
_SNAP_MAX_ITEMS = 300
_SNAP_MAX_INNER = 64
_SNAP_MAX_DEPTH = 20
# Turns shown of a loop that is too long to show whole. Fewer if it is inside another one: filling a table of 505 x 505 is soon understood.
VUELTAS = 24
# Nobody goes one by one through more turns than these, even if there is room for them.
TOO_MANY_TURNS = 200


def turns_for(depth: int) -> int:
    return VUELTAS // min(max(depth, 1), 3)


# Stack sizes tried (in order) for the thread that runs user code. Deep Python
# recursion needs a big C stack; the first size the OS accepts is used.
_THREAD_STACK_SIZES = (256 * 1024 * 1024, 128 * 1024 * 1024, 64 * 1024 * 1024)
# The size is a setting of the whole process. A program and its judge start at the same time (see charla.py): without this, one of them
# could put back the size of the other, and every thread from then on would take 256 MB.
_STACK_LOCK = threading.Lock()


class _RecursionLimit:
    """Another setting of the whole process, that programs change. It goes back to what it was when the last one of those running ends: if the judge is done
    first, the program may still be deep down."""
    lock, running, before = threading.Lock(), 0, 0

    def __enter__(self) -> None:
        with self.lock:
            if not _RecursionLimit.running:
                _RecursionLimit.before = sys.getrecursionlimit()
            _RecursionLimit.running += 1

    def __exit__(self, *_: Any) -> None:
        with self.lock:
            _RecursionLimit.running -= 1
            if not _RecursionLimit.running:
                sys.setrecursionlimit(_RecursionLimit.before)


class _CappedStringIO(io.StringIO):
    """StringIO that stops accepting text after `cap` characters."""

    def __init__(self, cap: int = _MAX_OUTPUT_CHARS) -> None:
        super().__init__()
        self.cap, self.overflowed = cap, False

    def write(self, s: str) -> int:
        if self.overflowed:
            return len(s)
        if self.tell() + len(s) > self.cap:
            self.overflowed = True
            super().write(s[: max(0, self.cap - self.tell())])
            super().write("\n… [salida truncada]\n")
            return len(s)
        return super().write(s)


class _FakeStdin(io.StringIO):
    """stdin backed by the test input; .buffer gives the same data as bytes."""
    short, last = 0, None

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.buffer = io.BytesIO(text.encode())

    def unread(self) -> str:
        """What the program has left there. Some read from one and some from the other: whatever got further."""
        try:
            a, b = self.read(), self.buffer.read().decode(errors='replace')
        except ValueError:                      # closed by the program
            return ''
        return a if len(a) < len(b) else b


class _WatchedStdin(_FakeStdin):
    """The same for the traced run. `short` is the first line of the program in which readline() had nothing left to give, and `last`, which line
    of the input was read last, what it says and in which line of the program."""

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.buffer, self.seen = _WatchedBytes(text.encode()), 0
        self.buffer.owner = self

    def readline(self, *a: Any) -> str:
        line = super().readline(*a)
        if line:
            _note(self, line)
        return line or _nothing_left(self, '')

    def __next__(self) -> str:                  # for line in sys.stdin: the end is the end
        line = super().readline()
        if not line:
            raise StopIteration
        return line


class _WatchedBytes(io.BytesIO):
    owner: Any = None

    def readline(self, *a: Any) -> bytes:
        line = super().readline(*a)
        if line:
            _note(self.owner, line)
        return line or _nothing_left(self.owner, b'')

    def __next__(self) -> bytes:
        line = super().readline()
        if not line:
            raise StopIteration
        return line


def _note(stdin: _WatchedStdin, line: Any) -> None:
    stdin.seen += 1
    f = sys._getframe(2)
    f = f if f.f_code.co_filename == CodeInstrumentor._FILENAME else f.f_back      # input() is ours, and it is its caller that matters
    stdin.last = stdin.seen, line, f.f_lineno if f else 0


def _nothing_left(stdin: _WatchedStdin, empty: Any) -> Any:
    caller = sys._getframe(2)                   # input() is ours, and there it already is an EOFError
    if not stdin.short and caller.f_code.co_filename == CodeInstrumentor._FILENAME:
        stdin.short = caller.f_lineno
    return empty


class FakeSys:
    """Minimal stand-in for the `sys` module inside the sandbox."""

    def __init__(self, stdin_text: str = "", cap: int = _MAX_OUTPUT_CHARS) -> None:
        self.stdin  = _FakeStdin(stdin_text)
        self.stdout = _CappedStringIO(cap)
        self.stderr = _CappedStringIO()
        self.maxsize = sys.maxsize
        self.version_info = sys.version_info
        self.float_info = sys.float_info
        self.argv: List[str] = ['main.py']
        self._deepest = _MAX_RECURSION_LIMIT

    def setrecursionlimit(self, limit: int) -> None:
        """Real limit, capped at _MAX_RECURSION_LIMIT, or lower if run_plain() was
        told so. The instrumentor restores the original limit when the run ends
        (success, error or timeout)."""
        sys.setrecursionlimit(min(limit, self._deepest))

    def getrecursionlimit(self) -> int:
        return sys.getrecursionlimit()

    def set_int_max_str_digits(self, _n: int) -> None:  # no-op
        pass

    def exit(self, code: Any = None) -> None:
        raise SystemExit(code)

    def flush(self) -> None:                            # no-op
        pass


def _make_input(fake_sys: FakeSys) -> Callable[..., str]:
    def input(prompt: Any = "") -> str:         # with their real names, which is what an error message says
        if prompt:
            fake_sys.stdout.write(str(prompt))
        fake_sys.stdout.flush()                 # como el de verdad
        line = fake_sys.stdin.readline()
        if line == "":
            raise EOFError("EOF when reading a line")
        return line.removesuffix("\n").removesuffix("\r")
    input.__qualname__ = 'input'
    return input


def _make_print(fake_sys: FakeSys) -> Callable[..., None]:
    def print(*args: Any, sep: Optional[str] = " ", end: Optional[str] = "\n",
              file: Any = None, flush: bool = False) -> None:
        target = fake_sys.stdout if file is None else file
        sep = " " if sep is None else sep
        end = "\n" if end is None else end
        target.write(sep.join(str(a) for a in args) + end)
        if flush:
            target.flush()
    print.__qualname__ = 'print'
    return print


def _make_safe_globals(fake_sys: FakeSys) -> Dict[str, Any]:
    modules = {**_SAFE_MODULES, 'sys': fake_sys, 'io': _SAFE_IO}

    def _restricted_import(name, globals=None, locals=None, fromlist=(), level=0):
        base = name.split('.')[0]
        if base == '__future__':
            return _future
        if base in modules:
            return modules[base]
        raise ImportError(
            f"'{name}' está bloqueado en el sandbox. "
            f"Permitidos: {', '.join(sorted(modules))}."
        )

    safe_bi = {k: getattr(_builtins, k)
               for k in _ALLOWED_BUILTINS if hasattr(_builtins, k)}
    safe_bi['__import__']      = _restricted_import
    safe_bi['__build_class__'] = _builtins.__build_class__
    safe_bi['input']           = _make_input(fake_sys)
    safe_bi['print']           = _make_print(fake_sys)
    safe_bi['exit']            = fake_sys.exit
    safe_bi['quit']            = fake_sys.exit

    safe_dict: Dict[str, Any] = {'__builtins__': safe_bi, **modules}
    safe_dict['__name__'] = '__main__'
    return safe_dict


_OPERATORS = {f'__{r}{o}__' for o in ('add', 'sub', 'mul', 'matmul', 'truediv', 'floordiv', 'mod', 'pow', 'and', 'or', 'xor', 'neg') for r in ('', 'r', 'i')}
_COMPARES = {'__lt__', '__le__', '__gt__', '__ge__', '__eq__', '__ne__', '__hash__', '__repr__', '__str__', '__bool__'}


def _quiet_methods(tree: ast.AST) -> Set[int]:
    """The lines of the methods that nobody wants to step into: the < that heapq or sorted call all the time, and a + or a [] that is only a sum.
    The product of two matrices, with its loops, is another story."""
    return {(f.decorator_list or [f])[0].lineno for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and (
        f.name in _COMPARES or f.name in {*_OPERATORS, '__len__', '__getitem__', '__setitem__', '__contains__'} and not any(isinstance(n, (ast.For, ast.While, ast.comprehension)) for n in ast.walk(f)))}


class _Again(BaseException):
    """The objects of a class turned out to be nodes: the whole program has to be drawn like that."""


class _Clock:
    """How long a program has left. What counts is how much it works: on a busy computer the clock on the wall runs and the program hardly does,
    so it gets what it is owed, up to `extra` seconds more."""

    def __init__(self, limit: float, extra: float) -> None:
        self.limit, self.extra, self._began, self._cpu = limit, extra, time.perf_counter(), time.process_time()

    def left(self) -> float:
        gone, used = time.perf_counter() - self._began, time.process_time() - self._cpu
        return self.limit - gone if used > .75 * self.limit else min(self.limit - used, self.limit + self.extra - gone)


class _Timeout(BaseException):
    """Raised from the trace hook; BaseException so `except Exception` can't eat it."""


# ──────────────────────────────────────────────────────────────────────────────
# Type helpers
# ──────────────────────────────────────────────────────────────────────────────

def _normalise(value: Any) -> Any:
    """Convert set/deque → list so the visualizer can render them."""
    if isinstance(value, (set, frozenset)):
        try:
            if len(value) > _SNAP_MAX_ITEMS:
                return _heapq.nsmallest(_SNAP_MAX_ITEMS, value)
            return sorted(value)
        except TypeError:
            return list(_itertools.islice(value, _SNAP_MAX_ITEMS))
    if isinstance(value, deque):
        return list(_itertools.islice(value, _SNAP_MAX_ITEMS))
    return value


def _is_dict_graph(v: Any) -> bool:
    """{u: {v: weight}} where every v is also a u."""
    return isinstance(v, dict) and len(v) > 1 and all(isinstance(x, dict) for x in v.values()) and any(v.values()) \
        and all(k in v and isinstance(w, (int, float, str)) for x in v.values() for k, w in x.items())


def _is_dict_tree(v: Any) -> bool:
    """A trie made of nested dicts: at least three levels."""
    return isinstance(v, dict) and any(isinstance(x, dict) and any(isinstance(y, dict) for y in x.values()) for x in v.values())


def _is_weighted_adj(rows: Any) -> bool:
    """Every row is a list and every entry a 2-tuple (neighbour, weight). It runs at every step: it stops at the first
    entry that is something else, and only looks at the rows that a snapshot keeps."""
    some = False
    for r in _itertools.islice(rows, _SNAP_MAX_ITEMS):
        if not isinstance(r, list):
            return False
        for e in r:
            if not (isinstance(e, tuple) and len(e) == 2):
                return False
            some = True
    return some


_ATOMIC = (int, float, complex, bool, str, bytes, type(None))
_CONTAINER = (list, tuple, dict, set, frozenset, deque)


# ── Objects of the user's own classes ─────────────────────────────────────────
# A DSU or a Graph is shown field by field (dsu.parent, dsu.size). An object that links to
# others (a list node, a tree node) is shown as a node, and whoever holds it, as a pointer.

_LINK_NAMES = {'next', 'nxt', 'sig', 'siguiente', 'prev', 'ant', 'anterior', 'left', 'right', 'l', 'r', 'lc', 'rc',
               'izq', 'der', 'child', 'children', 'hijo', 'hijos', 'ch', 'parent', 'padre', 'link', 'fail', 'up', 'down',
               'random', 'nodes', 'nexts', 'trans'}
_MAX_NODES = 200


def _is_user_object(v: Any) -> bool:
    c = type(v)
    return c.__module__ == '__main__' and not isinstance(v, (type, types.FunctionType, BaseException, *_CONTAINER, *_ATOMIC)) \
        and (hasattr(v, '__dict__') or hasattr(c, '__slots__'))


def _holds(x: Any, c: type) -> bool:
    """Is x another object of that class, or a container with some in it? Also in pairs, neighbours.append((node, weight)), and as keys, {node: weight}."""
    if type(x) is c:
        return True
    if not isinstance(x, _CONTAINER):
        return False
    some = list(_itertools.islice(x.items() if isinstance(x, dict) else x, 3))
    return any(type(y) is c or isinstance(y, tuple) and any(type(z) is c for z in y) for y in some)


def _fields(obj: Any) -> Iterator[Tuple[str, Any]]:
    d = getattr(obj, '__dict__', None)
    if d is not None:
        yield from list(d.items())
    for c in type(obj).__mro__:
        for k in getattr(c, '__slots__', ()) if not isinstance(getattr(c, '__slots__', ()), str) else (c.__slots__,):
            if k not in ('__dict__', '__weakref__') and hasattr(obj, k):
                yield k, getattr(obj, k)


def _untouched(obj: Any, prev: Any) -> bool:
    """Does an object still hold the numbers, texts and short lists that its copy shows? Only True when it is sure, and without copying it again:
    a segment tree made of objects has hundreds of them, and one step changes one."""
    d = getattr(obj, '__dict__', None)
    if type(d) is not dict or type(prev) is not dict or len(d) != len(prev):
        return False
    for k, x in d.items():
        p = prev.get(k, _MARK)
        if type(x) is not type(p) or x != p or not isinstance(x, _ATOMIC) and not (type(x) is list and all(isinstance(y, _ATOMIC) for y in x)):
            return False
    return True


def _is_call(frame) -> bool:
    """Not the module, a <lambda>, a <genexpr> or the body of a class, which also runs in a frame of its own."""
    return not frame.f_code.co_name.startswith('<') and bool(frame.f_code.co_flags & 0x1)       # CO_OPTIMIZED: only functions are


def _only_numbers(v: Optional[ast.AST]) -> bool:
    """[0], [-1] * n, [0 for _ in range(n)], list(range(n)): positions, not other objects. Nor are the rows of [[] for _ in range(n)]."""
    if isinstance(v, ast.BinOp):                # [INF] * n: the same thing n times is not n objects; [None] * 26, room for them
        times = isinstance(v.op, ast.Mult) and any(isinstance(x, ast.List) and x.elts and not any(isinstance(y, ast.Constant) and y.value is None for y in x.elts) for x in (v.left, v.right))
        return times or _only_numbers(v.left) or _only_numbers(v.right)
    if isinstance(v, ast.Call):
        return ast.unparse(v).startswith(('list(range(', 'array('))
    items = v.elts if isinstance(v, ast.List) else [v.elt] if isinstance(v, ast.ListComp) else []
    number = lambda x: isinstance(x, ast.Constant) and x.value is not None or isinstance(x, ast.UnaryOp) and number(x.operand)      # noqa: E731
    rows = lambda x: isinstance(x, (ast.List, ast.ListComp, ast.Dict, ast.DictComp)) or isinstance(x, ast.BinOp) and (rows(x.left) or rows(x.right))      # noqa: E731
    return bool(items) and (all(map(number, items)) or all(map(rows, items)))


def _one_by_one(target: ast.AST, value: Optional[ast.AST]) -> List[Tuple[ast.AST, Optional[ast.AST]]]:
    """self.a, b = x, y → (self.a, x), (b, y)"""
    if not isinstance(target, ast.Tuple):
        return [(target, value)]
    pairs = isinstance(value, ast.Tuple) and len(value.elts) == len(target.elts)
    return list(zip(target.elts, value.elts if pairs else [value] * len(target.elts)))


def _node_classes(tree: Optional[ast.AST]) -> Set[str]:
    """Classes whose objects link to other objects: self.next = None, children = {}… Not when a link is a number
    (self.link = -1): then they live in a list, and their links are positions in it."""
    res, by_position = set(), set()
    for c in ast.walk(tree) if tree is not None else ():
        if not isinstance(c, ast.ClassDef):
            continue
        for n in ast.walk(c):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
            for t, v in [q for g in targets for q in _one_by_one(g, n.value)]:
                own = isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == 'self'
                name = t.attr if own else t.id if isinstance(t, ast.Name) and n in c.body else ''
                empty = v is None or isinstance(v, ast.Constant) and v.value is None or isinstance(v, (ast.Dict, ast.List, ast.ListComp, ast.Name, ast.Tuple, ast.Call, ast.BinOp))
                if name.lower() in _LINK_NAMES and empty and not _only_numbers(v) and not (name.lower() in ('parent', 'padre') and isinstance(v, (ast.ListComp, ast.List, ast.Call, ast.BinOp))):
                    res.add(c.name)
                number = v.operand if isinstance(v, ast.UnaryOp) else v
                if own and name.lower() in _LINK_NAMES and isinstance(number, ast.Constant) and type(number.value) is int:
                    by_position.add(c.name)
    return res - by_position


class _Ref:
    """A variable that points to a node."""
    __slots__ = ('obj',)

    def __init__(self, obj: Any) -> None:
        self.obj = obj


def _cap(v: Any, depth: int) -> int:
    """Items kept of a container. Big matrices are cut on both sides."""
    if depth == 0 and not (isinstance(v, list) and len(v) > _SNAP_MAX_INNER and isinstance(v[0], list) and len(v[0]) > _SNAP_MAX_INNER):
        return _SNAP_MAX_ITEMS
    return _SNAP_MAX_INNER


def _view(v: Any) -> Any:
    """Cheap truncation of a plain list or dict, comparable with its copy in a snapshot."""
    rows = isinstance(v, (list, tuple)) and v or isinstance(v, dict) and v.values() or ()
    if any(isinstance(x, (list, tuple)) and len(x) > _SNAP_MAX_INNER for x in _itertools.islice(rows, _SNAP_MAX_ITEMS)):
        cut = lambda x: x[:_SNAP_MAX_INNER] if isinstance(x, (list, tuple)) else x      # noqa: E731
        if isinstance(v, dict):
            return {k: cut(x) for k, x in _itertools.islice(v.items(), _cap(v, 0))}
        return type(v)(cut(x) for x in v[:_cap(v, 0)])
    if isinstance(v, (list, tuple)):
        return v if len(v) <= _SNAP_MAX_ITEMS else v[:_SNAP_MAX_ITEMS]
    return v if len(v) <= _SNAP_MAX_ITEMS else dict(_itertools.islice(v.items(), _SNAP_MAX_ITEMS))


def _big_size(value: Any) -> Optional[int]:
    if isinstance(value, (list, tuple, dict, set, frozenset, deque)) and len(value) > _SNAP_MAX_ITEMS:
        return len(value)
    return None


class InOrder(dict):
    """Copy of an OrderedDict: two with the same things in another order are not the same."""

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, dict) and list(self.items()) == list(other.items())

    def __ne__(self, other: Any) -> bool:
        return not self == other

    __hash__ = None  # type: ignore[assignment]


def tipo_de(value: Any) -> Optional[str]:
    """Python-side type hint for the renderer (lost once values become JSON)."""
    if isinstance(value, _Ref):
        return 'ptr'
    if isinstance(value, dict):
        return 'weighted_adj' if _is_weighted_adj(value.values()) or _is_dict_graph(value) else 'map'
    if isinstance(value, list) and value and all(_is_user_object(x) for x in value):
        return 'structs'
    if isinstance(value, deque):
        return 'deque'
    if isinstance(value, (set, frozenset)):
        return 'set'
    if isinstance(value, tuple):
        return 'tuple'
    if isinstance(value, list) and _is_weighted_adj(value):
        return 'weighted_adj'
    if isinstance(value, list) and value and all(isinstance(x, tuple) for x in value):
        return 'tuple_list'
    if isinstance(value, list) and value:
        return 'list'
    if isinstance(value, str):
        return 'str'
    return None


_CALL_TEXT_MAX = 40


def _clip(text: str, n: int = _CALL_TEXT_MAX) -> str:
    return text if len(text) <= n else text[:n - 1] + '…'


def big_int(v: int) -> str:
    """'123456…654321 (5001 cifras)'. str() takes long with a huge number, and Python itself refuses to write more than 4300 digits."""
    size = abs(v)
    log = _math.log10(size)
    n = int(log)
    head = int(10 ** (log - n + 5) + 1e-6)
    if abs(log - round(log)) < 1e-9:               # 1000…000 or 999…999: the logarithm cannot tell
        n = round(log)
        head = 10 ** 5 if size >= 10 ** n else 999999
        n -= size < 10 ** n
    return f"{'-' if v < 0 else ''}{head}…{size % 10 ** 6:06d} ({n + 1} cifras)"


def is_big(v: Any) -> bool:
    return isinstance(v, int) and v.bit_length() > 330          # more than 100 digits


_WALKERS = tuple(type(iter(x)) for x in ([], (), {}, set()))


def _comes_next(it: Any) -> Optional[str]:
    """'→ 3': what iter(row) is about to give, found without moving it. '→ fin' when there is nothing left."""
    if not isinstance(it, _WALKERS) or _operator.length_hint(it) > _SNAP_MAX_ITEMS:
        return None
    try:
        what = it.__reduce__()                     # (iter, (row,), 2), or (iter, ([what is left],))
        row, k = what[1][0], what[2] if len(what) > 2 else 0
        return '→ ' + _short(row[k]) if k < len(row) else '→ fin'
    except Exception:                              # the set changed while it was being walked
        return None


def _short(value: Any, room: int = 14) -> str:
    """Compact repr for call traces: '[2, 1]', and never a big structure ('list[30]')."""
    if is_big(value):
        return big_int(value)
    if value is None or isinstance(value, (bool, int, float, complex)):
        return _clip(repr(value), 20)
    if isinstance(value, str):
        return _clip(repr(value), 20)
    if isinstance(value, _CONTAINER):
        if len(value) <= 12 and type(value) in (list, tuple, dict, set) and all(isinstance(x, _ATOMIC) and not is_big(x) for x in value) \
                and (not isinstance(value, dict) or all(isinstance(x, _ATOMIC) and not is_big(x) for x in value.values())):
            text = repr(value)
            if len(text) <= room:
                return text
        return f"{type(value).__name__}[{len(value)}]"
    return type(value).__name__


_MARK = '\1'


def _key(name: str, value: Any) -> str:
    """The name of a structure carries a mark, because a function may have a number with that same name (see traza.nombra)."""
    return name + _MARK if isinstance(value, _CONTAINER) and not isinstance(value, tuple) else name


def _tests_of(tree: ast.AST) -> Dict[int, Tuple[int, int, int]]:
    """Every line of an `if` or `while` condition → (its first line, first and last line of the body)."""
    found = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.If, ast.While)) and not isinstance(n.test, ast.Constant) and n.body[0].lineno > n.test.end_lineno:      # `if x: y` on one line gives no clue
            info = (n.lineno, n.body[0].lineno, n.body[-1].end_lineno)
            found.update({line: info for line in range(n.lineno, n.test.end_lineno + 1)})
    return found


def _loops_of(tree: ast.AST) -> Dict[int, Tuple[int, int, bool]]:
    """Line of every `for x in xs` → (first and last line of its body, is there anything to see in x?)."""
    counts = lambda it: isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == 'range'      # noqa: E731
    return {n.lineno: (n.body[0].lineno, n.body[-1].end_lineno, any(isinstance(x, ast.Name) and not x.id.startswith('_') for x in ast.walk(n.target)))
            for n in ast.walk(tree) if isinstance(n, ast.For) and not counts(n.iter)}


class _Span:
    """A loop of the program: its lines, and the one that runs once per turn. `checks`: it runs once more, to see that there are none left.
    `key` tells it from the others, also in the copies that the snapshots keep."""
    __slots__ = ('first', 'last', 'turn', 'inner', 'checks', 'key')

    def __init__(self, first: int, last: float, turn: int, inner: int = 0, checks: bool = True) -> None:
        self.first, self.last, self.turn, self.inner, self.checks, self.key = first, last, turn, inner, checks, (first, turn, id(self))


class _Loop:
    """A loop that is running: in which frame, how many turns have started, the highest count among it and those around it, and which
    one it is of all that the program has entered."""
    __slots__ = ('fid', 'span', 'turns', 'most', 'number')

    def __init__(self, fid: int, span: _Span, number: int) -> None:
        self.fid, self.span, self.turns, self.most, self.number = fid, span, 0, 1, number


def _spans_of(tree: ast.AST) -> Tuple[Dict[int, _Span], Dict[int, _Span], Dict[int, _Span]]:
    """The loops, by the line that runs once per turn: the one of the `for` or the `while`; with `while True`, which Python 3.9 does not
    look at again, also the first one of its body; and of a comprehension, the one of its element."""
    loops: Dict[int, _Span] = {}
    forever: Dict[int, _Span] = {}
    comps: Dict[int, _Span] = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.For, ast.While)):
            one_line = n.body[0].lineno == n.lineno
            span = loops[n.lineno] = _Span(n.lineno, n.body[-1].end_lineno, n.lineno,
                                           checks=not (isinstance(n, ast.While) and one_line and (3, 10) <= sys.version_info[:2] <= (3, 13)))
            if isinstance(n, ast.While) and isinstance(n.test, ast.Constant) and not one_line:
                span.checks = False
                forever[n.body[0].lineno] = span
                span.inner = n.body[0].end_lineno if len(n.body) > 1 else 0
        elif isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp)):
            line = (n.key if isinstance(n, ast.DictComp) else n.elt).lineno
            comps.setdefault(line, _Span(n.lineno, n.end_lineno, line, checks=False))
    return loops, forever, comps


def _subscripts_of(tree: ast.AST) -> Dict[int, List[Tuple[ast.AST, str]]]:
    """Of every line, the positions of lists that it goes to: (the list, the text of the position)."""
    res: Dict[int, List[Tuple[ast.AST, str]]] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.value, (ast.Name, ast.Attribute)) and not isinstance(n.slice, (ast.Slice, ast.Constant)):
            res.setdefault(n.lineno, []).append((n.value, ast.unparse(n.slice)))
    return res


def _nicknames(tree: ast.AST) -> Dict[int, Dict[str, Set[str]]]:
    """Of every function (by its first line; 0 is the program), the variables that only give another name to something that already has one, and which
    could it be: `f = up if x > 0 else down`, `for d in (red, blue)`. Not `old = new` if `new = []` comes later: they are the same for a moment, and
    then no longer."""
    def options(v: Optional[ast.AST]) -> Set[str]:
        if isinstance(v, (ast.Name, ast.Attribute)):
            return {ast.unparse(v)}
        if isinstance(v, ast.IfExp):
            parts = [options(v.body), options(v.orelse)]
        elif isinstance(v, ast.Subscript) and isinstance(v.value, (ast.Tuple, ast.List)):      # (down, up)[x > 0]
            parts = [options(x) for x in v.value.elts]
        else:
            return set()
        return set().union(*parts) if all(parts) else set()

    res: Dict[int, Dict[str, Set[str]]] = {}
    functions = [f for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for scope in [tree, *functions]:
        given: Dict[str, List[Optional[ast.AST]]] = {}

        def gives(target: ast.AST, value: Optional[ast.AST]) -> None:
            if isinstance(target, ast.Name):
                given.setdefault(target.id, []).append(value)
            elif isinstance(target, (ast.Tuple, ast.List)):
                same_size = isinstance(value, (ast.Tuple, ast.List)) and len(value.elts) == len(target.elts)
                for k, t in enumerate(target.elts):
                    gives(t.value if isinstance(t, ast.Starred) else t, value.elts[k] if same_size else None)

        todo = list(ast.iter_child_nodes(scope))
        while todo:
            n = todo.pop()
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            if isinstance(n, ast.arg):
                given.setdefault(n.arg, []).append(None)
            for t in n.targets if isinstance(n, ast.Assign) else ():
                gives(t, n.value)
            if isinstance(n, (ast.AnnAssign, ast.NamedExpr)):
                gives(n.target, n.value)
            elif isinstance(n, (ast.For, ast.AsyncFor)):
                for x in n.iter.elts if isinstance(n.iter, (ast.Tuple, ast.List)) and n.iter.elts else [None]:
                    gives(n.target, x)
            elif isinstance(n, ast.withitem) and n.optional_vars is not None:
                gives(n.optional_vars, None)
            todo += ast.iter_child_nodes(n)
        nicks = {}
        for name, values in given.items():
            which = [options(v) for v in values]
            if all(which) and all(len(given.get(o.split('.')[0], ())) < 2 for o in set().union(*which)):
                nicks[name] = set().union(*which)
        for line in (scope.lineno, *(d.lineno for d in scope.decorator_list)) if nicks and scope is not tree else (0,) if nicks else ():
            res[line] = nicks
    return res


def cached_functions(tree: Optional[ast.AST]) -> Dict[int, ast.FunctionDef]:
    """The functions with an @cache or an @lru_cache(…), by their first line (that of the decorator, and that of the def)."""
    def remembers(d: ast.AST) -> bool:
        d = d.func if isinstance(d, ast.Call) else d
        return (d.attr if isinstance(d, ast.Attribute) else getattr(d, 'id', '')) in ('cache', 'lru_cache')
    return {line: f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and any(map(remembers, f.decorator_list))
            for line in (f.lineno, *(d.lineno for d in f.decorator_list))} if tree else {}


class _Memo:
    """What a function with @cache remembers: {arguments: result}. It is seen as if it were one more variable, `f()`."""
    __slots__ = ('table', 'owner', 'wrapper', 'misses')

    def __init__(self, owner: int, wrapper: Any) -> None:
        self.table: Dict[Any, Any] = {}
        self.owner, self.wrapper, self.misses = owner, wrapper, 0

    def learns(self, key: Any, value: Any) -> None:
        if len(self.table) >= 2000 or key in self.table:
            return
        self.table[key] = value
        try:
            if len(self.table) <= _SNAP_MAX_ITEMS and next(reversed(self.table)) != max(self.table):
                items = sorted(self.table.items(), key=lambda kv: kv[0])
                self.table.clear()
                self.table.update(items)
        except TypeError:                          # keys that cannot be compared: in the order in which they came
            pass

    def looks(self) -> Dict[Any, Any]:
        """The table, empty again if the program has called cache_clear()."""
        try:
            misses = self.wrapper.cache_info().misses
        except Exception:                          # noqa: BLE001 — it is not what it looked like
            return self.table
        if misses < self.misses:
            self.table.clear()
        self.misses = misses
        return self.table


def _call_args(frame) -> Tuple[str, List[str]]:
    """('check(x=5, a=list[3], …)', ['x', 'a']) from a frame at its 'call' event."""
    code = frame.f_code
    n = code.co_argcount + code.co_kwonlyargcount
    names = list(code.co_varnames[:n])
    if code.co_flags & 0x04:   # *args
        names.append(code.co_varnames[n]); n += 1
    if code.co_flags & 0x08:   # **kwargs
        names.append(code.co_varnames[n])
    loc = frame.f_locals
    name = code.co_name
    if names and names[0] == 'self' and _is_user_object(loc.get('self')):     # DSU.find(x=3), Node(val=5)
        cls = type(loc['self']).__name__
        name = cls if name == '__init__' else f"{cls}.{name}"
        names = names[1:]
    names = [a for a in names if a in loc]
    return _clip(name + "(" + ", ".join(f"{a}={_short(loc[a])}" for a in names) + ")"), names


def _is_trackable(name: str, value: Any) -> bool:
    if name.startswith('_') or name in {'__builtins__', '__doc__', '__name__'}:
        return False
    if callable(value) and not isinstance(value, _CONTAINER):
        return False  # skip functions, lambdas, classes
    return isinstance(value, (int, float, bool, str, *_CONTAINER))


# ──────────────────────────────────────────────────────────────────────────────
# Core instrumentor
# ──────────────────────────────────────────────────────────────────────────────

class CodeInstrumentor:
    """
    Instruments arbitrary Python code and captures StateTracker snapshots
    at each line where at least one tracked variable changes value.

    Usage:
        tracker = StateTracker()
        instr   = CodeInstrumentor(tracker, watch_vars=["arr", "dist"])
        error   = instr.run(code_string, stdin_text="5\n1 2 3 4 5")
        # error is None on success. After run():
        #   instr.output        — what the program printed (stdout)
        #   instr.stderr_output — what it wrote to sys.stderr
        #   instr.truncated     — True if max_snapshots was reached
        #   instr.error_info    — {'type', 'msg', 'line'} or None
        #   instr.exec_time_ms  — wall time of an untraced run (None if n/a)
        #   instr.stack_size_used — thread stack used for user code (256/128/64 MB)
    Deep recursion: sys.setrecursionlimit(n) inside user code applies
    min(n, 200000) for that run only; the original limit is always restored.
    """

    _FILENAME = "<user_code>"

    def __init__(
        self,
        tracker: StateTracker,
        max_snapshots: int = 1500,
        timeout_seconds: int = 8,
        watch_vars: Optional[List[str]] = None,
    ) -> None:
        self.tracker       = tracker
        self.max_snapshots = max_snapshots
        self.timeout       = timeout_seconds
        self.watch_vars: Optional[Set[str]] = (
            set(watch_vars) if watch_vars else None
        )
        self._src_lines: List[str] = []
        self._prev: Dict[str, Any] = {}
        self._kinds: Dict[str, str] = {}
        self._sizes: Dict[str, int] = {}   # real len() of containers bigger than the snapshot cap
        self._owner: Dict[str, int] = {}   # var name → id() of the frame that last set it
        self._classes: Dict[str, str] = {} # 'dsu.parent' → 'DSU'
        self.alias: Set[Tuple[str, str]] = set()   # (visible name, other name of the same object)
        self._same_as: Dict[str, str] = {}
        self._said: Dict[int, Dict[str, str]] = {}                # and of what it has already been told, by frame
        self._nicks: Dict[int, Dict[str, Set[str]]] = {}          # see _nicknames
        self._objects: Dict[str, Tuple[Any, int]] = {}       # 's', 's.queue' → the object opened up under that name, and the frame that shows it
        self._selfs: Dict[int, list] = {}          # id(obj) → [obj, first and last step in which it was only «self», its fields then]
        self.renames: List[Tuple[int, str, str, int, int]] = []   # step, 'self.top', 's.top', first and last step in which it was only «self»
        self._node_cls: Set[str] = set()
        self._judge: Optional[Callable[[Dict[str, Any]], str]] = None
        self._given: Dict[str, Any] = {}   # names that the program finds already defined
        self._nodes: Dict[int, list] = {}  # id(obj) → [number, ref to the object, class, last fields shown, the same ones at a glance]
        self._node_count = 0
        self._deadline = 0.0                 # when to look at _clock
        self._clock = _Clock(timeout_seconds, 0)
        self._last_line = 0
        self._out: Optional[io.StringIO] = None   # stdout of the traced run
        self._snap_out_len = 0                     # out_len of the last snapshot
        self._globals: Optional[Dict[str, Any]] = None
        self._stopped = False
        self._calls = 0                            # user frames on the stack (module = 1)
        self._call_text: Dict[int, str] = {}       # id(frame) → 'f(x=1)' captured at call time
        self._ran: Dict[int, int] = {}             # id(frame) → last line that frame has run
        self._ifs: Dict[int, Tuple[int, int, int]] = {}      # line of a condition → (line of the if, first and last line of its body)
        self._if_starts: Dict[Tuple[Any, int], int] = {}     # where in the bytecode each condition begins
        self._tests: List[list] = []               # [line of the if or while, did it enter?] since the last snapshot
        self._loops: Dict[int, Tuple[int, int, bool]] = {}   # line of a `for x in xs` → its body
        self._turn: Dict[Tuple[int, int], int] = {}          # (frame, line of the for) → which turn it is on
        self._turns: List[list] = []               # [line of the for, turn] started since the last snapshot
        self._covered: Dict[Tuple[int, str], Any] = {}       # (frame, name) → value, while an inner function has one called the same
        self._module = 0                           # id() of the module's frame
        self._global_names: Set[str] = set()       # those of the `global x` statements
        self._with_result: Set[int] = set()        # first line of the functions with a `return something`
        self._cached: Dict[int, ast.FunctionDef] = {}        # first line of the functions with an @cache
        self._def_line: Dict[int, int] = {}        # line of the first decorator of a function, where Python says that it begins → line of its def
        self._memos: Dict[str, _Memo] = {}         # 'f()' → what it remembers
        self._asked: Dict[int, Tuple[str, Any]] = {}         # id(frame) → which memo, and with which arguments it was called
        self._raised: Optional[int] = None         # how many steps there were when an exception that nobody has caught yet was raised
        self._loop_names: Set[str] = set()         # `row` in `for row in grid`
        # Long loops: when there is no room for more steps, only their first turns are shown (see _tighten).
        self._spans: Dict[int, _Span] = {}
        self._forever: Dict[int, _Span] = {}
        self._comps: Dict[int, _Span] = {}
        self._in_comp: Tuple[Any, Dict[str, Any]] = (None, {})      # an exception raised inside a comprehension, and the names there
        self._own_frame: Dict[Any, _Span] = {}     # code of a comprehension or a generator expression with a frame of its own → its loop
        self._begins: Dict[Any, int] = {}          # code of a generator expression → its first instruction
        self._resumed: Dict[int, int] = {}         # frame of a generator expression → how many elements it has been asked for
        self._running: List[_Loop] = []               # the ones that are running, in every frame
        self._entered = 0                          # how many times a loop has been entered
        self._totals: Dict[int, int] = {}          # number of a loop that has ended → its turns
        self._long: Set[Tuple[int, int, int]] = set()      # the ones that are too long…
        self.turns_shown = 0                       # …and how many turns are shown of them. 0: there are none
        self._skipping: Optional[_Loop] = None     # its turns are running without being looked at…
        self._hurry = False                        # …and there is no time left
        self._fast: Any = None                     # …with this hook
        self._light: Any = None                    # and this one, when nothing else is going to be shown
        self._lost_nodes: Dict[str, Any] = {}      # changes of the nodes in steps that are not there any more
        self._subs: Dict[int, List[Tuple[ast.AST, str]]] = {}
        self._far: Dict[str, Dict[int, Any]] = {}  # of a huge list, places beyond the ones that a snapshot keeps where the program goes, and what there was before
        self._far_prev: Dict[str, Dict[int, Any]] = {}     # and what there was in them in the last one
        self._far_step: Dict[Tuple[str, int], int] = {}    # and the step in which the program went there first

        self.output: str = ""
        self.stderr_output: str = ""
        self.truncated: bool = False
        self.error_info: Optional[Dict[str, Any]] = None
        self.exec_time_ms: Optional[float] = None
        self.stack_size_used: int = 0   # bytes of thread stack (0 = OS default)

    # ── sys.settrace hooks ────────────────────────────────────────────────────

    def _late(self) -> bool:
        """It is past the deadline: does it have any time left?"""
        left = self._clock.left()
        self._deadline = time.perf_counter() + left
        return left <= 0

    def _call_hook(self, frame, event, arg):
        """Global hook ('call' events): trace user frames, record function calls."""
        if frame.f_code.co_filename != self._FILENAME:
            return None
        if time.perf_counter() > self._deadline and self._late():
            if self._skipping is None:
                raise _Timeout()
            self._hurry = True                     # the hook of that loop knows how many turns there have been: it stops in its next line
        if self.truncated:
            return self._light
        name = frame.f_code.co_name
        if name[:2] == '__' and frame.f_code.co_firstlineno in self._quiet:
            return None
        if self._skipping is not None or name == '<genexpr>' and not self._next_element(frame):
            frame.f_trace = None                   # a generator that was already running
            return None
        frame.f_trace_lines = True
        self._calls += 1
        if name == '<module>':
            self._module = id(frame)
        if self._stopped or not _is_call(frame):
            return self._line_hook
        if self._full():
            return self._light
        if self._skipping is not None:
            self._calls -= 1
            return None
        text, args = _call_args(frame)
        self._call_text[id(frame)] = text
        if self._cached and frame.f_code.co_firstlineno in self._cached:
            self._ask(frame, args)
        out_len = self._out_len()
        # Output printed by the calling line belongs to that line, not to the call.
        caller = frame.f_back
        if out_len > self._snap_out_len and self._last_line and caller is not None \
                and caller.f_code.co_filename == self._FILENAME:
            self._record(caller, self._last_line, out_len, force=True, depth=self._depth() - 1, ran=self._ran.get(id(caller), 0))
        line = self._last_line = self._def_line.get(frame.f_lineno, frame.f_lineno)
        if len(self.tracker) < self.max_snapshots - 1:
            self._record(frame, line, out_len, force=True, ran=self._ran.get(id(caller), 0),
                         call={'kind': 'call', 'name': name, 'text': text, 'ret': None, 'args': args})
        self._ran[id(frame)] = line
        return self._line_hook

    def _ask(self, frame, args: List[str]) -> None:
        """A function with @cache begins: it is the first time that it is called with these arguments."""
        if not args:
            return
        code, loc, owner, wrapper = frame.f_code, frame.f_locals, self._module, None
        name, f = code.co_name + '()', frame.f_back
        while f is not None and wrapper is None:       # where it lives: in the module, inside another function or in a class
            here = f.f_locals.get(code.co_name) if code.co_name not in f.f_code.co_freevars else None
            wrapper, owner, f = here if hasattr(here, 'cache_info') else None, id(f), f.f_back
        if wrapper is None:
            owner, wrapper = self._module, getattr(type(loc.get('self')), code.co_name, None)
        memo = self._memos.get(name)
        if memo is None or memo.owner != owner or memo.wrapper is not wrapper:
            memo = self._memos[name] = _Memo(owner, wrapper)
        self.tracker.watch(**{name: memo.looks()})
        self._owner[name] = owner
        key = tuple(loc[a] for a in args)
        self._asked[id(frame)] = (name, key if len(key) > 1 else key[0])

    def _depth(self) -> int:
        """Stack level relative to user code: 0 = module, 1 = a function it called…"""
        return max(0, self._calls - 1)

    def _line_hook(self, frame, event, arg):
        # 'line' fires BEFORE a line runs; 'return' lets us capture the effect
        # of the last line of a function / of the whole program.
        if self.truncated:
            return self._light(frame, event, arg)
        if self._skipping is not None:
            if id(frame) == self._skipping.fid:
                return self._fast(frame, event, arg)
            frame.f_trace_lines = False            # it was already running when its caller began to skip turns: only its end matters
            if event == 'return':
                self._calls -= 1
                self._finished(frame)
            return self._line_hook
        if event not in ('line', 'return'):
            if event == 'exception' and frame.f_lineno in self._comps and self._in_comp[0] is not arg[1]:
                self._in_comp = arg[1], dict(frame.f_locals)
            if event == 'exception' and self._raised is None and not self._stopped and len(self.tracker) < self.max_snapshots - 1:
                self._record(frame, frame.f_lineno, self._out_len(), ran=frame.f_lineno)       # what the line did before failing
                self._raised = len(self.tracker)
            return self._line_hook
        if event == 'line':
            self._raised = None                    # somebody caught it
        try:
            if event == 'line' and time.perf_counter() > self._deadline and self._late():
                raise _Timeout()
            if not self._stopped:
                self._on_line_or_return(frame, event, arg)
        finally:
            if event == 'return':
                self._calls -= 1
        if self._skipping is not None and event == 'line' and id(frame) == self._skipping.fid:
            return self._fast(frame, event, arg)
        return self._line_hook

    def _on_line_or_return(self, frame, event, arg) -> None:
        lineno = frame.f_lineno
        prev_line = self._last_line      # the line that has just finished running
        self._last_line = lineno
        ran = self._ran.get(id(frame), 0)          # …and the one in this same function
        test = self._ifs.get(ran) if frame.f_code.co_name == '<module>' or _is_call(frame) else None      # `if any(… for x in v)`: what runs inside is not the decision
        if test and event == 'line' and self._ifs.get(lineno) is test:         # still deciding, unless the program is back at the beginning: Python 3.14 goes through any(…) here, and not inside
            if (frame.f_code, lineno) not in self._if_starts or self._if_starts[frame.f_code, lineno] != frame.f_lasti:
                test = None
        if event == 'line' and lineno in self._ifs and lineno == self._ifs[lineno][0]:
            self._if_starts.setdefault((frame.f_code, lineno), frame.f_lasti)
        if test:
            self._tests = [*self._tests[-127:], [test[0], event == 'line' and test[1] <= lineno <= test[2]]]
        new_turn = self._loops and self._count_turns(id(frame), ran, lineno, event)
        self._ran[id(frame)] = lineno
        if event == 'return':
            while self._running and self._running[-1].fid == id(frame):
                self._close(ran)
        out_len = self._out_len()
        name = frame.f_code.co_name
        is_func_return = event == 'return' and _is_call(frame)

        # One slot is always reserved for the final "Fin del programa" step.
        if not self._full() and self._skipping is None:
            # The previous line printed something → step attributed to THAT line.
            if out_len > self._snap_out_len and prev_line:
                self._record(frame, prev_line, out_len, force=True, ran=ran)
            if self._full() or self._skipping is not None:
                pass
            elif is_func_return:
                # Always a step when a user function returns, with its result.
                text = self._call_text.get(id(frame)) or _clip(f"{name}()")
                ret = arg if isinstance(arg, bool) else None
                if id(frame) in self._asked and self._raised is None:
                    memo, key = self._asked[id(frame)]
                    if memo in self._memos:
                        self._memos[memo].learns(key, arg)
                value = _short(arg, 40) if arg is not None or frame.f_code.co_firstlineno in self._with_result and self._raised is None else None
                self._record(frame, lineno, out_len, force=True, ran=ran, call={
                    'kind': 'return', 'name': name, 'ret': ret, 'value': self._node_ref(arg) if value and self._is_node(arg) else value,
                    'text': f"{text} ✗" if self._raised is not None else text if value is None else _clip(f"{text} → {value}", 2 * _CALL_TEXT_MAX)})
            else:
                self._record(frame, lineno, out_len, force=new_turn, ran=ran)

        if event == 'return':
            self._finished(frame)
        elif self._skipping is None:
            self._follow(frame, ran, lineno)

    def _finished(self, frame) -> None:
        self._call_text.pop(id(frame), None)
        self._asked.pop(id(frame), None)
        self._ran.pop(id(frame), None)
        if self._turn:
            self._turn = {k: v for k, v in self._turn.items() if k[0] != id(frame)}
        # A finished function's locals no longer exist: stop showing them.
        if frame.f_code.co_name != '<module>':
            self._release(id(frame))
            if self._covered:
                self._covered = {k: v for k, v in self._covered.items() if k[0] != id(frame)}

    # ── Long loops ────────────────────────────────────────────────────────────
    # Many programs begin by working out a million things, and every step would go there. When there is no room for more, the
    # longest loops keep only their first turns, also in the steps there already are, and the rest run without being looked at.

    def _follow(self, frame, ran: int, lineno: int) -> None:
        """Which loops are running, and which turn each one is on, once `lineno` is about to run."""
        fid, running, code = id(frame), self._running, frame.f_code
        while running and running[-1].fid == fid and not running[-1].span.first <= lineno <= running[-1].span.last:
            self._close(ran)
        if code.co_name.startswith('<') and code.co_name != '<module>':
            if code.co_name != '<genexpr>' and (not ran or lineno <= ran):
                self._turn_starts(fid, self._own_frame.setdefault(code, _Span(0, float('inf'), lineno)))
        else:
            span = self._forever.get(lineno)
            if span and ran != span.first and not lineno <= ran <= span.inner:
                self._turn_starts(fid, span)
            span = self._spans.get(lineno)
            if span:
                self._turn_starts(fid, span)
            span = self._comps.get(lineno)
            if span and span.first <= ran <= span.last and (ran != span.first or lineno not in self._spans):
                self._turn_starts(fid, span)
        top = running[-1] if running else None
        if top is not None and top.turns - top.span.checks > TOO_MANY_TURNS and top.span.key not in self._long:
            self._tighten(top.span.key)
            top = running[-1]
        if top is not None and top.fid == fid and self.turns_shown and top.turns > self.turns_shown and top.span.key in self._long:
            top.turns -= 1                         # the hook counts it
            self._skip(top)

    def _turn_starts(self, fid: int, span: _Span, turns: int = 0) -> None:
        running = self._running
        if not running or running[-1].fid != fid or running[-1].span is not span:
            self._entered += 1
            running.append(_Loop(fid, span, self._entered))
        top = running[-1]
        top.turns = turns or top.turns + 1
        top.most = max(top.turns, running[-2].most if len(running) > 1 else 1)

    def _next_element(self, frame) -> bool:
        """sum(f(x) for x in v): a frame that is called once per element. Is it worth looking at this one?"""
        fid, code = id(frame), frame.f_code
        span, begins = self._own_frame.setdefault(code, _Span(0, float('inf'), 0)), self._begins.setdefault(code, frame.f_lasti)
        n = self._resumed[fid] = 1 if frame.f_lasti == begins else self._resumed.get(fid, 0) + 1
        if self.turns_shown and n > self.turns_shown and span.key in self._long:
            return False
        self._turn_starts(fid, span, n)
        return n <= TOO_MANY_TURNS or not self._tighten(span.key)

    def _close(self, ran: int) -> None:
        """The innermost loop has ended. `ran`: the last line that has run in its frame."""
        loop = self._running.pop()
        self._totals[loop.number] = loop.turns - (loop.span.checks and ran == loop.span.turn)

    def _full(self) -> bool:
        """Is there no room for another step, whatever is left out?"""
        if len(self.tracker) < self.max_snapshots - 1:
            return False
        if not self._tighten():
            self.truncated = True
        return self.truncated

    def _tighten(self, this: Any = None) -> bool:
        """Makes room: from now on, and also in the steps there already are, only the first turns of the longest loops are shown.
        False if that does not help: what takes the room are calls, not turns. `this`: the loop that is to blame, if it is known."""
        snaps = self.tracker.snapshots
        most: Dict[int, int] = {}
        for s in snaps:
            m = max((turns for _, _, turns in s.metadata['__loops__']), default=1)
            most[m] = most.get(m, 0) + 1
        limit = kept = 0
        for m in sorted(most):
            kept += most[m]
            if kept > .6 * self.max_snapshots:
                break
            limit = m
        if limit < 4 or this is not None:          # many calls, or loops inside loops: it will not fit, but it should not get stuck in the first one
            limit = 64
        self._long |= {this} if this is not None else {key for s in snaps for key, _, turns in s.metadata['__loops__'] if turns > limit} | {x.span.key for x in self._running if x.turns > limit}
        depth = max((k for s in snaps for k, (key, _, _) in enumerate(s.metadata['__loops__'], 1) if key in self._long), default=1)
        shown = self.turns_shown = min(self.turns_shown or VUELTAS, turns_for(depth), limit)
        kept_snaps: List[Any] = []
        where, gone = [], set()                    # each step → the one that it is now; and the ones that go
        group: Optional[Tuple[int, Any, Any, Dict[str, Any]]] = None       # number of a loop, the loops around it, the last step of the turns that go, and what they did to the nodes

        def shut() -> None:                        # the last one stays, to say what has happened in all of them
            if group is None:
                return
            number, around, s, nodes = group
            line = next(key[0] for key, n, _ in s.metadata['__loops__'] if n == number)
            s.metadata.update(__skipped__=(line, number), __loops__=around, __nodes__=nodes, __ran__=0, __tests__=[], __turns__=[], call=None)
            kept_snaps.append(s)
        for s in snaps:
            loops = s.metadata['__loops__']
            k = next((k for k, (key, _, turns) in enumerate(loops) if turns > shown and key in self._long), None)
            if group and (k is None or loops[k][1] != group[0]):
                if s.metadata['__skipped__'] and s.metadata['__skipped__'][1] == group[0]:       # the same loop: what was already gone goes with this
                    s.metadata['__nodes__'] = {**group[3], **s.metadata['__nodes__']}
                else:
                    shut()
                group = None
            where.append(len(kept_snaps))
            if k is None:
                kept_snaps.append(s)
            else:
                gone.add(len(where) - 1)
                nodes = {**group[3], **s.metadata['__nodes__']} if group else dict(s.metadata['__nodes__'])
                group = (loops[k][1], loops[:k], s, nodes)
        top = next((x for x in self._running if x.turns > shown and x.span.key in self._long), None)
        if group and top is not None and top.number == group[0]:
            self._lost_nodes.update(group[3])
        else:
            shut()
        if len(kept_snaps) >= len(snaps):
            return False
        now = lambda i: where[i] if i < len(where) else len(kept_snaps)      # noqa: E731
        snaps[:] = kept_snaps
        for (name, k), step in list(self._far_step.items()):       # what only those looked at makes room for others
            del self._far_step[name, k]
            if step in gone:
                self._far[name].pop(k, None)
                self._far_prev.get(name, {}).pop(k, None)
            else:
                self._far_step[name, k] = now(step)
        self.renames = [(now(a), was, name, now(b), now(c)) for a, was, name, b, c in self.renames]
        for q in self._selfs.values():
            q[1], q[2] = now(q[1]), now(q[2])
        self._prev = snaps[-1].variables if snaps else {}
        self._snap_out_len = snaps[-1].metadata['out_len'] if snaps else 0
        if top is not None:
            self._skip(top)
        return True

    def _skip(self, loop: _Loop) -> None:
        """From here to its end, the turns of this loop run without being looked at: at full speed, nearly."""
        del self._running[self._running.index(loop) + 1:]
        span, clock = loop.span, time.perf_counter
        first, last, turn = span.first, span.last, span.turn
        unseen = next((k for k, x in self._forever.items() if x is span), 0) if sys.version_info < (3, 10) else 0        # `while True`, there, is not a line that runs
        turn, inner, ran = unseen or turn, span.inner, 0
        turns, events, at, failed, trouble = loop.turns, 0, 0, -1, None

        def fast(frame, event, arg):
            nonlocal turns, events, at, failed, trouble, ran
            events += 1
            late = (self._hurry or not events & 511) and clock() > self._deadline and self._late()
            if event == 'line' and not late:
                line = frame.f_lineno
                if unseen:
                    if line == turn and turn <= ran <= inner:
                        ran = line
                        return fast
                    ran = line
                if line == turn:
                    turns += 1
                    at = events
                    return fast
                if first <= line <= last:
                    return fast
            elif event == 'exception' and not late:
                failed, trouble = events, arg      # perhaps the loop itself catches it
                if frame.f_lineno in self._comps and self._in_comp[0] is not arg[1]:
                    self._in_comp = arg[1], dict(frame.f_locals)
                return fast
            loop.turns = turns
            self._skipping = self._fast = None
            self._close(turn if at == events - 1 else 0)
            # Also if it has no step of its own, because nothing has changed in any turn, when that is what the time has gone on.
            seen = any(n == loop.number for s in self.tracker.snapshots[-1:] for _, n, _ in s.metadata['__loops__']) or late and turns > TOO_MANY_TURNS
            self._record(frame, frame.f_lineno, self._out_len(), force=seen, skipped=(first or frame.f_code.co_firstlineno, loop.number) if seen else None)
            self._ran[id(frame)] = self._last_line = first
            if late:
                raise _Timeout()
            if event == 'return' and failed == events - 1:       # nobody has caught it: how things were where it was raised
                self._record_failure(trouble[2])
            return self._line_hook(frame, event, arg)
        self._skipping, self._fast = loop, fast

    def _record_failure(self, tb) -> None:
        depth = 0
        inner = None
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == self._FILENAME:
                inner, depth = tb, depth + 1
            tb = tb.tb_next
        if inner is not None and depth > 1 and _is_call(inner.tb_frame):
            self._record(inner.tb_frame, inner.tb_lineno, self._out_len(), force=True, depth=self._depth() + depth - 1)
        self._raised = len(self.tracker)

    def _count_turns(self, fid: int, ran: int, lineno: int, event: str) -> bool:
        """Which element every `for x in xs` is on. True if a turn has just started and x is worth a step, even with the same value."""
        loop = self._loops.get(ran)
        started = bool(loop) and event == 'line' and (lineno == ran if loop[0] == ran else loop[0] <= lineno <= loop[1])
        if started:
            turn = self._turn[(fid, ran)] = self._turn.get((fid, ran), 0) + 1
            self._turns = [t for t in self._turns if t[0] != ran] + [[ran, turn]]
        here = self._loops.get(lineno)
        if here and lineno != ran and not here[0] <= ran <= here[1]:        # it comes from outside: from the first element again
            self._turn[(fid, lineno)] = 0
        return started and loop[2]

    def _out_len(self) -> int:
        return self._out.tell() if self._out is not None else 0

    def _release(self, fid: int) -> None:
        self._objects = {n: q for n, q in self._objects.items() if q[1] != fid}
        self._memos = {k: m for k, m in self._memos.items() if m.owner != fid} if self._memos else self._memos
        owned = [k for k, owner in self._owner.items() if owner == fid]
        for k in owned:
            self._forget(k)
        if owned:
            self.tracker.unwatch(*owned)

    def _forget(self, name: str) -> None:
        self._owner.pop(name, None)
        self._kinds.pop(name, None)
        self._sizes.pop(name, None)
        self._classes.pop(name, None)

    # ── What is visible from a frame ──────────────────────────────────────────

    def _is_node(self, obj: Any) -> bool:
        if isinstance(obj, dict):
            n = self._nodes.get(id(obj))
            return _is_dict_tree(obj) or n is not None and n[1]() is obj
        c = type(obj)
        if c.__name__ in self._node_cls:
            return True
        held = [x for _, x in _fields(obj) if not isinstance(x, _ATOMIC)]
        if any(_holds(x, c) for x in held):
            return self._discover(c)
        for x in held:                                 # Node has a list of Edge, and Edge knows where it goes: the node is the one with the list
            if _is_user_object(x):
                if type(x).__name__ not in self._node_cls and any(isinstance(y, _CONTAINER) and _holds(y, c) for _, y in _fields(x)):
                    self._discover(type(x))
            elif isinstance(x, (list, tuple, set, deque)):
                y = next(iter(x), None)
                if _is_user_object(y) and any(_holds(z, c) for _, z in _fields(y)):
                    return self._discover(c)
        return False

    def _discover(self, c: type) -> bool:
        self._node_cls.add(c.__name__)
        if self.late_nodes is not None and sys.gettrace() is not None:      # up to here its objects were not nodes: again, from the start
            self.late_nodes.add(c.__name__)
            raise _Again()
        return True

    def _open(self, name: str, obj: Any, depth: int = 0) -> Iterator[Tuple[str, Any, str]]:
        """'s' → ('s.top', 3, 'Stack'), ('s.items', [...], 'Stack')…"""
        for k, x in _fields(obj):
            if k.startswith('__'):
                continue
            if _is_user_object(x) or isinstance(x, dict) and self._is_node(x):
                if self._is_node(x):
                    yield f"{name}.{k}", _Ref(x), type(obj).__name__
                elif depth < 1:
                    yield from self._open(f"{name}.{k}", x, depth + 1)
            elif x is None or isinstance(x, (*_ATOMIC, *_CONTAINER)):
                yield _key(f"{name}.{k}", x), x, type(obj).__name__

    def _refresh_objects(self, fid: int) -> None:
        """The objects that outer functions show can change inside this one: s.push(3) moves s.top."""
        watched = self.tracker.watched
        for name, (obj, owner) in list(self._objects.items()):
            if owner == fid or '.' in name:
                continue
            now = {k: v for k, v, _ in self._open(name, obj)}
            for k in [k for k, o in self._owner.items() if o == owner and k.startswith(name + '.') and k not in now]:
                self._forget(k)
                self.tracker.unwatch(k)
            seen = {id(v) for v in watched.values() if isinstance(v, _CONTAINER)}
            for k, v in now.items():
                if self._owner.get(k) == owner or k not in self._owner and not (isinstance(v, _CONTAINER) and id(v) in seen):
                    watched[k] = v
                    self._owner[k] = owner
                    self._classes[k] = type(obj).__name__

    def _visible(self, names: Dict[str, Any], fid: int, whole: bool = True, nicks: Optional[Dict[str, Set[str]]] = None) -> Dict[str, Any]:
        """Variables of a frame as they are shown: objects opened up, nodes as pointers, and
        nothing twice when an outer function already shows the same list or object under another name. `nicks`: the ones that only
        give another name to something of this frame."""
        outer = {id(v.obj if isinstance(v, _Ref) else v): n for n, v in self.tracker.watched.items()
                 if self._owner.get(n) != fid and isinstance(v, _CONTAINER)}
        known = {id(o): n for n, (o, f) in self._objects.items() if f != fid}
        res: Dict[str, Any] = {}
        opened: Dict[str, Any] = {}
        same = self._same_as = {}                  # what this function calls `a` can already be seen as `base`

        def add(name: str, v: Any, depth: int, cls: str) -> None:
            if _is_user_object(v) or isinstance(v, dict) and self._is_node(v):
                if self._is_node(v):
                    res[name] = _Ref(v)
                elif known.get(id(v), name) != name:
                    same[name] = known[id(v)]
                    self.alias |= {(f"{known[id(v)]}.{k}", f"{name}.{k}") for k, x in _fields(v) if isinstance(x, _CONTAINER) and not isinstance(x, (tuple, frozenset))}
                    return
                elif depth < 2:
                    opened[name] = v
                    for k, x in _fields(v):
                        if not k.startswith('__'):
                            add(f"{name}.{k}", x, depth + 1, type(v).__name__)
                    return
            elif cls and (v is None or isinstance(v, (*_ATOMIC, *_CONTAINER))) or not cls and (v is None or _is_trackable(name, v)):
                if isinstance(v, _CONTAINER) and not isinstance(v, (tuple, frozenset)) and id(v) in outer:
                    if outer[id(v)].rstrip(_MARK) != name:
                        self.alias.add((outer[id(v)].rstrip(_MARK), name))
                        same[name] = outer[id(v)].rstrip(_MARK)
                    return
                if name in self._loop_names and isinstance(v, (list, dict, set, deque)) and any(
                        x is v for w in (*self.tracker.watched.values(), *names.values()) if isinstance(w, (list, tuple, deque)) and len(w) <= 500 for x in w):
                    return                          # a row of something that can already be seen
                res[_key(name, v)] = v
            else:
                return
            if cls:
                self._classes[_key(name, v)] = cls

        def look(path: str) -> Any:                # g.adj
            name, *rest = path.split('.')
            v = names.get(name)
            for k in rest:
                v = getattr(v, '__dict__', {}).get(k)
            return v

        for k, v in names.items():
            if not k.startswith('_') and (self.watch_vars is None or k in self.watch_vars):
                it = next((n for n in nicks[k] if look(n) is v), None) if nicks and k in nicks else None
                if it and (_is_user_object(v) and not self._is_node(v) or isinstance(v, _CONTAINER) and not isinstance(v, (tuple, frozenset))):
                    of = it.split('.')[0]
                    same[k] = it = same.get(of, of) + it[len(of):]
                    fields = [f".{x}" for x, y in _fields(v) if isinstance(y, _CONTAINER) and not isinstance(y, (tuple, frozenset))] if _is_user_object(v) else [""]
                    self.alias |= {(it + x, k + x) for x in fields}
                    continue
                add(k, v, 0, "")
        add = None      # it refers to itself: without this, the objects seen would outlive their variables
        if whole:
            self._objects = {n: q for n, q in self._objects.items() if q[1] != fid}
            self._objects.update({n: (o, fid) for n, o in opened.items()})
            self._name_new_objects(opened, res)
        return res

    def _name_new_objects(self, opened: Dict[str, Any], res: Dict[str, Any]) -> None:
        """While it was being built, an object was only «self». Once it has a name, those steps get it too."""
        now, named = len(self.tracker), []
        for name, obj in opened.items():
            was = self._selfs.get(id(obj))
            if name == 'self':
                if was is None or was[0] is not obj:
                    was = self._selfs[id(obj)] = [obj, now, now, {}]
                was[2] = now
                was[3].update(dict.fromkeys(k for k in res if k.startswith('self.')))
            elif was is not None and was[0] is obj:
                named.append((name, was))
                del self._selfs[id(obj)]
        first = now                             # a, b = F(2), F(3): each one ends where the next begins
        for name, was in sorted(named, key=lambda q: -q[1][2]):
            if was[1] < now and was[2] >= first - 1:       # b = self, r @ b: it may not have been «self» in any step that is kept
                self.renames += [(now, k.rstrip(_MARK), name + k.rstrip(_MARK)[4:], was[1], was[2]) for k in was[3]]
                first = was[1]

    # ── Huge lists ────────────────────────────────────────────────────────────

    def _look_far(self, names: Dict[str, Any], lineno: int) -> None:
        """Will the line that is about to run go to a place of a list that the snapshots do not keep?"""
        for where, text in self._subs.get(lineno, ()):
            v = names.get(where.id) if isinstance(where, ast.Name) else getattr(names.get(where.value.id), where.attr, None) \
                if isinstance(where.value, ast.Name) and _is_user_object(names.get(where.value.id)) else None
            if not isinstance(v, list) or len(v) <= _SNAP_MAX_ITEMS:
                continue
            k = recorte.indice(text, names, True)
            k = k + len(v) if k is not None and k < 0 else k
            if k is None or not _SNAP_MAX_ITEMS <= k < len(v) or isinstance(v[k], (list, dict, set)):
                continue
            name = next((n for n, x in self.tracker.watched.items() if x is v), None)
            if name is not None and k not in self._far.setdefault(name, {}) and len(self._far[name]) < 400:
                self._far[name][k] = v[k]
                self._far_prev.setdefault(name, {})[k] = v[k]
                self._far_step[name, k] = len(self.tracker.snapshots)

    # ── Copies for the snapshots ──────────────────────────────────────────────

    def _copy(self, v: Any, depth: int = 0) -> Any:
        """Bounded copy, with sets and deques as lists and nodes as {'@': number}."""
        if isinstance(v, _ATOMIC):
            return v
        if isinstance(v, _Ref):
            return self._node_ref(v.obj)
        if depth >= _SNAP_MAX_DEPTH:
            return '…'
        mixed = isinstance(v, (set, frozenset))
        v = _normalise(v)
        if mixed and v and _is_user_object(v[0]):      # a set of nodes comes in any order, a different one each time it runs
            v = sorted(v, key=lambda x: self._nodes.get(id(x), (_MAX_NODES,))[0])
        L, d = _cap(v, depth), depth + 1
        if isinstance(v, list):
            return [x if isinstance(x, _ATOMIC) else self._copy(x, d) for x in v[:L]]
        if isinstance(v, tuple):
            return tuple(x if isinstance(x, _ATOMIC) else self._copy(x, d) for x in v[:L])
        if isinstance(v, dict):
            if depth and self._is_node(v):
                return self._node_ref(v)
            first = next(iter(v), None)
            if isinstance(first, tuple) and type(first) is not tuple:      # a NamedTuple is a pair like any other
                v = {tuple(k): x for k, x in v.items()}
            elif _is_user_object(first) and not self._is_node(first) and all(isinstance(y, _ATOMIC) for _, y in _fields(first)):      # Cell(1, 2), the same
                v = {tuple(y for _, y in _fields(k)): x for k, x in v.items()}
            elif _is_user_object(first):               # {neighbour: weight}: a list of pairs in a node, and "→ a" as the key anywhere else
                if depth:
                    return [[self._copy(k, d), self._copy(x, d)] for k, x in _itertools.islice(v.items(), L)]
                return dict(zip(self._tags(_itertools.islice(v, L)), (self._copy(x, d) for x in v.values())))
            return (InOrder if isinstance(v, _collections.OrderedDict) else dict)((k, self._copy(x, d)) for k, x in _itertools.islice(v.items(), L))
        if _is_user_object(v):
            return self._node_ref(v) if self._is_node(v) else {k: self._copy(x, d) for k, x in _fields(v)}
        return _comes_next(v) or type(v).__name__

    def _tags(self, objects: Iterable[Any]) -> List[str]:
        """How to call each object where it cannot be drawn: '→ ' and the first thing it holds, or its number when two hold the same."""
        res: List[str] = []
        for x in objects:
            what = next((str(y) for _, y in _fields(x) if isinstance(y, _ATOMIC) and y is not None), type(x).__name__) if _is_user_object(x) else str(x)
            tag = '→ ' + _clip(what, 12) if _is_user_object(x) else what
            res.append(tag if tag not in res else f"{tag} ({len(res)})")
        return res

    def _same(self, v: Any, prev: Any) -> bool:
        """Is the live value `v` still what the last snapshot shows?"""
        try:
            if isinstance(v, (list, tuple)):
                if v and _is_user_object(v[0]) and type(v[0]).__name__ not in self._node_cls and type(prev) is type(v) and len(prev) == min(len(v), _SNAP_MAX_ITEMS) and all(map(_untouched, v, prev)):
                    return True
                if v and (_is_user_object(v[0]) or isinstance(v[0], (set, deque))):
                    return self._copy(v) == prev
                return _view(v) == prev
            if isinstance(v, (set, frozenset, deque, _Ref)):
                return self._copy(v) == prev
            if isinstance(v, dict):
                k, x = next(iter(v.items()), (None, None))
                if isinstance(v, _collections.OrderedDict):
                    return self._copy(v) == prev
                if x is not None and (_is_user_object(x) or isinstance(x, (set, deque, dict))) or _is_user_object(k):
                    return self._copy(v) == prev
                return _view(v) == prev
            return v == prev and type(v) is type(prev)
        except Exception:
            return False

    # ── Linked nodes ──────────────────────────────────────────────────────────

    def _node_ref(self, obj: Any) -> Any:
        n = self._nodes.get(id(obj))
        if n is None or n[1]() is not obj:
            if len(self._nodes) >= _MAX_NODES:
                return '…'
            try:
                ref: Callable[[], Any] = weakref.ref(obj)
            except TypeError:                       # a dict, or __slots__ without __weakref__
                ref = lambda o=obj: o               # noqa: E731
            self._node_count += 1
            n = self._nodes[id(obj)] = [self._node_count, ref, type(obj).__name__, None, None]
        return {'@': n[0]}

    def _glance(self, obj: Any) -> Optional[list]:
        """The fields of a node to see at a glance whether they are still the same: numbers and texts, and what `_nodes` knows about the
        nodes it links to (not the nodes themselves: they have to be able to die). None if there is something else, like a list."""
        d = getattr(obj, '__dict__', None)
        seen = []
        for v in d.values() if d is not None and type(d) is dict else ():
            if not isinstance(v, _ATOMIC):
                v = self._nodes.get(id(v))
                if v is None:
                    return None
            seen.append(v)
        return seen if seen else None

    @staticmethod
    def _still(seen: list, obj: Any) -> bool:
        now = obj.__dict__
        if len(now) != len(seen):
            return False
        for a, b in zip(seen, now.values()):       # a node that is gone gives None, and that is not the same as a link that is None
            if a is not b and (b is None or a[1]() is not b if type(a) is list else type(a) is not type(b) or a != b):
                return False
        return True

    def _node_fields(self, obj: Any) -> Dict[str, Any]:
        if isinstance(obj, dict):                   # every nested dict is a child, even when empty
            return {str(k): self._node_ref(x) if isinstance(x, dict) else self._copy(x, 1) for k, x in obj.items()}
        return {k: self._copy(v, 1) for k, v in _fields(obj) if not k.startswith('__')}

    def _scan_nodes(self) -> Dict[str, Any]:
        """Nodes that are new or have changed since the last step (None: it no longer exists)."""
        changes: Dict[str, Any] = {}
        for key in [k for k, n in self._nodes.items() if n[1]() is None]:
            n = self._nodes.pop(key)
            if n[3] is not None:
                changes[str(n[0])] = None
        done = 0
        while done < len(self._nodes):              # writing a node can discover more
            for key in list(self._nodes)[done:]:
                num, ref, cls, last, seen = self._nodes[key]
                obj = ref()
                done += 1
                if seen is not None and obj is not None and self._still(seen, obj):
                    continue
                now = self._node_fields(obj) if obj is not None else {}
                if now != last:
                    changes[str(num)] = {'t': cls, 'c': now}
                    self._nodes[key][3] = now
                self._nodes[key][4] = self._glance(obj)
        return changes

    def _record(self, frame, lineno: int, out_len: int, force: bool = False,
                call: Optional[Dict[str, Any]] = None, depth: Optional[int] = None, ran: int = 0, skipped: Optional[Tuple[int, int]] = None) -> None:
        """`ran`: the line that made the changes; `lineno`, the one about to run. `skipped`: line and number of the loop that made them, in
        turns that are not shown."""
        fid, names = id(frame), frame.f_locals
        if fid == self._module and self._globals is not None:       # in Python 3.12+, inside a comprehension f_locals only has its variables
            names = {**self._globals, **names}
        if self._given:
            names = {k: v for k, v in names.items() if self._given.get(k, self) is not v}
        current = self._visible(names, fid, nicks=self._nicks.get(0 if fid == self._module else frame.f_code.co_firstlineno))
        for k, m in self._memos.items():
            m.looks()
            if m.owner == fid:
                current[k] = m.table
        said = {} if call and call['kind'] == 'call' else self._said.get(fid, {})
        same = {k: v for k, v in self._same_as.items() if said.get(k) != v}
        # `a = sorted(a)`: from now on it is not the list it was given any more, but one of its own
        same.update({k: None for k, v in said.items() if v and k != 'self' and k not in self._same_as and any(x.rstrip(_MARK) == k or x.startswith(k + '.') for x in current)})
        me = names.get('self') if call and call['kind'] == 'call' and 'self' not in same else None
        if _is_user_object(me) and not self._is_node(me):         # d[1].join(a, b): it has no name, but it is in a list that does
            where = next((f"{k.rstrip(_MARK)}[{i}]" for k, v in self.tracker.watched.items() if isinstance(v, (list, tuple)) and len(v) <= 500 for i, x in enumerate(v) if x is me), None)
            if where:
                same['self'] = where
        if frame.f_back is not None and '.sort(' in self._src(frame.f_back.f_lineno):      # while it is being sorted, Python shows the list empty
            current.update({k: self._prev[k] for k, v in current.items() if isinstance(v, list) and not v and self._prev.get(k)})
        back, fresh = [], []
        for k, v in current.items():
            owner = self._owner.get(k)
            if owner is None:
                if (fid, k) not in self._covered:
                    if not frame.f_code.co_flags & 0x20:       # a generator loses its variables every time it stops
                        fresh.append(k)             # a new variable, even if a finished function had one with the same value
                elif self._same(v, self._covered.pop((fid, k))):
                    back.append(k)                  # it has not changed: it can be seen again
            elif owner != fid and k in self._prev:
                self._covered[(owner, k)] = self._prev[k]

        # Drop variables that vanished from the frame that provided them
        # (e.g. a comprehension's loop variable, or `del x`).
        gone = [k for k, owner in self._owner.items() if owner == fid and k not in current]
        for k in gone:
            self._forget(k)
        if gone:
            self.tracker.unwatch(*gone)
        for k in current:
            self._owner[k] = fid
        self.tracker.watch(**current)
        if fid != self._module and self._globals is not None:
            self._refresh_globals()
        if self._objects:
            self._refresh_objects(fid)

        watched = self.tracker.watched
        for v in watched.values():                  # number the nodes before looking for changes
            if isinstance(v, _Ref):
                self._node_ref(v.obj)
        nodes = self._scan_nodes() if self._nodes else {}
        if self._lost_nodes:
            nodes, self._lost_nodes = {**self._lost_nodes, **nodes}, {}
        if self._subs and call is None and skipped is None:
            self._look_far(names if fid == self._module else _collections.ChainMap(names, self._globals or {}), lineno)
        far = {k: {i: v[i] if i < len(v) else None for i in ks} for k, ks in self._far.items() if isinstance(v := watched.get(k), list)} if self._far else {}
        moved = any(self._far_prev.get(k, x).get(i, y) != y for k, x in far.items() for i, y in x.items())
        if not force and not fresh and not nodes and not moved and not same and (not watched or not self._changed(watched)):
            return
        self._said[fid] = {**said, **same}
        self._far_prev = far
        for k, v in watched.items():
            kind = tipo_de(v)
            if kind is not None:
                self._kinds[k] = kind
            size = _big_size(v)
            if size is None:
                self._sizes.pop(k, None)
            else:
                self._sizes[k] = size

        src = self._src(lineno)
        self.tracker.set_meta(line=lineno, source=src, __kinds__=dict(self._kinds), __sizes__=dict(self._sizes),
                              __classes__=dict(self._classes), __nodes__=nodes, out_len=out_len, __ran__=ran, __tests__=self._tests, __turns__=self._turns, __back__=back, __fresh__=fresh, __same__=same,
                              __loops__=tuple((x.span.key, x.number, x.turns) for x in self._running), __skipped__=skipped, __far__=far, depth=self._depth() if depth is None else depth, call=call)
        self._tests = []
        self._turns = []
        snap = self.tracker.snapshot(f"L{lineno}: {src}")
        # Snapshot copies are never mutated: reuse them instead of copying again.
        self._prev = snap.variables
        self._snap_out_len = out_len

    def _refresh_globals(self) -> None:
        """A function may have given a module variable a new value: `global x; x += 1`."""
        mine = self._module
        for name in self._global_names & self._globals.keys():
            now = {k: v for k, v in self._visible({name: self._globals[name]}, mine, whole=False).items() if self._owner.get(k, mine) == mine}
            for k in (name, name + _MARK):          # it was a number and now it is a list
                if k not in now and self._owner.get(k) == mine:
                    self._forget(k)
                    self.tracker.unwatch(k)
            self._owner.update(dict.fromkeys(now, mine))
            self.tracker.watch(**now)

    def _src(self, lineno: Optional[int]) -> str:
        if lineno and 0 < lineno <= len(self._src_lines):
            return self._src_lines[lineno - 1].strip()
        return ""

    def _final_snapshot(self, output: str, error: Optional[Dict[str, Any]]) -> None:
        """Always-present last step: module-level state + full output (+ error)."""
        if error and self._raised is not None:
            del self.tracker.snapshots[self._raised:]      # what came after was only leaving the functions: the last step shows how things were when it failed
        self.tracker.replace_watched()
        self._owner = {}
        raw = {} if error and self._raised is not None and self.tracker.snapshots else self._visible({k: v for k, v in list((self._globals or {}).items()) if k not in _SAFE_MODULES and self._given.get(k, self) is not v}, 0)
        if raw:
            raw.update({k: m.table for k, m in self._memos.items() if m.owner == self._module})
        if raw:
            self.tracker.replace_watched(**raw)
            kinds = {k: kd for k, v in raw.items() if (kd := tipo_de(v)) is not None}
            sizes = {k: sz for k, v in raw.items() if (sz := _big_size(v)) is not None}
        elif self.tracker.snapshots:
            # Everything lived inside main()/solve(): keep the last state seen.
            last = self.tracker.snapshots[-1]
            self.tracker.replace_watched(**last.variables)
            kinds = dict(last.metadata.get('__kinds__', {}))
            sizes = dict(last.metadata.get('__sizes__', {}))
        else:
            kinds, sizes = {}, {}

        line = (error or {}).get('line') or self._last_line or None
        meta: Dict[str, Any] = dict(line=line, source=self._src(line), __kinds__=kinds, __sizes__=sizes,
                                    __classes__=dict(self._classes), __nodes__=self._scan_nodes() if raw and self._nodes else {},
                                    out_len=len(output), final=True, error=bool(error), depth=0, call=None,
                                    __ran__=0, __tests__=self._tests, __turns__=[], __back__=[], __fresh__=[], __skipped__=None, __far__=self._far_prev)
        if error:
            meta['error_msg'] = f"{error['type']}: {error['msg']}"
        self.tracker.set_meta(**meta)
        self.tracker.snapshot("Fin del programa")

    def _changed(self, watched: Dict[str, Any]) -> bool:
        if watched.keys() != self._prev.keys():
            return True
        return any(not self._same(v, self._prev[k]) for k, v in watched.items())

    # ── Execution ─────────────────────────────────────────────────────────────

    def _user_line(self, exc: BaseException) -> Optional[int]:
        """Line of the innermost user-code frame in the traceback.

        For RecursionError, if the two innermost user frames run the same
        function, report the caller's line: that is the recursive call.
        """
        last = prev = None   # (code, lineno) of the innermost / 2nd innermost
        tb = exc.__traceback__
        while tb is not None:   # manual walk: extract_tb is slow on 200k frames
            code = tb.tb_frame.f_code
            if code.co_filename == self._FILENAME:
                prev, last = last, (code, tb.tb_lineno)
            tb = tb.tb_next
        if last is None:
            return None
        if isinstance(exc, RecursionError) and prev is not None and prev[0] is last[0]:
            return prev[1]
        return last[1]

    def _names_at(self, exc: BaseException) -> Dict[str, Any]:
        """In `vale`, every name that the failing line can see and what it was then, and in `donde`, its function: avisos/cual.py finds out what is to blame."""
        frame, tb = None, exc.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == self._FILENAME:
                frame = tb.tb_frame
            tb = tb.tb_next
        if frame is None:
            return {}
        inside = self._in_comp[1] if self._in_comp[0] is exc else {}      # since Python 3.12 the i of [a[i] for i in …] is gone by now
        return {'vale': {k: v for k, v in {**frame.f_globals, **frame.f_locals, **inside}.items() if not k.startswith('__')}, 'donde': frame.f_code.co_name}

    @staticmethod
    def _start_big_stack_thread(target: Callable[[], None]) -> tuple:
        """Start `target` in a daemon thread with the largest stack the OS accepts and there is room for. MemoryError if not even the smallest one fits:
        something that ran before may still be there."""
        with _STACK_LOCK:
            old = threading.stack_size()
            for size in (*_THREAD_STACK_SIZES, 0):
                try:
                    threading.stack_size(size)
                    thread = threading.Thread(target=target, daemon=True)
                    thread.start()
                    return thread, size
                except (ValueError, RuntimeError):
                    continue
                finally:
                    threading.stack_size(old)   # never leak the setting to other threads
        raise MemoryError("no hay sitio ni para empezar")

    def _exec_once(self, compiled, stdin_text: str, traced: bool, cap: int = _MAX_OUTPUT_CHARS, streams: Optional[Tuple[Any, Any]] = None,
                   names: Optional[Dict[str, Any]] = None, deepest: int = _MAX_RECURSION_LIMIT) -> Dict[str, Any]:
        """Run compiled code once in a fresh sandbox, in a daemon thread. `streams`: what it reads from and writes to, when somebody
        answers it (see charla.py). `names`: variables that are already there when it starts. `deepest`: as in run_plain()."""
        fake_sys = FakeSys(stdin_text, cap)
        fake_sys._deepest = deepest
        extra = 0 if streams else _EXTRA       # there, waiting for the other one is not being slow
        if streams:
            fake_sys.stdin, fake_sys.stdout = streams
        elif traced:
            fake_sys.stdin = _WatchedStdin(stdin_text)
        result: Dict[str, Any] = {'error': None, 'elapsed': None, 'ended': False, 'done': False, 'left': False}
        leaving = threading.Lock()

        sandbox_globals = {**_make_safe_globals(fake_sys), **(names or {})}
        if traced:
            self._out = fake_sys.stdout
            self._globals = sandbox_globals

        def _execute() -> None:
            t0 = time.perf_counter()
            try:
                if traced:
                    self._clock, self._deadline = _Clock(self.timeout, extra), t0 + self.timeout
                    sys.settrace(self._call_hook)
                if self._judge:            # what LeetCode has already imported, with the same import as any program
                    exec(compile(leetcode.PREVIO, '<leetcode>', 'exec'), sandbox_globals)  # noqa: S102
                    self._given = {k: v for k, v in sandbox_globals.items() if not k.startswith('__')}
                exec(compiled, sandbox_globals)  # noqa: S102
                if self._judge:
                    fake_sys.stdout.write(self._judge(sandbox_globals) + '\n')
                result['ended'] = True
            except SystemExit:
                result['ended'] = True      # sys.exit() / exit() → normal termination
            except _Timeout as exc:
                result['error'] = {
                    'type': 'TimeoutError',
                    'msg': f"Tiempo límite de {self.timeout}s superado "
                           "(¿bucle infinito o input muy grande?)",
                    'line': self._user_line(exc) or self._last_line or None,
                }
            except RecursionError as exc:
                limit = sys.getrecursionlimit()
                result['error'] = {
                    'type': 'RecursionError',
                    'msg': f"Recursión demasiado profunda (límite {limit}). Si tu código "
                           "usa recursión, llama a sys.setrecursionlimit(...)",
                    'line': self._user_line(exc),
                }
            except BaseException as exc:  # noqa: BLE001 — report everything
                result['error'] = {
                    'type': type(exc).__name__,
                    'msg': str(exc),
                    'line': self._user_line(exc),
                    **self._names_at(exc),
                }
            finally:
                if traced:
                    sys.settrace(None)
                result['elapsed'] = (time.perf_counter() - t0) * 1000
                result['done'] = True

        def _run() -> None:
            while not result['left']:
                try:
                    if not result['done']:
                        _execute()
                    with leaving:           # from here on nobody stops it, and if an exception was on its way, it is dropped: outside of this it would only make noise
                        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(threading.get_ident()), None)
                        result['left'] = True
                except _Timeout:            # it came while an error of the program was being looked into, or when it was about to leave
                    if not result['ended']:
                        result['error'] = result['error'] or {'type': 'TimeoutError', 'msg': f"Tiempo límite de {self.timeout}s superado.", 'line': self._last_line or None}
                    result['done'] = True

        with _RecursionLimit():
            thread, self.stack_size_used = self._start_big_stack_thread(_run)
            clock = _Clock(self.timeout + (.3 if traced else 0), extra)      # the hooks stop it on their own
            left = clock.limit
            while left > 0 and not result['done'] and thread.is_alive():
                thread.join(timeout=left)
                left = clock.left()
            for _ in range(5):              # where the hooks do not reach it, or in a program that catches everything
                with leaving:
                    if result['done'] or result['left'] or not thread.is_alive():
                        break
                    ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(thread.ident), ctypes.py_object(_Timeout))
                thread.join(timeout=.2)

        if not result['done']:
            self._stopped = True   # runaway thread: stop recording from it
            result['error'] = {
                'type': 'TimeoutError',
                'msg': f"Tiempo límite de {self.timeout}s superado.",
                'line': self._last_line or None,
            }
            result['elapsed'] = None
        result['stdout'], result['overflowed'] = fake_sys.stdout.getvalue(), fake_sys.stdout.overflowed
        if isinstance(fake_sys.stdin, _FakeStdin):
            result['unread'], result['short'], result['last'] = fake_sys.stdin.unread(), fake_sys.stdin.short, fake_sys.stdin.last
        result['stderr'] = fake_sys.stderr.getvalue()
        return result

    # ── Public API ────────────────────────────────────────────────────────────

    def run_plain(self, code: str, stdin_text: str = "", cap: int = _MAX_OUTPUT_CHARS, judge: Optional[Callable[[Dict[str, Any]], str]] = None, **k: Any) -> Dict[str, Any]:
        """Just run it, untraced and 10–100× faster: {'stdout', 'overflowed', 'error', 'elapsed' in ms}. No snapshots. May raise SyntaxError.
        deepest: a lower cap for the recursion limit, if there is no point in going any further."""
        self._src_lines, self._last_line, self._judge = code.splitlines(), 0, judge
        return self._exec_once(compile(code, self._FILENAME, 'exec'), stdin_text, traced=False, cap=cap, **k)

    def run(self, code: str, stdin_text: str = "", measure: bool = True, judge: Optional[Callable[[Dict[str, Any]], str]] = None, streams: Optional[Tuple[Any, Any]] = None,
            nodes: Optional[Set[str]] = None) -> Optional[str]:
        """
        Instrument and execute code string with `stdin_text` as standard input.
        Returns None on success, or an error message string on failure/timeout.
        measure=False skips the second, untraced run (exec_time_ms stays None).
        judge: a class without a program, as LeetCode takes it. It gets its names, calls it and says what to print.
        nodes: classes already known to be nodes. If another one shows up, it stops and leaves it in `late_nodes`: run it again with it.
        """
        self._src_lines = code.splitlines()
        self.late_nodes: Optional[Set[str]] = None if nodes is None else set()
        self._prev      = {}
        self._kinds     = {}
        self._sizes     = {}
        self._owner     = {}
        self._classes   = {}
        self._objects   = {}
        self._selfs     = {}
        self.renames    = []
        self.alias      = set()
        self._said      = {}
        self._nodes     = {}
        self._node_count = 0
        self.tracker.copy_fn = self._copy
        self._last_line = 0
        self._snap_out_len = 0
        self._out = None
        self._globals = None
        self._stopped = False
        self._raised = None
        self._memos, self._asked = {}, {}
        self._in_comp = (None, {})
        self._calls = 0
        self._call_text = {}
        self._ran = {}
        self._turn = {}
        self._turns = []
        self._tests = []
        self._covered = {}
        self._own_frame, self._begins, self._resumed, self._totals, self._lost_nodes = {}, {}, {}, {}, {}
        self._far, self._far_prev, self._far_step = {}, {}, {}
        self._running, self._entered, self._long, self.turns_shown, self._skipping, self._fast = [], 0, set(), 0, None, None
        self.output = self.stderr_output = ""
        self.truncated = False
        self.error_info = None
        self.exec_time_ms = None

        try:
            compiled = compile(code, self._FILENAME, 'exec')
        except SyntaxError as e:
            self.error_info = {'type': 'SyntaxError', 'msg': e.msg, 'line': e.lineno}
            return f"SyntaxError (línea {e.lineno}): {e.msg}"

        tree = ast.parse(code)
        self._judge = judge
        self._given = {}
        self._node_cls = _node_classes(tree) | (nodes or set()) | ({'ListNode', 'TreeNode'} if judge else set())
        self._ifs, self._if_starts = _tests_of(tree), {}
        self._loops = _loops_of(tree)
        self._spans, self._forever, self._comps = _spans_of(tree)
        self._subs = _subscripts_of(tree)
        self._nicks = _nicknames(tree)
        self._cached = cached_functions(tree)
        self._quiet = _quiet_methods(tree)
        self._def_line = {f.decorator_list[0].lineno: f.lineno for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.decorator_list}
        ticks = 0

        def light(frame, event, arg):              # nothing else is going to be shown: only that it ends in time
            nonlocal ticks
            ticks += 1
            if not ticks & 255 and time.perf_counter() > self._deadline and self._late():
                self._last_line = frame.f_lineno
                raise _Timeout()
            return light
        self._light = light
        self._global_names = {k for n in ast.walk(tree) if isinstance(n, ast.Global) for k in n.names}
        self._loop_names = {n.target.id for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)}
        self._with_result = {line for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(f))
                             for line in (f.lineno, *(d.lineno for d in f.decorator_list))}

        # 1) Traced run → snapshots + program output (consistent with the trace).
        traced = self._exec_once(compiled, stdin_text, traced=True, streams=streams)
        self.output = traced['stdout']
        self.unread, self.short, self.last = traced.get('unread', ''), traced.get('short', 0), traced.get('last')      # what it has not read, the line where there was nothing left, and the last it has read
        self.stderr_output = traced['stderr']
        self._final_snapshot(self.output, traced['error'])
        self._globals = None
        self._nodes = {}
        self._objects = {}
        self._selfs = {}
        for s in self.tracker.snapshots:           # [line of the loop, how many turns are not shown]
            skipped = s.metadata.get('__skipped__')
            if skipped:
                s.metadata['__skipped__'] = [skipped[0], self._totals.get(skipped[1], 0) - self.turns_shown]

        if traced['error']:
            self.error_info = traced['error']
            line = self.error_info['line']
            where = f" (línea {line})" if line else ""
            return f"{self.error_info['type']}{where}: {self.error_info['msg']}"

        # 2) Untraced run → honest wall-clock time (tracing adds 10–100× overhead).
        if measure:
            plain = self._exec_once(compiled, stdin_text, traced=False)
            if not plain['error']:
                self.exec_time_ms = plain['elapsed']
        return None

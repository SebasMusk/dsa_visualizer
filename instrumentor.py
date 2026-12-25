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
from typing import Any, Callable, Dict, Iterator, List, Optional, Set, Tuple

import leetcode
from tracker import StateTracker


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

# Highest recursion limit user code may request via sys.setrecursionlimit().
_MAX_RECURSION_LIMIT = 200_000
# Snapshots keep at most this many items per container (the renderer never shows
# more than 50 cells / 20 graph nodes) and this much nesting. Real sizes go to
# metadata['__sizes__'].
_SNAP_MAX_ITEMS = 300
_SNAP_MAX_INNER = 64
_SNAP_MAX_DEPTH = 20
# Stack sizes tried (in order) for the thread that runs user code. Deep Python
# recursion needs a big C stack; the first size the OS accepts is used.
_THREAD_STACK_SIZES = (256 * 1024 * 1024, 128 * 1024 * 1024, 64 * 1024 * 1024)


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

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.buffer = io.BytesIO(text.encode())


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

    def setrecursionlimit(self, limit: int) -> None:
        """Real limit, capped at _MAX_RECURSION_LIMIT. The instrumentor restores
        the original limit when the run ends (success, error or timeout)."""
        sys.setrecursionlimit(min(limit, _MAX_RECURSION_LIMIT))

    def getrecursionlimit(self) -> int:
        return sys.getrecursionlimit()

    def set_int_max_str_digits(self, _n: int) -> None:  # no-op
        pass

    def exit(self, code: Any = None) -> None:
        raise SystemExit(code)

    def flush(self) -> None:                            # no-op
        pass


def _make_input(fake_sys: FakeSys) -> Callable[..., str]:
    def _input(prompt: Any = "") -> str:
        if prompt:
            fake_sys.stdout.write(str(prompt))
        fake_sys.stdout.flush()                 # como el de verdad
        line = fake_sys.stdin.readline()
        if line == "":
            raise EOFError("EOF when reading a line")
        return line.removesuffix("\n").removesuffix("\r")
    return _input


def _make_print(fake_sys: FakeSys) -> Callable[..., None]:
    def _print(*args: Any, sep: Optional[str] = " ", end: Optional[str] = "\n",
               file: Any = None, flush: bool = False) -> None:
        target = fake_sys.stdout if file is None else file
        sep = " " if sep is None else sep
        end = "\n" if end is None else end
        target.write(sep.join(str(a) for a in args) + end)
        if flush:
            target.flush()
    return _print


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


def _fields(obj: Any) -> Iterator[Tuple[str, Any]]:
    d = getattr(obj, '__dict__', None)
    if d is not None:
        yield from list(d.items())
    for c in type(obj).__mro__:
        for k in getattr(c, '__slots__', ()) if not isinstance(getattr(c, '__slots__', ()), str) else (c.__slots__,):
            if k not in ('__dict__', '__weakref__') and hasattr(obj, k):
                yield k, getattr(obj, k)


def _is_call(frame) -> bool:
    """Not the module, a <lambda>, a <genexpr> or the body of a class, which also runs in a frame of its own."""
    return not frame.f_code.co_name.startswith('<') and bool(frame.f_code.co_flags & 0x1)       # CO_OPTIMIZED: only functions are


def _only_numbers(v: Optional[ast.AST]) -> bool:
    """[0], [-1] * n, [0 for _ in range(n)], list(range(n)): positions, not other objects."""
    if isinstance(v, ast.BinOp):
        return _only_numbers(v.left) or _only_numbers(v.right)
    if isinstance(v, ast.Call):
        return ast.unparse(v).startswith(('list(range(', 'array('))
    items = v.elts if isinstance(v, ast.List) else [v.elt] if isinstance(v, ast.ListComp) else []
    number = lambda x: isinstance(x, ast.Constant) and x.value is not None or isinstance(x, ast.UnaryOp) and number(x.operand)      # noqa: E731
    return bool(items) and all(map(number, items))


def _node_classes(tree: Optional[ast.AST]) -> Set[str]:
    """Classes whose objects link to other objects: self.next = None, children = {}… Not when a link is a number
    (self.link = -1): then they live in a list, and their links are positions in it."""
    res, by_position = set(), set()
    for c in ast.walk(tree) if tree is not None else ():
        if not isinstance(c, ast.ClassDef):
            continue
        for n in ast.walk(c):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
            for t in [x for g in targets for x in (g.elts if isinstance(g, ast.Tuple) else [g])]:
                own = isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == 'self'
                name = t.attr if own else t.id if isinstance(t, ast.Name) and n in c.body else ''
                v = n.value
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


def _short(value: Any, room: int = 14) -> str:
    """Compact repr for call traces: '[2, 1]', and never a big structure ('list[30]')."""
    if value is None or isinstance(value, (bool, int, float, complex)):
        return _clip(repr(value), 20)
    if isinstance(value, str):
        return _clip(repr(value), 20)
    if isinstance(value, _CONTAINER):
        if len(value) <= 12 and type(value) in (list, tuple, dict, set) and all(isinstance(x, _ATOMIC) for x in value) \
                and (not isinstance(value, dict) or all(isinstance(x, _ATOMIC) for x in value.values())):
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
        self._objects: Dict[str, Tuple[Any, int]] = {}       # 's', 's.queue' → the object opened up under that name, and the frame that shows it
        self._selfs: Dict[int, list] = {}          # id(obj) → [obj, first and last step in which it was only «self», its fields then]
        self.renames: List[Tuple[int, str, str, int, int]] = []   # step, 'self.top', 's.top', first and last step in which it was only «self»
        self._node_cls: Set[str] = set()
        self._judge: Optional[Callable[[Dict[str, Any]], str]] = None
        self._given: Dict[str, Any] = {}   # names that the program finds already defined
        self._nodes: Dict[int, list] = {}  # id(obj) → [number, ref to the object, class, last fields shown]
        self._node_count = 0
        self._deadline = 0.0
        self._last_line = 0
        self._out: Optional[io.StringIO] = None   # stdout of the traced run
        self._snap_out_len = 0                     # out_len of the last snapshot
        self._globals: Optional[Dict[str, Any]] = None
        self._stopped = False
        self._calls = 0                            # user frames on the stack (module = 1)
        self._call_text: Dict[int, str] = {}       # id(frame) → 'f(x=1)' captured at call time
        self._ran: Dict[int, int] = {}             # id(frame) → last line that frame has run
        self._ifs: Dict[int, Tuple[int, int, int]] = {}      # line of a condition → (line of the if, first and last line of its body)
        self._tests: List[list] = []               # [line of the if or while, did it enter?] since the last snapshot
        self._loops: Dict[int, Tuple[int, int, bool]] = {}   # line of a `for x in xs` → its body
        self._turn: Dict[Tuple[int, int], int] = {}          # (frame, line of the for) → which turn it is on
        self._turns: List[list] = []               # [line of the for, turn] started since the last snapshot
        self._covered: Dict[Tuple[int, str], Any] = {}       # (frame, name) → value, while an inner function has one called the same
        self._module = 0                           # id() of the module's frame
        self._global_names: Set[str] = set()       # those of the `global x` statements
        self._with_result: Set[int] = set()        # first line of the functions with a `return something`
        self._raised: Optional[int] = None         # how many steps there were when an exception that nobody has caught yet was raised
        self._loop_names: Set[str] = set()         # `row` in `for row in grid`

        self.output: str = ""
        self.stderr_output: str = ""
        self.truncated: bool = False
        self.error_info: Optional[Dict[str, Any]] = None
        self.exec_time_ms: Optional[float] = None
        self.stack_size_used: int = 0   # bytes of thread stack (0 = OS default)

    # ── sys.settrace hooks ────────────────────────────────────────────────────

    def _call_hook(self, frame, event, arg):
        """Global hook ('call' events): trace user frames, record function calls."""
        if frame.f_code.co_filename != self._FILENAME:
            return None
        if time.perf_counter() > self._deadline:
            raise _Timeout()
        self._calls += 1
        name = frame.f_code.co_name
        if name == '<module>':
            self._module = id(frame)
        if self._stopped or not _is_call(frame):
            return self._line_hook
        if len(self.tracker) >= self.max_snapshots - 1:
            self.truncated = True
            return self._line_hook
        text, args = _call_args(frame)
        self._call_text[id(frame)] = text
        out_len = self._out_len()
        # Output printed by the calling line belongs to that line, not to the call.
        caller = frame.f_back
        if out_len > self._snap_out_len and self._last_line and caller is not None \
                and caller.f_code.co_filename == self._FILENAME:
            self._record(caller, self._last_line, out_len, force=True, depth=self._depth() - 1, ran=self._ran.get(id(caller), 0))
        self._last_line = frame.f_lineno
        if len(self.tracker) < self.max_snapshots - 1:
            self._record(frame, frame.f_lineno, out_len, force=True, ran=self._ran.get(id(caller), 0),
                         call={'kind': 'call', 'name': name, 'text': text, 'ret': None, 'args': args})
        self._ran[id(frame)] = frame.f_lineno
        return self._line_hook

    def _depth(self) -> int:
        """Stack level relative to user code: 0 = module, 1 = a function it called…"""
        return max(0, self._calls - 1)

    def _line_hook(self, frame, event, arg):
        # 'line' fires BEFORE a line runs; 'return' lets us capture the effect
        # of the last line of a function / of the whole program.
        if event not in ('line', 'return'):
            if event == 'exception' and self._raised is None and not self._stopped and len(self.tracker) < self.max_snapshots - 1:
                self._record(frame, frame.f_lineno, self._out_len(), ran=frame.f_lineno)       # what the line did before failing
                self._raised = len(self.tracker)
            return self._line_hook
        if event == 'line':
            self._raised = None                    # somebody caught it
        try:
            if time.perf_counter() > self._deadline:
                raise _Timeout()
            if not self._stopped:
                self._on_line_or_return(frame, event, arg)
        finally:
            if event == 'return':
                self._calls -= 1
        return self._line_hook

    def _on_line_or_return(self, frame, event, arg) -> None:
        lineno = frame.f_lineno
        prev_line = self._last_line      # the line that has just finished running
        self._last_line = lineno
        ran = self._ran.get(id(frame), 0)          # …and the one in this same function
        test = self._ifs.get(ran) if frame.f_code.co_name == '<module>' or _is_call(frame) else None      # `if any(… for x in v)`: what runs inside is not the decision
        if test and (event == 'return' or self._ifs.get(lineno) is not test or lineno <= ran):
            self._tests = [*self._tests[-127:], [test[0], event == 'line' and test[1] <= lineno <= test[2]]]
        new_turn = self._loops and self._count_turns(id(frame), ran, lineno, event)
        self._ran[id(frame)] = lineno
        out_len = self._out_len()
        name = frame.f_code.co_name
        is_func_return = event == 'return' and _is_call(frame)

        # One slot is always reserved for the final "Fin del programa" step.
        limit = self.max_snapshots - 1
        if len(self.tracker) >= limit:
            self.truncated = True
        else:
            # The previous line printed something → step attributed to THAT line.
            if out_len > self._snap_out_len and prev_line:
                self._record(frame, prev_line, out_len, force=True, ran=ran)
            if len(self.tracker) >= limit:
                self.truncated = True
            elif is_func_return:
                # Always a step when a user function returns, with its result.
                text = self._call_text.get(id(frame)) or _clip(f"{name}()")
                ret = arg if isinstance(arg, bool) else None
                value = _short(arg, 40) if arg is not None or frame.f_code.co_firstlineno in self._with_result and self._raised is None else None
                self._record(frame, lineno, out_len, force=True, ran=ran, call={
                    'kind': 'return', 'name': name, 'ret': ret, 'value': self._node_ref(arg) if value and self._is_node(arg) else value,
                    'text': f"{text} ✗" if self._raised is not None else text if value is None else _clip(f"{text} → {value}", 2 * _CALL_TEXT_MAX)})
            else:
                self._record(frame, lineno, out_len, force=new_turn, ran=ran)

        if event == 'return':
            self._call_text.pop(id(frame), None)
            self._ran.pop(id(frame), None)
            if self._turn:
                self._turn = {k: v for k, v in self._turn.items() if k[0] != id(frame)}
            # A finished function's locals no longer exist: stop showing them.
            if name != '<module>':
                self._release(id(frame))
                if self._covered:
                    self._covered = {k: v for k, v in self._covered.items() if k[0] != id(frame)}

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
        if any(type(x) is c for _, x in _fields(obj)):
            self._node_cls.add(c.__name__)
            return True
        return False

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

    def _visible(self, names: Dict[str, Any], fid: int, whole: bool = True) -> Dict[str, Any]:
        """Variables of a frame as they are shown: objects opened up, nodes as pointers, and
        nothing twice when an outer function already shows the same list or object under another name."""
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

        for k, v in names.items():
            if not k.startswith('_') and (self.watch_vars is None or k in self.watch_vars):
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
            if was[2] >= first - 1:
                self.renames += [(now, k.rstrip(_MARK), name + k.rstrip(_MARK)[4:], was[1], was[2]) for k in was[3]]
                first = was[1]

    # ── Copies for the snapshots ──────────────────────────────────────────────

    def _copy(self, v: Any, depth: int = 0) -> Any:
        """Bounded copy, with sets and deques as lists and nodes as {'@': number}."""
        if isinstance(v, _ATOMIC):
            return v
        if isinstance(v, _Ref):
            return self._node_ref(v.obj)
        if depth >= _SNAP_MAX_DEPTH:
            return '…'
        v = _normalise(v)
        L, d = _cap(v, depth), depth + 1
        if isinstance(v, list):
            return [x if isinstance(x, _ATOMIC) else self._copy(x, d) for x in v[:L]]
        if isinstance(v, tuple):
            return tuple(x if isinstance(x, _ATOMIC) else self._copy(x, d) for x in v[:L])
        if isinstance(v, dict):
            if depth and self._is_node(v):
                return self._node_ref(v)
            if depth == 0 and _is_dict_graph(v):
                return {k: [(u, w) for u, w in x.items()] for k, x in v.items()}
            return {k: self._copy(x, d) for k, x in _itertools.islice(v.items(), L)}
        if _is_user_object(v):
            return self._node_ref(v) if self._is_node(v) else {k: self._copy(x, d) for k, x in _fields(v)}
        return type(v).__name__

    def _same(self, v: Any, prev: Any) -> bool:
        """Is the live value `v` still what the last snapshot shows?"""
        try:
            if isinstance(v, (list, tuple)):
                if v and (_is_user_object(v[0]) or isinstance(v[0], (set, deque))):
                    return self._copy(v) == prev
                return _view(v) == prev
            if isinstance(v, (set, frozenset, deque, _Ref)):
                return self._copy(v) == prev
            if isinstance(v, dict):
                x = next(iter(v.values()), None)
                if x is not None and (_is_user_object(x) or isinstance(x, (set, deque, dict))):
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
            n = self._nodes[id(obj)] = [self._node_count, ref, type(obj).__name__, None]
        return {'@': n[0]}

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
                num, ref, cls, last = self._nodes[key]
                obj = ref()
                now = self._node_fields(obj) if obj is not None else {}
                if now != last:
                    changes[str(num)] = {'t': cls, 'c': now}
                    self._nodes[key][3] = now
                done += 1
        return changes

    def _record(self, frame, lineno: int, out_len: int, force: bool = False,
                call: Optional[Dict[str, Any]] = None, depth: Optional[int] = None, ran: int = 0) -> None:
        """`ran`: the line that made the changes; `lineno`, the one about to run."""
        fid, names = id(frame), frame.f_locals
        if fid == self._module and self._globals is not None:       # in Python 3.12+, inside a comprehension f_locals only has its variables
            names = {**self._globals, **names}
        if self._given:
            names = {k: v for k, v in names.items() if self._given.get(k, self) is not v}
        current = self._visible(names, fid)
        same = self._same_as if call and call['kind'] == 'call' else {}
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
        if not force and not fresh and not nodes and (not watched or not self._changed(watched)):
            return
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
                              depth=self._depth() if depth is None else depth, call=call)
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
                                    __ran__=0, __tests__=self._tests, __turns__=[], __back__=[], __fresh__=[])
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

    @staticmethod
    def _start_big_stack_thread(target: Callable[[], None]) -> tuple:
        """Start `target` in a daemon thread with the largest stack the OS accepts."""
        old = threading.stack_size()
        used = 0
        for size in _THREAD_STACK_SIZES:
            try:
                threading.stack_size(size)
                used = size
                break
            except (ValueError, RuntimeError):
                continue
        try:
            thread = threading.Thread(target=target, daemon=True)
            thread.start()
        finally:
            threading.stack_size(old)   # never leak the setting to other threads
        return thread, used

    def _exec_once(self, compiled, stdin_text: str, traced: bool, cap: int = _MAX_OUTPUT_CHARS, streams: Optional[Tuple[Any, Any]] = None,
                   names: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run compiled code once in a fresh sandbox, in a daemon thread. `streams`: what it reads from and writes to, when somebody
        answers it (see charla.py). `names`: variables that are already there when it starts."""
        fake_sys = FakeSys(stdin_text, cap)
        if streams:
            fake_sys.stdin, fake_sys.stdout = streams
        result: Dict[str, Any] = {'error': None, 'elapsed': None, 'done': False}

        sandbox_globals = {**_make_safe_globals(fake_sys), **(names or {})}
        if traced:
            self._out = fake_sys.stdout
            self._globals = sandbox_globals

        orig_limit = sys.getrecursionlimit()

        def _execute() -> None:
            t0 = time.perf_counter()
            try:
                if traced:
                    self._deadline = t0 + self.timeout
                    sys.settrace(self._call_hook)
                if self._judge:            # what LeetCode has already imported, with the same import as any program
                    exec(compile(leetcode.PREVIO, '<leetcode>', 'exec'), sandbox_globals)  # noqa: S102
                    self._given = {k: v for k, v in sandbox_globals.items() if not k.startswith('__')}
                exec(compiled, sandbox_globals)  # noqa: S102
                if self._judge:
                    fake_sys.stdout.write(self._judge(sandbox_globals) + '\n')
            except SystemExit:
                pass  # sys.exit() / exit() → normal termination
            except _Timeout:
                result['error'] = {
                    'type': 'TimeoutError',
                    'msg': f"Tiempo límite de {self.timeout}s superado "
                           "(¿bucle infinito o input muy grande?)",
                    'line': self._last_line or None,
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
                }
            finally:
                if traced:
                    sys.settrace(None)
                sys.setrecursionlimit(orig_limit)
                result['elapsed'] = (time.perf_counter() - t0) * 1000
                result['done'] = True

        thread, self.stack_size_used = self._start_big_stack_thread(_execute)
        thread.join(timeout=self.timeout + 1)
        sys.setrecursionlimit(orig_limit)   # also if the thread is still stuck

        if not result['done']:
            self._stopped = True   # runaway thread: stop recording from it
            result['error'] = {
                'type': 'TimeoutError',
                'msg': f"Tiempo límite de {self.timeout}s superado.",
                'line': self._last_line or None,
            }
            result['elapsed'] = None
        result['stdout'], result['overflowed'] = fake_sys.stdout.getvalue(), fake_sys.stdout.overflowed
        result['stderr'] = fake_sys.stderr.getvalue()
        return result

    # ── Public API ────────────────────────────────────────────────────────────

    def run_plain(self, code: str, stdin_text: str = "", cap: int = _MAX_OUTPUT_CHARS, judge: Optional[Callable[[Dict[str, Any]], str]] = None, **k: Any) -> Dict[str, Any]:
        """Just run it, untraced and 10–100× faster: {'stdout', 'overflowed', 'error', 'elapsed' in ms}. No snapshots. May raise SyntaxError."""
        self._src_lines, self._last_line, self._judge = code.splitlines(), 0, judge
        return self._exec_once(compile(code, self._FILENAME, 'exec'), stdin_text, traced=False, cap=cap, **k)

    def run(self, code: str, stdin_text: str = "", measure: bool = True, judge: Optional[Callable[[Dict[str, Any]], str]] = None, streams: Optional[Tuple[Any, Any]] = None) -> Optional[str]:
        """
        Instrument and execute code string with `stdin_text` as standard input.
        Returns None on success, or an error message string on failure/timeout.
        measure=False skips the second, untraced run (exec_time_ms stays None).
        judge: a class without a program, as LeetCode takes it. It gets its names, calls it and says what to print.
        """
        self._src_lines = code.splitlines()
        self._prev      = {}
        self._kinds     = {}
        self._sizes     = {}
        self._owner     = {}
        self._classes   = {}
        self._objects   = {}
        self._selfs     = {}
        self.renames    = []
        self.alias      = set()
        self._nodes     = {}
        self._node_count = 0
        self.tracker.copy_fn = self._copy
        self._last_line = 0
        self._snap_out_len = 0
        self._out = None
        self._globals = None
        self._stopped = False
        self._raised = None
        self._calls = 0
        self._call_text = {}
        self._ran = {}
        self._turn = {}
        self._turns = []
        self._tests = []
        self._covered = {}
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
        self._node_cls = _node_classes(tree) | ({'ListNode', 'TreeNode'} if judge else set())
        self._ifs = _tests_of(tree)
        self._loops = _loops_of(tree)
        self._global_names = {k for n in ast.walk(tree) if isinstance(n, ast.Global) for k in n.names}
        self._loop_names = {n.target.id for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)}
        self._with_result = {line for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(f))
                             for line in (f.lineno, *(d.lineno for d in f.decorator_list))}

        # 1) Traced run → snapshots + program output (consistent with the trace).
        traced = self._exec_once(compiled, stdin_text, traced=True, streams=streams)
        self.output = traced['stdout']
        self.stderr_output = traced['stderr']
        self._final_snapshot(self.output, traced['error'])
        self._globals = None
        self._nodes = {}
        self._objects = {}
        self._selfs = {}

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

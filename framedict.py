import operator
from functools import reduce
from typing import TypeVar

_K = TypeVar("_K")
_V = TypeVar("_V")

class FrameDict[_K, _V]:
    def __init__(self):
        super().__init__()
        self.dicts = [dict()]

    def push(self):
        self.dicts.append(dict())

    def pop(self):
        if len(self.dicts) > 1:
            self.dicts.pop()

    def __getitem__(self, key):
        for d in reversed(self.dicts):
            if key in d:
                return d[key]
        raise KeyError(key)

    def __setitem__(self, key, value):
        self.dicts[-1][key] = value

    def __contains__(self, key):
        return any(key in d for d in self.dicts)

    def keys(self):
        return reduce(operator.or_, (d.keys() for d in self.dicts))


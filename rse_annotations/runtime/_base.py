"""What every runtime annotation shares: wrapping the function and printing the measurement."""
from __future__ import annotations

import functools
import inspect
from abc import abstractmethod
from typing import Any

from ..decorators import Concern


class RuntimeAnnotation(Concern):
    @abstractmethod
    def start(self) -> Any:
        pass
    @abstractmethod
    def stop(self, state: Any) -> str:
        pass
    def detect(self, v):
        return None

    def __call__(self, fn=None, **meta):
        mark = super().__call__

        def decorate(f):
            return mark(self._wrap(f), **meta)
        return decorate(fn) if callable(fn) else decorate

    def _wrap(self, f):
        label = getattr(f, "__qualname__", repr(f))
        if isinstance(f, type):
            raise TypeError(f"@{self.name} measures functions; {label} is a class")
        if inspect.isgeneratorfunction(f) or inspect.isasyncgenfunction(f):
            raise TypeError(f"@{self.name} cannot measure {label}: a generator runs after the call returns")

        def report(state):
            print(f"[{self.name}] {label}: {self.stop(state)}")

        if inspect.iscoroutinefunction(f):
            @functools.wraps(f)
            async def wrapper(*args, **kwargs):
                state = self.start()
                try:
                    return await f(*args, **kwargs)
                finally:
                    report(state)
        else:
            @functools.wraps(f)
            def wrapper(*args, **kwargs):
                state = self.start()
                try:
                    return f(*args, **kwargs)
                finally:
                    report(state)
        return wrapper

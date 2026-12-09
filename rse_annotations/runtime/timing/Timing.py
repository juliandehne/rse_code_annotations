"""@timing: prints how long each call took."""
import time

from .._base import RuntimeAnnotation


class Timing(RuntimeAnnotation):
    def start(self):
        return time.perf_counter()

    def stop(self, state):
        return f"{time.perf_counter() - state:.3f} s"

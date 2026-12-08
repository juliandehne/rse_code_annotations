"""Try the runtime annotation by hand, from the repository root:

    python -m examples.timing_demo
"""
import time

from rse_annotations import timing


@timing
def fit_model():
    time.sleep(0.5)


if __name__ == "__main__":
    fit_model()

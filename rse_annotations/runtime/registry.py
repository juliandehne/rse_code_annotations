"""Find the runtime annotations: one per sub-package of ``runtime/``."""
import importlib
import pkgutil
from pathlib import Path
from typing import List

from ..decorators.registry import class_name
from ._base import RuntimeAnnotation


def names() -> List[str]:
    """The annotation names: the sub-package folders of ``runtime/``."""
    return [m.name for m in pkgutil.iter_modules([str(Path(__file__).parent)]) if m.ispkg]


def load_one(name: str) -> RuntimeAnnotation:
    cls = class_name(name)
    sub = getattr(importlib.import_module(f"{__package__}.{name}.{cls}"), cls, None)
    if not (isinstance(sub, type) and issubclass(sub, RuntimeAnnotation)):
        raise ValueError(f"{name}/{cls}.py must define class {cls}(RuntimeAnnotation)")
    return sub(name)

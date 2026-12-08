import asyncio
import re
import subprocess
import sys
import time

import pytest

from rse_annotations import Concern, Project, RuntimeAnnotation, calculations, load, timing


def _seconds(out):
    return float(re.search(r"(\d+\.\d{3}) s", out).group(1))


def test_timing_prints_to_stdout(capsys):
    @timing
    def work(x):
        """doc"""
        return x + 1

    assert work(1) == 2
    assert (work.__name__, work.__doc__) == ("work", "doc")
    out, err = capsys.readouterr()
    assert re.fullmatch(r"\[timing\] \S*work: \d+\.\d{3} s\n", out) and err == ""


def test_called_form(capsys):
    @timing(note="x")
    def work():
        return 1

    assert work() == 1 and "[timing]" in capsys.readouterr().out
    assert work.__rse_concerns__ == (("timing", {"note": "x"}),)


def test_measures_elapsed_time(capsys):
    @timing
    def work():
        time.sleep(0.05)

    work()
    assert _seconds(capsys.readouterr().out) >= 0.04


def test_exception_is_timed_and_propagates(capsys):
    @timing
    def fail():
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        fail()
    assert "fail: " in capsys.readouterr().out


def test_async_function(capsys):
    @timing
    async def work():
        await asyncio.sleep(0.05)
        return 7

    assert asyncio.run(work()) == 7
    assert _seconds(capsys.readouterr().out) >= 0.04


def test_refuses_generators_and_classes():
    def gen():
        yield 1

    async def agen():
        yield 1

    class C:
        pass

    for target in (gen, agen, C):
        with pytest.raises(TypeError):
            timing(target)
        with pytest.raises(TypeError):
            timing(note="x")(target)


def test_stacks_with_concerns(capsys):
    @timing
    @calculations
    def f():
        return 1

    @calculations
    @timing
    def g():
        return 2

    assert (f(), g()) == (1, 2)
    for fn in (f, g):
        assert {name for name, _ in fn.__rse_concerns__} == {"timing", "calculations"}


def test_is_a_concern_but_not_scanned(tmp_path):
    assert isinstance(timing, Concern) and "timing" not in load()
    (tmp_path / "m.py").write_text("@timing\ndef f(x):\n    return x\n", encoding="utf-8")
    records, _ = Project(tmp_path, load()).scan()
    assert [r.marked for r in records] == [[]]


def test_import_loads_no_annotation():
    code = "import sys, rse_annotations; print('rse_annotations.runtime.timing' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"


def test_must_implement_start_and_stop():
    class Incomplete(RuntimeAnnotation):
        pass

    with pytest.raises(TypeError):
        Incomplete("incomplete")

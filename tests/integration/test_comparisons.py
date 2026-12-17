import pytest

from online_store.benchmark import measure
from reliable_importer import experiments
from reliable_importer.benchmark import consume
from stream_processor.dataset import generate
from stream_processor.experiment import early

pytestmark = pytest.mark.integration


def test_same_count_and_sum(tmp_path):
    source = tmp_path / "six.csv"
    generate(source, 6)
    assert consume(source, True) == consume(source, False) == (6, 18)


def test_first_match_reads_less(tmp_path, capsys):
    source = tmp_path / "six.csv"
    generate(source, 6)
    early(source, False)
    early(source, True)
    lazy, eager = capsys.readouterr().out.splitlines()
    assert lazy.split()[1:3] == ["2", "2"]
    assert eager.split()[1:3] == ["6", "2"]


def test_config_failures_and_atomicity(capsys):
    experiments.main()
    result = capsys.readouterr().out
    assert "JSON без змін: True" in result
    assert "Нова папка: код 0" in result
    assert "Немає CSV: код 1" in result


def test_lookup_measurement():
    times = measure(8)
    assert len(times) == 3
    assert all(t >= 0 for t in times)


def test_small_benchmark(capsys):
    from reliable_importer.benchmark import main

    main((6,))
    lines = capsys.readouterr().out.splitlines()
    assert [row.split()[1] for row in lines[1:]] == ["список", "потік"]
    assert [row.split()[-1] for row in lines[1:]] == ["18", "18"]

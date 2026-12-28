import io
import zipfile

import pytest

from pipelines.catalog import count_rows, read_csv


def archive(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as opened:
        for name, body in files.items():
            opened.writestr(name, body)
    return buffer.getvalue()


def test_reads_the_only_csv():
    assert read_csv(archive({"list.csv": b"a\n1\n"})) == b"a\n1\n"


def test_stops_when_the_archive_has_two_csv_files():
    with pytest.raises(ValueError):
        read_csv(archive({"a.csv": b"", "b.csv": b""}))


def test_counts_records_with_line_breaks_in_a_value():
    assert count_rows('\ufeff作品ID,作品名\n1,"上\n下"\n2,羅生門\n'.encode()) == 2

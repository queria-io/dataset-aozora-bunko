"""青空文庫の「公開中 作家別作品一覧拡充版」を取得する。

ZIP は再配布できる（CC BY 4.0）ので data/assets/ にも置き、データセットのアセットにする。
"""

import csv
import io
import json
import shutil
import zipfile
from pathlib import Path

from shared.fetch import fetch_file, write_atomic

URL = "https://www.aozora.gr.jp/index_pages/list_person_all_extended_utf8.zip"
PAGE = "https://www.aozora.gr.jp/index_pages/person_all.html"
USER_AGENT = "queria-dataset-aozora-bunko (+https://github.com/queria-io/dataset-aozora-bunko)"
FOLDER = Path("data/catalog")
ASSETS = Path("data/assets")


def read_csv(archive: bytes) -> bytes:
    """ZIP に 1 つだけある CSV の中身。"""
    with zipfile.ZipFile(io.BytesIO(archive)) as opened:
        [name] = [name for name in opened.namelist() if name.endswith(".csv")]
        return opened.read(name)


def count_rows(body: bytes) -> int:
    return sum(1 for _ in csv.DictReader(io.StringIO(body.decode("utf-8-sig"))))


def download_catalog() -> int:
    archive = FOLDER / "works.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    source = fetch_file(URL, archive, check=zipfile.is_zipfile, user_agent=USER_AGENT)
    body = read_csv(archive.read_bytes())
    rows = count_rows(body)
    if rows == 0:
        raise RuntimeError("作品一覧が 0 件")
    write_atomic(FOLDER / "works.csv", body)
    write_atomic(FOLDER / "source_file.json", json.dumps({**source, "page_url": PAGE}).encode())
    shutil.copyfile(archive, ASSETS / f"{source['sha256']}.zip")
    return rows

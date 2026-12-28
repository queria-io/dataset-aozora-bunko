"""著作権の切れた作品の本文を、青空文庫のサイトから 1 作品ずつ取得する。

取得の単位は作品。shared.ingest が、テキスト版の更新日か URL が変わった作品だけを取得し、
aozora_bunko._source.texts の行を入れ替える。初回は 1 万 7 千件あるので、MAX_MINUTES 分を超えたら
残りの作品を次の回に回す。

注記とルビを除いた本文は、取得した原文から毎回作り直す（pipelines/markup.py）。変換の規則を直しても、
取得し直さなくてよい。
"""

import csv
import io
import logging
import os
import time
import zipfile
from pathlib import Path

from pipelines.catalog import FOLDER as CATALOG
from pipelines.catalog import USER_AGENT
from pipelines.markup import plain_text
from shared.fetch import fetch_file, replacing
from shared.ingest import Result, ingest, working_catalog, write_rows

logger = logging.getLogger("pipelines")

TABLE = "aozora_bunko._source.texts"
SITE = "https://www.aozora.gr.jp/"
PLAIN = Path("data/texts/plain.parquet")
# Sync の timeout_minutes (330) から dbt build と公開の時間を引いた残り
MAX_MINUTES = int(os.environ.get("AOZORA_MAX_MINUTES", "240"))
# 配布元に負荷をかけないように、1 件ずつ間を空ける
INTERVAL_SECONDS = 1.0


def public_domain_works(body: str) -> dict[str, dict]:
    """著作権が切れていて、テキスト版が青空文庫のサイトにある作品。作品 ID → 一覧の行。"""
    return {
        row["作品ID"]: row
        for row in csv.DictReader(io.StringIO(body))
        if row["作品著作権フラグ"] == "なし" and row["テキストファイルURL"].startswith(SITE)
    }


def version(row: dict) -> str:
    return f"{row['テキストファイル最終更新日']} {row['テキストファイルURL']}"


def read_text(archive: bytes, encoding: str) -> str:
    """ZIP に 1 つだけあるテキスト。挿絵の画像が一緒に入っていることがある。"""
    with zipfile.ZipFile(io.BytesIO(archive)) as opened:
        [name] = [name for name in opened.namelist() if name.lower().endswith(".txt")]
        body = opened.read(name)
    # Shift_JIS の作品にも、丸数字などの機種依存文字が使われている
    text = body.decode({"ShiftJIS": "cp932", "UTF-8": "utf-8-sig"}[encoding])
    return text.replace("\r\n", "\n")


def download_texts() -> Result:
    import pyarrow as pa

    works = public_domain_works((CATALOG / "works.csv").read_text("utf-8-sig"))
    schema = pa.schema([("work_id", pa.string()), ("sha256", pa.string()), ("original_text", pa.string())])

    def fetch_work(work_id: str, out: Path) -> list[dict]:
        row = works[work_id]
        archive = Path("data/texts/zip") / f"{work_id}.zip"
        archive.parent.mkdir(parents=True, exist_ok=True)
        try:
            source = fetch_file(row["テキストファイルURL"], archive, check=zipfile.is_zipfile, user_agent=USER_AGENT)
            text = read_text(archive.read_bytes(), row["テキストファイル符号化方式"])
        finally:
            archive.unlink(missing_ok=True)
            time.sleep(INTERVAL_SECONDS)
        write_rows([{"work_id": work_id, "sha256": source["sha256"], "original_text": text}], out, schema)
        return [{**source, "page_url": row["図書カードURL"]}]

    return ingest(
        TABLE,
        {work_id: version(row) for work_id, row in works.items()},
        fetch_work,
        remove_missing=True,
        max_minutes=MAX_MINUTES,
        batch=200,
        sample=int(os.environ.get("AOZORA_SAMPLE", "5")),
    )


def convert_texts() -> int:
    """取得した原文から、注記とルビを除いた本文を作る。"""
    import pyarrow as pa
    import pyarrow.parquet as pq

    schema = pa.schema([("work_id", pa.string()), ("text", pa.string())])
    PLAIN.parent.mkdir(parents=True, exist_ok=True)
    rows = 0
    with working_catalog("aozora_bunko") as con, replacing(PLAIN) as partial, pq.ParquetWriter(partial, schema) as writer:
        cursor = con.execute(f"SELECT work_id, original_text FROM {TABLE}")
        while chunk := cursor.fetchmany(200):
            writer.write_table(
                pa.Table.from_pylist([{"work_id": work_id, "text": plain_text(text)} for work_id, text in chunk], schema)
            )
            rows += len(chunk)
    return rows

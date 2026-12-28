# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

## ビルド

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
scripts/build.sh   # fdl clone → python main.py → fdl commit
```

公開せずに手元で確かめるときは、取得のあとに `uv run dbt build --profiles-dir ci` を実行します。`target/aozora_bunko.duckdb` にできます。

```bash
uv run python -c "import main; main.download_catalog(); main.download_texts(); main.convert_texts()"
uv run dbt build --profiles-dir ci
PYTHONPATH=. uv run --with pytest pytest pipelines
```

## 取得

`pipelines/catalog.py` が作品一覧の ZIP を取得し、中の CSV を取り出します。CSV は 1 行が 1 作品と 1 人物の組なので、`models/catalog/mart` で作品・人物・その対応・底本の表に分けます。ZIP はアセットとしても保存します。毎週火曜の朝に取得し直します。

`pipelines/texts.py` は、著作権の切れた作品の本文を 1 作品ずつ、1 秒の間を空けて取得します。全部で 1 万 7 千件あり、毎回取得し直すと配布元に負荷がかかるので、一覧の「テキストファイル最終更新日」か URL が変わった作品だけを取得します（`shared/ingest.py`）。1 回の実行は 240 分で区切り、残りは次の実行で取得します。初回は、すべて取得し終えるまで Apply を手動で繰り返します。

取得した原文は `_source.texts` に残します。同じ文字列なので、作品ごとの ZIP はアセットにしません。ZIP の URL と SHA-256 は `_source._source_files` に記録します。`pipelines/markup.py` の変換の規則を直すと、次の実行で全作品の `text` が原文から作り直されます。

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
uv run python -c "from pipelines.catalog import download_catalog; download_catalog()"
uv run dbt build --profiles-dir ci
PYTHONPATH=. uv run --with pytest pytest pipelines
```

## 取得

`pipelines/catalog.py` が作品一覧の ZIP を取得し、中の CSV を取り出します。CSV は 1 行が 1 作品と 1 人物の組なので、`models/catalog/mart` で作品・人物・その対応・底本の表に分けます。ZIP はアセットとしても保存します。毎週火曜の朝に取得し直します。

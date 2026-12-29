"""青空文庫のデータパイプライン。

1. catalog: 作品一覧を取得する
2. texts: 著作権の切れた作品の本文を取得し、注記とルビを除く
3. dbt: dbt ビルド
"""

import logging

from dbt.cli.main import dbtRunner

from pipelines.catalog import download_catalog
from pipelines.texts import convert_texts, download_texts

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("pipelines")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        result = dbt.invoke(command)
        if not result.success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def main():
    logger.info("1/3: catalog (作品一覧)")
    logger.info("  %d rows", download_catalog())

    logger.info("2/3: texts (本文)")
    download_texts()
    logger.info("  %d texts", convert_texts())

    logger.info("3/3: dbt build")
    dbt_build()


if __name__ == "__main__":
    main()

{# 原文から注記とルビを除いた本文（pipelines/texts.py の convert_texts が毎回作る） #}

select * from read_parquet('data/texts/plain.parquet')
